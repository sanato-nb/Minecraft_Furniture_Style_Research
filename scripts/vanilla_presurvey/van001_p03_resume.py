"""P03 real process interruption and independent Actions Job restore, isolated preflight."""
import argparse,copy,json,os,shutil,sqlite3,subprocess,sys,time
from collections import Counter
from datetime import datetime
from contextlib import closing
from pathlib import Path
import design_contract as c
import van001_queue_writer as w
from van001_preflight import reader,reject,NOW
from mcfr import research_db as dbapi
BATCH="MODEL-0010";PROFILE="geometry";AID="probe:"+BATCH;N=16;SID=w.SID
def req(v,s):c.require(v,s)
def sha(p):return w.sha(p.read_bytes())
def job():
    keys=("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","GITHUB_SHA")
    v={k:os.environ.get(k) for k in keys};req(all(v.values()),"Actions job identity absent");return v
def prepared(out,inputs):
    src,batches,units,index,cfgs,identity,_=w.prepare(out,inputs,w.PROFILES[PROFILE])
    identity["p03_code"]={p:sha(Path(p)) for p in ("scripts/vanilla_presurvey/van001_p03_resume.py",".github/workflows/van001-p03-resume.yml")}
    identity["p03_source_ledger"]=w.sha(w.enc(list(src.values())))
    want=[w.payload(q,src,index,cfgs,PROFILE) for q in batches[BATCH]["units"]]
    req(len(want)==64,"fixed batch count")
    return src,batches,units,cfgs,identity,want
def verify(db,root,identity,want):
    a=c.one(db,"SELECT * FROM research_attempt WHERE scope_id=? AND attempt_id=?",(SID,AID))
    req(json.loads(a["environment_json"])["identity"]==identity,"attempt identity drift")
    req(db.execute("PRAGMA integrity_check").fetchone()[0]=="ok" and not db.execute("PRAGMA foreign_key_check").fetchall(),"integrity")
    return w.read_pos(db,root,AID,want)
def backup(db,root,dest,identity,cursor,extra):
    req(not dest.exists(),"existing transfer");dest.mkdir(parents=True)
    with closing(sqlite3.connect(dest/"fixture.sqlite")) as dst:db.backup(dst)
    manifest=c.backup_manifest(db,reader(root))
    for e in manifest["evidence"]:
        p=dest/e["locator"];p.parent.mkdir(exist_ok=True);shutil.copyfile(root/e["locator"],p)
    m=dict(identity=identity,cursor=cursor,job=job(),db_sha256=sha(dest/"fixture.sqlite"),manifest=manifest,extra=extra)
    (dest/"manifest.json").write_bytes(w.enc(m));return m
def check_transfer(root,m,identity,want,expected_manifest_hash):
    req(sha(root/"manifest.json")==expected_manifest_hash,"transfer manifest digest")
    req(m["identity"]==identity,"input/code/config identity mismatch")
    req(sha(root/"fixture.sqlite")==m["db_sha256"],"physical DB digest")
    with closing(dbapi.open_db(root/"fixture.sqlite","ro")) as db:
        c.validate_restore(db,m["manifest"],reader(root));pos=verify(db,root,identity,want)
        req(pos==m["cursor"],"cursor manifest mismatch")
        req(c.one(db,"SELECT lifecycle FROM research_attempt WHERE attempt_id=?",(AID,))["lifecycle"]=="RUNNING","not resumable")
        req(db.execute("SELECT count(*) FROM validation_result").fetchone()[0]==pos,"foreign results")
    return pos
def crash_child(root,wantfile):
    want=json.loads(wantfile.read_bytes())
    original=w.insert_model
    def stop(*args,**kw):
        original(*args,**kw)
        os._exit(73) # actual abrupt death inside open SQL write transaction, after one domain insert
    w.insert_model=stop
    with closing(dbapi.open_db(root/"fixture.sqlite","rw")) as db:
        w.write(db,root,AID,want,N,2*N,want[N:2*N])
    raise AssertionError("child unexpectedly completed")
