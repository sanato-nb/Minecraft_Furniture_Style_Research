#!/usr/bin/env python3
"""VAN001 bounded preflight only. Synthetic evidence; no production or real research DB."""
import argparse, hashlib, json, os, platform, shutil, sqlite3, subprocess, sys, tempfile
from contextlib import closing
from pathlib import Path
from mcfr import research_db as old
import design_contract as c
from van001_plan_census import main as census

ROOT=Path.cwd().resolve()
D=ROOT/"project/research_scope/vanilla/VAN001"
DBD=ROOT/"project/design/research_db/DBD001"
PLAN=D/"EXECUTION_PLAN_V1.json"
SCOPE=D/"SCOPE_LOCK_V1.json"
NOW="2026-11-29T00:00:00Z"
SID="preflight-scope"; AID="preflight-attempt"; TASK="fixture-writer"
# Independently predetermined outcomes, synthetic integers only.
INPUTS=[{"a":2,"b":3},{"a":5,"b":7},{"a":0,"b":9},{"a":11,"b":13},{"a":3,"b":4},{"a":8,"b":8}]
EXPECTED=[6,35,0,143,12,64]
CONFIG={"kind":"synthetic_writer_preflight","schema":"DBD001-proposal","units":6,"batch_max":2}
def enc(x):return c.canonical(x).encode()
def require(v,m):c.require(v,m)
def digest(p):return c.sha(p.read_bytes())
def gitblob(p):return subprocess.check_output(["git","hash-object",str(p)],text=True).strip()
def identity():
    paths=[PLAN,SCOPE,DBD/"schema_proposal.sql",DBD/"design_contract.py",ROOT/"scripts/vanilla_presurvey/van001_preflight.py",ROOT/".github/workflows/van001-preflight.yml",ROOT/"src/mcfr/research_db.py",*[ROOT/"src/mcfr"/p for p in ("research_schema.sql","research_schema_v2.sql","research_schema_v3.sql","research_schema_v4.sql")]]
    return dict(scope_sha256=digest(SCOPE),plan_sha256=digest(PLAN),input_sha256=c.sha(enc(INPUTS)),config_sha256=c.sha(enc(CONFIG)),code={str(p.relative_to(ROOT)):digest(p) for p in paths},python=platform.python_version(),sqlite=sqlite3.sqlite_version)
def p01(out):
    p=json.loads(PLAN.read_bytes());s=json.loads(SCOPE.read_bytes())
    require(gitblob(SCOPE)==p["scope_blob"]=="f062658c88c404393befbe3cb7a796f6fb94a0f0","scope")
    require(gitblob(PLAN)=="0a6fa978c55678680e84cceeb7fc70ba18a84521","plan")
    require(gitblob(ROOT/"scripts/vanilla_presurvey/van001_plan_census.py")==p["census_code_blob"],"census code")
    census(out)
    actual=json.loads((out/"summary.json").read_bytes())
    expected=p["census"]["summary"]
    require(actual==expected,"planning census full summary mismatch")
    require(len(s["source_pins"])==11 and len(actual["locked_ledgers"])==4 and len(actual["ledgers"])==8,"denominator")
    print("VAN_PREFLIGHT_P01 "+c.canonical(dict(status="PASS",source_pins=11,scope_ledgers=4,plan_ledgers=8,plan_blob=gitblob(PLAN),scope_blob=gitblob(SCOPE),identity=identity())),flush=True)
def put(db,table,**kw):
    db.execute("INSERT INTO "+table+" ("+",".join(kw)+") VALUES ("+",".join("?" for _ in kw)+")",tuple(kw.values()))
def reader(root):
    def read(e):
        p=root/e["locator"]
        require(p.resolve().is_relative_to(root.resolve()) and not p.is_symlink(),"unsafe evidence path")
        return p.read_bytes()
    return read
