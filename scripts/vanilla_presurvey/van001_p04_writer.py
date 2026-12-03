#!/usr/bin/env python3
"""Bounded real P04 evidence writer, isolated proposal DB, never production approval."""
import argparse,hashlib,json,os,platform,shutil,sqlite3,subprocess
from collections import Counter
from contextlib import closing
from pathlib import Path
from mcfr import research_db as dbapi
import design_contract as c
from van001_preflight import put,reader,reject,NOW
D=Path("project/research_scope/vanilla/VAN001")
DBD=Path("project/design/research_db/DBD001")
SID="van001-p04-writer-preflight";TASK="bounded-p04-evidence";AID="attempt-1"
BATCH=256
def enc(x):return c.canonical(x).encode()
def require(ok,msg):c.require(ok,msg)
def sha(p):return c.sha(p.read_bytes())
def blob(p):return c.git_blob(p.read_bytes())
def pin(p,h):require(blob(p)==h,"pinned file changed "+str(p))
def load(p):return json.loads(p.read_bytes())
def ledger(p,h,n):
    raw=p.read_bytes();require(c.sha(raw)==h,"ledger drift "+str(p))
    rr=[json.loads(l) for l in raw.splitlines()]
    require(len(rr)==n and len({c.canonical(x["id"]) for x in rr})==n,"ledger identity/count "+str(p))
    return rr
def verdict(source_valid,evidence_valid,supported,exact):
    if not source_valid or evidence_valid is False:return "FAIL"
    if evidence_valid is None or not supported or exact is None:return "HOLD"
    return "PASS" if exact else "FAIL"
def self_test():
    for args,w in [((True,True,True,True),"PASS"),((True,True,True,False),"FAIL"),((True,None,True,True),"HOLD"),((True,False,True,True),"FAIL"),((False,True,True,True),"FAIL"),((True,True,False,True),"HOLD"),((True,True,True,None),"HOLD")]:
        require(verdict(*args)==w,"fail-closed fixture")