def produce(out,inputs):
    src,batches,units,cfgs,identity,want=prepared(out/"census",inputs)
    root=out/"store";w.initialize(root,src,batches,units,cfgs,identity)
    with closing(dbapi.open_db(root/"fixture.sqlite","rw")) as db:
        req(w.start(db,batches,BATCH,identity,probe=True)==AID,"attempt id")
        req(w.write(db,root,AID,want,0,N,want[:N]),"first checkpoint")
        before=c.logical_db_digest(db)
    p=out/"crash_payload.json";p.write_bytes(w.enc(want))
    x=subprocess.run([sys.executable,__file__,"crash","--root",str(root),"--want",str(p)],check=False)
    req(x.returncode==73,"actual crash exit code")
    p.unlink()
    with closing(dbapi.open_db(root/"fixture.sqlite","rw")) as db:
        req(verify(db,root,identity,want)==N and c.logical_db_digest(db)==before,"crash leaked SQL rows")
        req(not w.write(db,root,AID,want,0,N,want[:N]) and c.logical_db_digest(db)==before,"producer replay")
        req(reject(lambda:w.write(db,root,AID,want,2*N,3*N,want[2*N:3*N])),"gap")
        manifest=c.backup_manifest(db,reader(root))
        registered={e["locator"] for e in manifest["evidence"]}
        orphan=sorted(str(p.relative_to(root)) for p in (root/"evidence").glob("*") if str(p.relative_to(root)) not in registered)
        req(len(orphan)==1,"orphan count")
        m=backup(db,root,out/"transfer",identity,N,dict(crash_exit=x.returncode,crash_rollback=True,orphan_excluded=orphan,producer_replay_noop=True,gap_rejected=True))
        req(not any((out/"transfer"/p).exists() for p in orphan),"orphan transferred")
    result=dict(status="PASS_PRODUCER",cursor=N,job=job(),manifest_sha256=sha(out/"transfer/manifest.json"),db_sha256=m["db_sha256"],logical_sha256=w.sha(w.enc(m["manifest"]["logical_db"])),evidence=len(m["manifest"]["evidence"]),**m["extra"])
    print("VAN001_P03_PRODUCER "+c.canonical(result),flush=True)
    with open(os.environ["GITHUB_OUTPUT"],"a") as f:f.write("manifest_sha256="+result["manifest_sha256"]+"\n")