def evidence(db,root,raw,role):
    h=c.sha(raw);eid=role+"-"+h;loc="evidence/"+eid+".json";p=root/loc
    p.parent.mkdir(exist_ok=True)
    existing=c.rows(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(eid,))
    if p.exists():require(digest(p)==h,"file conflict")
    else:
        tmp=p.with_suffix(".tmp")
        with tmp.open("xb") as stream:
            stream.write(raw);stream.flush();os.fsync(stream.fileno())
        os.replace(tmp,p)
    if not existing:put(db,"evidence_item",evidence_id=eid,content_sha256=h,byte_count=len(raw),locator=loc,storage_kind="LOCAL_ARCHIVE",retention_state="VERIFIED_AVAILABLE",verified_at=NOW,rights_state="ALLOWED",origin_kind="DERIVED")
    c.require_evidence(db,eid,reader(root))
    return eid
def schema_rows(db):
    return c.rows(db,"SELECT type,name,tbl_name,sql FROM sqlite_schema WHERE name NOT LIKE 'sqlite_%' ORDER BY type,name")
def initialize(root):
    require(not root.exists(),"refuse existing fixture directory");root.mkdir(parents=True)
    path=root/"fixture.sqlite";old.initialize(path)
    with closing(old.open_db(path,"rw")) as db:
        baseline=schema_rows(db);old_id=old.db_identity(db)
        c.apply_proposal(db,(DBD/"schema_proposal.sql").read_text())
        after=schema_rows(db)
        require(all(x in after for x in baseline) and old.db_identity(db)==old_id,"v4 compatibility")
        tables={x["name"] for x in after if x["type"]=="table"}
        amap=json.loads((DBD/"area_map.json").read_bytes())
        names={x["name"] for x in after}
        require(len(amap["areas"])==14 and all(set(x["entities"])<=names for x in amap["areas"]),"area map")
        with old.write_transaction(db):
            iid=identity()
            plan=evidence(db,root,enc(iid),"identity")
            draft=evidence(db,root,enc({"draft":True}),"draft")
            old.register_release(db,dict(release_key="preflight-synthetic",profile="vanilla",target_id="synthetic",version="0",minecraft_version="1.21.11",loader="vanilla",pin_algorithm="SHA256",pin_digest=c.sha(enc(INPUTS)),source="synthetic preflight"),[])
            old.create_run(db,"preflight-run","preflight-synthetic","NEW",None)
            put(db,"research_scope",scope_id=SID,run_id="preflight-run",revision=1,manifest_evidence_id=draft,plan_evidence_id=plan,manifest_sha256=c.sha(enc({"draft":True})),plan_sha256=c.sha(enc(iid)),lifecycle="DRAFT")
            input_hash=c.sha(enc(iid))
            put(db,"research_task",scope_id=SID,task_id=TASK,task_kind="SYNTHETIC_WRITER",ordinal=0,input_sha256=input_hash,tool_version="preflight-1",config_json=c.canonical(CONFIG))
            for i,x in enumerate(INPUTS):
                put(db,"scope_unit",scope_id=SID,unit_id=f"u{i}",unit_kind="SYNTHETIC",unit_key=f"u{i}",required=1,definition_json=c.canonical(x))
                put(db,"validation_requirement",scope_id=SID,requirement_id=f"q{i}",unit_id=f"u{i}",task_id=TASK,check_kind="FIXTURE_PRODUCT",mandatory=1,expected_json=c.canonical(EXPECTED[i]))
            manifest=enc({"scope_fingerprint":c.scope_fingerprint(db,SID)})
            mid=evidence(db,root,manifest,"manifest")
            db.execute("UPDATE research_scope SET manifest_evidence_id=?,manifest_sha256=?,lifecycle='LOCKED',locked_at=?,approved_by=? WHERE scope_id=?",(mid,c.sha(manifest),NOW,"synthetic-only",SID))
            put(db,"research_attempt",scope_id=SID,task_id=TASK,attempt_id=AID,attempt_no=1,input_sha256=input_hash,lifecycle="RUNNING",started_at=NOW,environment_json=c.canonical({"job":os.environ.get("GITHUB_JOB","local"),"identity":iid}))
        require(len(tables)==51,"schema count")
        print("VAN_PREFLIGHT_SCHEMA "+c.canonical(dict(existing_tables=8,total_tables=len(tables),area_mapping=14,app_id=old_id[0],user_version=old_id[1],status="PASS")),flush=True)