def prepare(base):
    self_test()
    pin(D/"SCOPE_LOCK_V1.json","f062658c88c404393befbe3cb7a796f6fb94a0f0")
    pin(D/"EXECUTION_PLAN_V1.json","0a6fa978c55678680e84cceeb7fc70ba18a84521")
    pin(D/"PREFLIGHT_P04_VERTEX_FLOAT_REVIEW.json","efa7d4daa4642b0842bfae1b3ad0e00948d2a7c5")
    pin(D/"PREFLIGHT_P04_FLOAT_DIAGNOSTIC_REVIEW.json","804ffc0d1f7177d3dbbf0a33d5cecb6b4cad6106")
    v=base/"vertex";g=base/"shader";u=base/"unsupported"
    vs=load(v/"vertex_float_summary.json");gs=load(g/"summary.json");us=load(u/"summary.json")["unsupported_dispositions"]
    vp=load(D/"PREFLIGHT_P04_VERTEX_FLOAT_REVIEW.json")["official_vertex"]["summary"]
    gp=load(D/"PREFLIGHT_P04_FLOAT_DIAGNOSTIC_REVIEW.json")["proofs"][0]["summary"]
    require(vs==vp,"official vertex result drift")
    # Exact environment binding for diagnostic color PASS. Different environment is never silently admitted.
    same_env=(gs["renderer"],gs["gl_version"])==(gp["renderer"],gp["gl_version"])
    require(gs["shader_sha256"]==gp["shader_sha256"],"shader pin mismatch")
    require(gs["exact_channel_audit"]==gp["exact_channel_audit"] and gs["exact_uv_sample_audit"]==gp["exact_uv_sample_audit"],"historical exact counts/hash drift")
    require(us["ledger_sha256"]=="db20bd9c324242623d45de8ffced968db2b506e28249af53862e143833cbf903" and us["HOLD"]==1362,"unsupported drift")
    vr=ledger(v/"vertex_float_review.jsonl",vs["ledger_sha256"],82)
    old=ledger(v/"exact_facing_holds.jsonl","0ec12c3b78adff599556f24d7aef928502e6cb58913d193d0b0f6356cd39e2b7",1020)
    ch=ledger(g/"exact_channel_holds.jsonl",gp["exact_channel_audit"]["ledger_sha256"],3279)
    sm=ledger(g/"exact_sample_holds.jsonl",gp["exact_uv_sample_audit"]["ledger_sha256"],639)
    uh=ledger(u/"unsupported_holds.jsonl",us["ledger_sha256"],1362)
    out=[];cache={}
    def src(path,expected,algorithm):
        k=(path,algorithm)
        if k not in cache:
            p=Path(path);require(p.resolve().is_relative_to(Path("1.21.11").resolve()) and p.is_file(),"source path")
            cache[k]=blob(p) if algorithm=="git" else sha(p)
        require(cache[k]==expected,"source digest "+path)
    def add(kind,id,source,proof,supported,exact,reason,**extra):
        out.append(dict(kind=kind,id=id,source=source,proof=proof,status=verdict(True,True,supported,exact),reason=reason,**extra))
    for q in vr:
        src(q["id"][0],q["source_blob"],"git")
        ok=q["official_vertices"]==q["float_vertices"] and q["official_direction"]==q["float_direction"] and q["previous_direction"]!=q["official_direction"]
        add("DIRECTION_RECOVERED",q["id"],q["source_blob"],vs["ledger_sha256"],True,ok,"BOUNDED_FIXED_VERTEX_DIRECTION",occurrences=len(q["occurrences"]))
    require(sum(q["occurrences"] for q in out)==126,"recovered occurrence denominator")
    for q in old:
        if q["official_direction"]!="NULL":continue
        src(q["id"][0],q["provider_blob"],"git")
        add("DEGENERATE_FACE",q["id"],q["provider_blob"],"0ec12c3b78adff599556f24d7aef928502e6cb58913d193d0b0f6356cd39e2b7",False,None,"NULL_NOT_RENDER_APPROVAL",occurrences=len(q["occurrences"]))
    channels={tuple(q["id"]) for q in ch}
    for q in ch:
        src(q["id"][0],q["source_blob"],"git");src(q["id"][0]+".mcmeta",q["metadata_blob"],"git")
        require(q["status"]=="HOLD" and q["numerator"]%1000==500 and q["actual"]==q["expected"]-1,"channel evidence")
        add("HISTORICAL_CHANNEL",q["id"],q["source_blob"],gp["exact_channel_audit"]["ledger_sha256"],False,None,"LOCKED_EXACT_HALF_TIE")
    for q in sm:
        require(q["status"]=="HOLD" and q["channel_ids"] and all(tuple(x) in channels for x in q["channel_ids"]),"sample channel join")
        add("HISTORICAL_UV_SAMPLE",q["id"],None,gp["exact_uv_sample_audit"]["ledger_sha256"],False,None,"LOCKED_EXACT_SAMPLE")
    for q in uh:
        src(q["source_path"],q["source_sha256"],"sha256")
        require(q["status"]=="HOLD","unsupported promoted")
        add("UNSUPPORTED_"+q["kind"],q["id"],q["source_sha256"],us["ledger_sha256"],False,None,q["reason"])
    vc=vs["counts"];gc=gs["float_diagnostic"]["counts"]
    add("BOUNDED_DIRECTION_AGGREGATE","fixed-73610",None,sha(v/"vertex_float_summary.json"),True,vc["direction_match"]==vc["total"]==73610 and vc["exact_coordinate_components"]==883320 and vs["max_component_error"]==0,"DIRECTION_ONLY_NOT_RENDER",occurrences=73610)
    add("BOUNDED_SHADER_AGGREGATE","fixed-4814848",None,sha(g/"summary.json"),same_env,gc["candidate_equal"]==gc["float_bit_equal"]==gc["rgba32f_round_equal"]==gc["total"]==4814848,"ENVIRONMENT_BOUND_DIAGNOSTIC_ONLY",occurrences=4814848)
    expected={"DIRECTION_RECOVERED":82,"DEGENERATE_FACE":160,"HISTORICAL_CHANNEL":3279,"HISTORICAL_UV_SAMPLE":639,"UNSUPPORTED_OPTION":178,"UNSUPPORTED_RENDER_SLOT":350,"UNSUPPORTED_TEXEL_SAMPLE":834,"BOUNDED_DIRECTION_AGGREGATE":1,"BOUNDED_SHADER_AGGREGATE":1}
    require(Counter(q["kind"] for q in out)==expected,"typed denominators")
    require(len({(q["kind"],c.canonical(q["id"])) for q in out})==len(out),"duplicate unit")
    code=[Path(__file__),Path("scripts/vanilla_presurvey/van001_preflight.py"),DBD/"design_contract.py",DBD/"schema_proposal.sql",Path("src/mcfr/research_db.py"),Path(".github/workflows/van001-p04-writer.yml")]
    code+=sorted(Path("src/mcfr").glob("research_schema*.sql"))
    return out,dict(scope=sha(D/"SCOPE_LOCK_V1.json"),plan=sha(D/"EXECUTION_PLAN_V1.json"),code={str(p):sha(p) for p in code},head=subprocess.check_output(["git","rev-parse","HEAD"],text=True).strip(),run=os.environ.get("GITHUB_RUN_ID"),python=platform.python_version(),sqlite=sqlite3.sqlite_version,rows_sha256=c.sha(enc(out)),same_shader_environment=same_env,rights="UNKNOWN",approval="PREFLIGHT_ONLY")