def consume(out,inputs,transfer,expected):
    started=time.monotonic()
    src,batches,units,cfgs,identity,want=prepared(out/"census",inputs)
    m=json.loads((transfer/"manifest.json").read_bytes());j=job()
    req(m["job"]["GITHUB_RUN_ID"]==j["GITHUB_RUN_ID"] and m["job"]["GITHUB_RUN_ATTEMPT"]==j["GITHUB_RUN_ATTEMPT"] and m["job"]["GITHUB_SHA"]==j["GITHUB_SHA"] and m["job"]["GITHUB_JOB"]!=j["GITHUB_JOB"],"not separate Job")
    req(check_transfer(transfer,m,identity,want,expected)==N,"initial restore")
    controls=Counter()
    for key in ("p03_source_ledger","config_sha256","plan","queue_sha256"):
        bad=copy.deepcopy(identity);bad[key]="0"*64
        req(reject(lambda:check_transfer(transfer,m,bad,want,expected)),"identity drift accepted "+key);controls[key+"_rejected"]+=1
    bad=copy.deepcopy(identity);k=next(iter(bad["p03_code"]));bad["p03_code"][k]="0"*64
    req(reject(lambda:check_transfer(transfer,m,bad,want,expected)),"code drift accepted");controls["code_rejected"]+=1
    bad=copy.deepcopy(want);bad[0]["source"]["sha256"]="0"*64
    req(reject(lambda:check_transfer(transfer,m,identity,bad,expected)),"source payload changed");controls["source_payload_rejected"]+=1
    root=out/"restored";shutil.copytree(transfer,root)
    # Negative tests only on copied transfer; original input artifact stays unchanged.
    f=root/"manifest.json";raw=f.read_bytes();f.write_bytes(raw+b" ")
    req(reject(lambda:check_transfer(root,m,identity,want,expected)),"manifest tamper");f.write_bytes(raw);controls["manifest_rejected"]+=1
    f=root/"fixture.sqlite";raw=f.read_bytes();f.write_bytes(raw+b"x")
    req(reject(lambda:check_transfer(root,m,identity,want,expected)),"DB tamper");f.write_bytes(raw);controls["db_rejected"]+=1
    with closing(dbapi.open_db(root/"fixture.sqlite","ro")) as db:
        cp=c.one(db,"SELECT result_evidence_id FROM task_checkpoint WHERE attempt_id=?",(AID,))
        ev=c.one(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(cp["result_evidence_id"],))
    f=root/ev["locator"];raw=f.read_bytes();f.write_bytes(raw+b"x")
    req(reject(lambda:check_transfer(root,m,identity,want,expected)),"evidence tamper");f.write_bytes(raw);controls["evidence_changed_rejected"]+=1
    f.unlink();req(reject(lambda:check_transfer(root,m,identity,want,expected)),"missing evidence");f.write_bytes(raw);controls["evidence_missing_rejected"]+=1
    req(check_transfer(root,m,identity,want,expected)==N,"restored copy changed")
    def finish(db,store,start):
        for i in range(start,len(want),N):
            req(time.monotonic()-started<35*60,"stop budget")
            req(w.write(db,store,AID,want,i,min(i+N,len(want)),want[i:i+N]),"resume write")
        req(verify(db,store,identity,want)==len(want),"final cursor")
        with dbapi.write_transaction(db):db.execute("UPDATE research_attempt SET lifecycle='FINISHED',ended_at=? WHERE attempt_id=?",(NOW,AID))
    with closing(dbapi.open_db(root/"fixture.sqlite","rw")) as db:
        before=c.logical_db_digest(db)
        req(not w.write(db,root,AID,want,0,N,want[:N]) and before==c.logical_db_digest(db),"restore replay")
        controls["exact_replay_noop"]+=1
        req(reject(lambda:w.write(db,root,AID,want,1,N,want[1:N])),"partial replay");controls["partial_replay_rejected"]+=1
        conflict=copy.deepcopy(want[N:2*N]);conflict[0]["source"]["sha256"]="0"*64
        req(len(conflict)==N and reject(lambda:w.write(db,root,AID,want,N,2*N,conflict)),"payload collision");controls["collision_rejected"]+=1
        req(reject(lambda:w.write(db,root,AID,want,2*N,3*N,want[2*N:3*N])),"gap");controls["gap_rejected"]+=1
        finish(db,root,N)
        logical=c.logical_db_digest(db);run_rows=c.rows(db,"SELECT * FROM research_run ORDER BY run_id");req(w.next_batch(db,batches)=="SOURCE-0001","production advanced")
        req(db.execute("SELECT count(*) FROM validation_result").fetchone()[0]==64 and db.execute("SELECT count(*) FROM task_checkpoint").fetchone()[0]==4,"result/checkpoint count")
        final=backup(db,root,out/"verified",identity,64,dict(producer=m["job"],producer_manifest_sha256=expected))
    # Independently write the exact same bounded batch without interruption; compare all logical tables.
    ref=out/"uninterrupted";w.initialize(ref,src,batches,units,cfgs,identity)
    with closing(dbapi.open_db(ref/"fixture.sqlite","rw")) as db:
        w.start(db,batches,BATCH,identity,probe=True);finish(db,ref,0)
        reference_logical=c.logical_db_digest(db);reference_manifest=c.backup_manifest(db,reader(ref))
        different=sorted(k for k,v in logical["tables"].items() if reference_logical["tables"].get(k)!=v)
        ref_rows=c.rows(db,"SELECT * FROM research_run ORDER BY run_id")
        req(len(run_rows)==len(ref_rows)==1,"run row count")
        for v in (run_rows[0],ref_rows[0]):
            req(datetime.fromisoformat(v["created_at"].replace("Z","+00:00")).tzinfo is not None,"run timestamp")
        # Independently created reference has an actual wall-clock registration time.
        # Do not mutate either DB, and permit exactly this one metadata field.
        req({k:v for k,v in run_rows[0].items() if k!="created_at"}=={k:v for k,v in ref_rows[0].items() if k!="created_at"},"run metadata differs beyond creation time")
        print("VAN001_P03_COMPARISON "+c.canonical(dict(different_tables=different,restored_created_at=run_rows[0]["created_at"],reference_created_at=ref_rows[0]["created_at"])),flush=True)
        req(set(different)<={"research_run"},"uninterrupted comparison mismatch "+str(different))
        req({k:v for k,v in logical.items() if k!="tables"}=={k:v for k,v in reference_logical.items() if k!="tables"} and set(logical["tables"])==set(reference_logical["tables"]),"logical schema drift")
        req({k:v for k,v in reference_manifest.items() if k!="logical_db"}=={k:v for k,v in final["manifest"].items() if k!="logical_db"},"uninterrupted schema/evidence manifest mismatch")
        comparison=dict(exact_tables=len(logical["tables"])-len(different),total_tables=len(logical["tables"]),different_tables=different,only_allowed_field="research_run.created_at",restored_created_at=run_rows[0]["created_at"],reference_created_at=ref_rows[0]["created_at"],reference_logical_sha256=w.sha(w.enc(reference_logical)))
    result=dict(status="PASS_BOUNDED_P03_RESTORE",gate="PARTIAL",producer_job=m["job"],consumer_job=j,producer_manifest_sha256=expected,start=16,end=64,new_units=48,duplicates=0,checkpoint_count=4,uninterrupted_comparison=comparison,controls=dict(controls),db_sha256=final["db_sha256"],manifest_sha256=sha(out/"verified/manifest.json"),logical_sha256=w.sha(w.enc(logical)),evidence=len(final["manifest"]["evidence"]),verdicts=dict(Counter(v["status"] for v in want)),rights="UNKNOWN",limits="One model batch, isolated; injected abrupt process exit, not runner termination. 35-minute actual deadline and transient retry policy untested; artifact transport only; no durable rights approval.")
    (out/"verified/summary.json").write_bytes(w.enc(result));print("VAN001_P03_CONSUMER "+c.canonical(result),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("mode",choices=("produce","consume","crash"));a.add_argument("--out",type=Path);a.add_argument("--inputs",type=Path);a.add_argument("--transfer",type=Path);a.add_argument("--manifest-sha");a.add_argument("--root",type=Path);a.add_argument("--want",type=Path);v=a.parse_args()
    if v.mode=="crash":crash_child(v.root,v.want)
    elif v.mode=="produce":produce(v.out,v.inputs)
    else:consume(v.out,v.inputs,v.transfer,v.manifest_sha)