def verify(db,root,iid=None):
    iid=identity() if iid is None else iid
    read=reader(root)
    s=c.locked_scope(db,SID,read)
    actual=json.loads(read(c.one(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(s["plan_evidence_id"],))))
    require(actual==iid,"input/code/config/environment identity mismatch")
    pos=c.validate_checkpoint(db,SID,AID,read)
    rr=c.rows(db,"SELECT * FROM validation_result WHERE scope_id=? AND attempt_id=? ORDER BY result_id",(SID,AID))
    require(len(rr)==pos and pos<=len(INPUTS),"result/cursor mismatch")
    for i,row in enumerate(rr):
        raw=enc(dict(unit=i,value=EXPECTED[i]))
        require(row["result_id"]==f"r{i}" and row["requirement_id"]==f"q{i}" and row["status"]=="PASS" and row["actual_json"]==raw.decode(),"noncontiguous or invalid result")
        require(c.require_evidence(db,row["evidence_id"],read) is None,"evidence")
        require(read(c.one(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(row["evidence_id"],)))==raw,"result content mismatch")
    require(db.execute("PRAGMA integrity_check").fetchone()[0]=="ok" and not db.execute("PRAGMA foreign_key_check").fetchall(),"sqlite integrity")
    return pos
def write_one(db,root,i,value,inject=False):
    pos=verify(db,root)
    raw=enc(dict(unit=i,value=value))
    if i<pos:
        existing=c.one(db,"SELECT * FROM validation_result WHERE scope_id=? AND result_id=?",(SID,f"r{i}"))
        require(existing["actual_json"]==raw.decode(),"conflicting retry")
        return False
    require(i==pos and value==EXPECTED[i],"out of order or invalid fixture value")
    with old.write_transaction(db):
        eid=evidence(db,root,raw,"result")
        put(db,"validation_result",scope_id=SID,result_id=f"r{i}",requirement_id=f"q{i}",attempt_id=AID,status="PASS",actual_json=raw.decode(),evidence_id=eid,independent_reference=1,reason="synthetic expected arithmetic")
        if inject:raise ValueError("injected rollback after row before checkpoint")
        require(c.append_checkpoint(db,SID,AID,i+1,eid,reader(root),committed_at=NOW),"checkpoint")
    return True
def reject(fn):
    try:fn()
    except (ValueError,sqlite3.Error,OSError):return True
    raise AssertionError("negative accepted")
def quarantine(db,root):
    used={e["locator"] for e in c.rows(db,"SELECT locator FROM evidence_item")}
    files=[p for p in (root/"evidence").iterdir() if str(p.relative_to(root)) not in used]
    if files:
        q=root/"quarantine";q.mkdir(exist_ok=True)
        for p in files:os.replace(p,q/p.name)
    return len(files)
def snapshot(root,transfer):
    require(not transfer.exists(),"transfer already exists")
    transfer.mkdir(parents=True)
    with closing(old.open_db(root/"fixture.sqlite","ro")) as db,closing(sqlite3.connect(transfer/"fixture.sqlite")) as dest:
        pos=verify(db,root)
        db.backup(dest)
        manifest=c.backup_manifest(db,reader(root))
        for e in manifest["evidence"]:
            p=transfer/e["locator"];p.parent.mkdir(exist_ok=True);shutil.copyfile(root/e["locator"],p)
    data=dict(identity=identity(),cursor=pos,db_sha256=digest(transfer/"fixture.sqlite"),manifest=manifest,producer_job=os.environ.get("GITHUB_JOB"))
    (transfer/"manifest.json").write_bytes(enc(data))
    return c.sha(enc(data))
def restore(root,transfer):
    require(not root.exists(),"restore target exists")
    m=json.loads((transfer/"manifest.json").read_bytes())
    require(m["identity"]==identity() and m["producer_job"]!=os.environ.get("GITHUB_JOB"),"restore identity/job mismatch")
    require(digest(transfer/"fixture.sqlite")==m["db_sha256"],"snapshot file digest")
    shutil.copytree(transfer,root)
    with closing(old.open_db(root/"fixture.sqlite","rw")) as db:
        c.validate_restore(db,m["manifest"],reader(root))
        require(verify(db,root)==m["cursor"],"cursor mismatch")
    return m