def evidence(db,root,raw):
    h=c.sha(raw);eid="p04-"+h;loc="evidence/"+eid+".json";p=root/loc;p.parent.mkdir(exist_ok=True)
    if p.exists():require(p.read_bytes()==raw,"evidence conflict")
    else:
        tmp=p.with_suffix(".tmp")
        with tmp.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
        os.replace(tmp,p)
    if not c.rows(db,"SELECT 1 FROM evidence_item WHERE evidence_id=?",(eid,)):
        put(db,"evidence_item",evidence_id=eid,content_sha256=h,byte_count=len(raw),locator=loc,storage_kind="LOCAL_ARCHIVE",retention_state="VERIFIED_AVAILABLE",verified_at=NOW,rights_state="UNKNOWN",origin_kind="DERIVED")
    c.require_evidence(db,eid,reader(root));return eid
def initialize(root,rr,identity):
    require(not root.exists(),"refuse existing DB");root.mkdir(parents=True)
    path=root/"fixture.sqlite";dbapi.initialize(path)
    with closing(dbapi.open_db(path,"rw")) as db:
        c.apply_proposal(db,(DBD/"schema_proposal.sql").read_text())
        with dbapi.write_transaction(db):
            plan=evidence(db,root,enc(identity));draft=evidence(db,root,enc({"draft":True}))
            source=load(D/"SCOPE_LOCK_V1.json")["source"]
            dbapi.register_release(db,dict(release_key=SID,profile="vanilla",target_id="minecraft",version="1.21.11",minecraft_version="1.21.11",loader="vanilla",pin_algorithm="SHA256",pin_digest=source["official_client_sha256"],source="bounded P04 preflight"),[])
            dbapi.create_run(db,SID,SID,"REVALIDATE",None)
            put(db,"research_scope",scope_id=SID,run_id=SID,revision=1,manifest_evidence_id=draft,plan_evidence_id=plan,manifest_sha256=c.sha(enc({"draft":True})),plan_sha256=c.sha(enc(identity)),lifecycle="DRAFT")
            ih=c.sha(enc(identity))
            put(db,"research_task",scope_id=SID,task_id=TASK,task_kind="P04_BOUNDED_REAL_EVIDENCE",ordinal=0,input_sha256=ih,tool_version="p04-writer-1",config_json=c.canonical({"batch":BATCH,"approval":"PREFLIGHT_ONLY"}))
            for i,q in enumerate(rr):
                k=f"u{i:05d}"
                put(db,"scope_unit",scope_id=SID,unit_id=k,unit_kind=q["kind"],unit_key=c.canonical(q["id"]),required=1,definition_json=c.canonical({a:q[a] for a in ("kind","id","source","proof")}))
                put(db,"validation_requirement",scope_id=SID,requirement_id=k,unit_id=k,task_id=TASK,check_kind="P04_BOUNDED",mandatory=1,expected_json=c.canonical({"reason":q["reason"],"approval":"PREFLIGHT_ONLY"}))
            raw=enc({"scope_fingerprint":c.scope_fingerprint(db,SID)});mid=evidence(db,root,raw)
            db.execute("UPDATE research_scope SET manifest_evidence_id=?,manifest_sha256=?,lifecycle='LOCKED',locked_at=?,approved_by=? WHERE scope_id=?",(mid,c.sha(raw),NOW,"bounded-preflight-not-operation",SID))
            put(db,"research_attempt",scope_id=SID,task_id=TASK,attempt_id=AID,attempt_no=1,input_sha256=ih,lifecycle="RUNNING",started_at=NOW,environment_json=c.canonical(identity))