def producer(root,transfer):
    initialize(root)
    with closing(old.open_db(root/"fixture.sqlite","rw")) as db:
        require(write_one(db,root,0,INPUTS[0]["a"]*INPUTS[0]["b"]),"first")
        before=c.logical_db_digest(db)
        require(reject(lambda:write_one(db,root,1,EXPECTED[1],inject=True)),"rollback")
        require(c.logical_db_digest(db)==before and verify(db,root)==1,"rollback changed DB")
        orphan=quarantine(db,root);require(orphan==1,"orphan quarantine")
        for i in (1,2):require(write_one(db,root,i,INPUTS[i]["a"]*INPUTS[i]["b"]),"write")
        before=c.logical_db_digest(db)
        require(not write_one(db,root,2,EXPECTED[2]) and c.logical_db_digest(db)==before,"retry mutated DB")
        reject(lambda:write_one(db,root,2,999));reject(lambda:write_one(db,root,4,EXPECTED[4]))
        require(verify(db,root)==3,"producer cursor")
    h=snapshot(root,transfer)
    print("VAN_PREFLIGHT_PRODUCER "+c.canonical(dict(cursor=3,rollback=True,quarantine=orphan,idempotent=True,conflict_rejected=True,gap_rejected=True,manifest_sha256=h,job=os.environ.get("GITHUB_JOB"))),flush=True)
def consumer(root,transfer):
    m=restore(root,transfer)
    with closing(old.open_db(root/"fixture.sqlite","rw")) as db:
        start=verify(db,root);require(start==3,"start")
        negative={}
        for key in ("input_sha256","config_sha256","plan_sha256","scope_sha256","code"):
            wrong=json.loads(c.canonical(identity()))
            wrong[key]="wrong"
            negative[key]=reject(lambda:verify(db,root,wrong))
        e=c.one(db,"SELECT * FROM evidence_item WHERE evidence_id=(SELECT evidence_id FROM validation_result WHERE result_id='r0')")
        path=root/e["locator"];raw=path.read_bytes()
        path.write_bytes(b"tampered")
        negative["evidence_tamper"]=reject(lambda:verify(db,root))
        path.write_bytes(raw)
        path.unlink();negative["evidence_missing"]=reject(lambda:verify(db,root));path.write_bytes(raw)
        require(verify(db,root)==3,"restored evidence")
        for i in range(start,len(INPUTS)):require(write_one(db,root,i,INPUTS[i]["a"]*INPUTS[i]["b"]),"resume write")
        before=c.logical_db_digest(db)
        require(not any(write_one(db,root,i,v) for i,v in enumerate(EXPECTED)) and c.logical_db_digest(db)==before,"repeat wrote rows")
        with old.write_transaction(db):db.execute("UPDATE research_attempt SET lifecycle='FINISHED',ended_at=? WHERE scope_id=? AND attempt_id=?",(NOW,SID,AID))
        require(verify(db,root)==6,"final cursor")
        counts={k:db.execute("SELECT count(*) FROM "+k).fetchone()[0] for k in ("validation_result","task_checkpoint")}
        require(counts=={"validation_result":6,"task_checkpoint":6},"final counts")
    print("VAN_PREFLIGHT_CONSUMER "+c.canonical(dict(start=start,end=6,counts=counts,duplicates=0,replay_writes=0,negative=negative,producer_job=m["producer_job"],consumer_job=os.environ.get("GITHUB_JOB"),transfer_manifest_sha256=digest(transfer/"manifest.json"),status="PASS_SYNTHETIC_WRITER_CROSS_JOB")),flush=True)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("mode",choices=["p01","producer","consumer"]);ap.add_argument("--root",required=True,type=Path);ap.add_argument("--transfer",type=Path);a=ap.parse_args()
    if a.mode=="p01":p01(a.root)
    elif a.mode=="producer":producer(a.root,a.transfer)
    else:consumer(a.root,a.transfer)