def verify(db,root,rr,identity):
    read=reader(root);s=c.locked_scope(db,SID,read)
    require(load(root/c.one(db,"SELECT locator FROM evidence_item WHERE evidence_id=?",(s["plan_evidence_id"],))["locator"])==identity,"identity mismatch")
    pos=c.validate_checkpoint(db,SID,AID,read)
    actual=c.rows(db,"SELECT * FROM validation_result WHERE scope_id=? AND attempt_id=? ORDER BY result_id",(SID,AID))
    require(len(actual)==pos<=len(rr),"cursor/result count")
    start=0
    for cp in c.rows(db,"SELECT * FROM task_checkpoint WHERE scope_id=? AND attempt_id=? ORDER BY batch_no",(SID,AID)):
        end=cp["next_position"];eid=cp["result_evidence_id"]
        ev=c.one(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(eid,))
        require(read(ev)==enc(rr[start:end]),"batch evidence mismatch")
        for i in range(start,end):
            a=actual[i];q=rr[i];k=f"u{i:05d}"
            require(a["result_id"]==k and a["requirement_id"]==k and a["status"]==q["status"] and a["actual_json"]==enc(q).decode() and a["evidence_id"]==eid and a["independent_reference"]==1,"saved row mismatch")
        start=end
    require(start==pos and db.execute("PRAGMA integrity_check").fetchone()[0]=="ok" and not db.execute("PRAGMA foreign_key_check").fetchall(),"integrity")
    require(not c.rows(db,"SELECT 1 FROM evidence_item WHERE rights_state<>'UNKNOWN'"),"rights promotion")
    return pos
def write_batch(db,root,rr,identity,start,end,inject=False):
    pos=verify(db,root,rr,identity)
    if end<=pos:
        require(start>=0 and start<end and end<=len(rr),"retry range");return False
    require(start==pos and start<end<=min(len(rr),start+BATCH),"out of order batch")
    with dbapi.write_transaction(db):
        eid=evidence(db,root,enc(rr[start:end]))
        for i in range(start,end):
            q=rr[i];k=f"u{i:05d}"
            put(db,"validation_result",scope_id=SID,result_id=k,requirement_id=k,attempt_id=AID,status=q["status"],actual_json=enc(q).decode(),evidence_id=eid,independent_reference=1,reason=q["reason"])
        if inject:raise ValueError("injected rollback")
        require(c.append_checkpoint(db,SID,AID,end,eid,reader(root),committed_at=NOW),"checkpoint")
    return True
def producer(root,transfer,rr,identity):
    initialize(root,rr,identity)
    with closing(dbapi.open_db(root/"fixture.sqlite","rw")) as db:
        require(write_batch(db,root,rr,identity,0,BATCH),"first")
        before=c.logical_db_digest(db)
        require(reject(lambda:write_batch(db,root,rr,identity,BATCH,2*BATCH,True)) and c.logical_db_digest(db)==before,"rollback")
        require(verify(db,root,rr,identity)==BATCH,"rollback cursor")
        require(not write_batch(db,root,rr,identity,0,BATCH) and c.logical_db_digest(db)==before,"retry")
        require(reject(lambda:write_batch(db,root,rr,identity,2*BATCH,3*BATCH)),"gap")
        # Transfer only committed evidence, never orphan files.
        require(not transfer.exists(),"existing transfer");transfer.mkdir(parents=True)
        with closing(sqlite3.connect(transfer/"fixture.sqlite")) as dest:db.backup(dest)
        manifest=c.backup_manifest(db,reader(root))
        for e in manifest["evidence"]:
            p=transfer/e["locator"];p.parent.mkdir(exist_ok=True);shutil.copyfile(root/e["locator"],p)
        (transfer/"manifest.json").write_bytes(enc(dict(identity=identity,producer_job=os.environ.get("GITHUB_JOB"),cursor=BATCH,db_sha256=sha(transfer/"fixture.sqlite"),manifest=manifest)))
    print("VAN001_REAL_WRITER_PRODUCER "+c.canonical(dict(status="PASS_BOUNDED",cursor=BATCH,rollback=True,retry_no_write=True,gap_rejected=True,manifest_sha256=sha(transfer/"manifest.json"))),flush=True)
def consumer(root,transfer,rr,identity):
    m=load(transfer/"manifest.json");require(m["identity"]==identity and m["producer_job"]!=os.environ.get("GITHUB_JOB"),"restore identity/job")
    require(sha(transfer/"fixture.sqlite")==m["db_sha256"] and not root.exists(),"backup digest")
    shutil.copytree(transfer,root)
    with closing(dbapi.open_db(root/"fixture.sqlite","rw")) as db:
        c.validate_restore(db,m["manifest"],reader(root));start=verify(db,root,rr,identity);require(start==BATCH==m["cursor"],"resume cursor")
        first=c.one(db,"SELECT locator FROM evidence_item WHERE evidence_id=(SELECT evidence_id FROM validation_result WHERE result_id='u00000')")
        p=root/first["locator"];raw=p.read_bytes()
        p.write_bytes(b"tampered");require(reject(lambda:verify(db,root,rr,identity)),"tamper");p.write_bytes(raw)
        p.unlink();require(reject(lambda:verify(db,root,rr,identity)),"missing");p.write_bytes(raw)
        wrong={**identity,"rows_sha256":"wrong"};require(reject(lambda:verify(db,root,rr,wrong)),"identity")
        for i in range(start,len(rr),BATCH):require(write_batch(db,root,rr,identity,i,min(i+BATCH,len(rr))),"batch")
        require(verify(db,root,rr,identity)==len(rr),"final cursor")
        before=c.logical_db_digest(db);require(not write_batch(db,root,rr,identity,0,BATCH) and before==c.logical_db_digest(db),"replay mutated")
        with dbapi.write_transaction(db):
            db.execute("UPDATE research_attempt SET lifecycle='FINISHED',ended_at=? WHERE scope_id=? AND attempt_id=?",(NOW,SID,AID))
        counts={}
        for kind in sorted({q["kind"] for q in rr}):
            selected=c.latest_results(db,SID,kind);result=c.assessment(db,SID,kind,selected,reader(root));counts[kind]=result
            require(result["expected"]==result["attempted"]==sum(q["kind"]==kind for q in rr),"assessment denominator")
            require(result["passed"]==sum(q["kind"]==kind and q["status"]=="PASS" for q in rr) and result["held"]==sum(q["kind"]==kind and q["status"]=="HOLD" for q in rr) and result["failed"]==sum(q["kind"]==kind and q["status"]=="FAIL" for q in rr),"assessment status")
        require(verify(db,root,rr,identity)==len(rr),"final read")
        result=dict(status="PARTIAL",approval="PREFLIGHT_ONLY",start=start,end=len(rr),rows=len(rr),duplicates=0,typed_assessments=counts,verdict_counts=dict(Counter(q["status"] for q in rr)),checkpoint_count=db.execute("SELECT count(*) FROM task_checkpoint").fetchone()[0],tamper_rejected=True,missing_rejected=True,identity_rejected=True,replay_no_write=True,rights="UNKNOWN",producer_job=m["producer_job"],consumer_job=os.environ.get("GITHUB_JOB"),manifest_sha256=sha(transfer/"manifest.json"),identity=identity,logical_db_sha256=c.sha(enc(c.logical_db_digest(db))))
    (root/"writer_summary.json").write_bytes(enc(result));print("VAN001_REAL_WRITER_CONSUMER "+c.canonical(result),flush=True)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("mode",choices=["producer","consumer"]);ap.add_argument("--inputs",type=Path,required=True);ap.add_argument("--root",type=Path,required=True);ap.add_argument("--transfer",type=Path,required=True);a=ap.parse_args()
    rr,i=prepare(a.inputs)
    (producer if a.mode=="producer" else consumer)(a.root,a.transfer,rr,i)
