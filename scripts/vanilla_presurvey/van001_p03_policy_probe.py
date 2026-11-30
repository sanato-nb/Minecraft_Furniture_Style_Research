"""Exercise actual locked MODEL-0010 writer with Linux lease, real SQLite BUSY and budget boundaries."""
import argparse,copy,json,os,sqlite3,subprocess,sys,time
from collections import Counter
from contextlib import closing
from pathlib import Path
import design_contract as c
import van001_queue_writer as w
import van001_p03_resume as resume
from van001_preflight import reader,NOW
from van001_p03_execution_policy import Policy,WriterBusy,writer_lease,STOP_SECONDS,MAX_BATCHES,MAX_RETRIES,MAX_UNITS
from mcfr import research_db as dbapi
B=resume.BATCH;A=resume.AID;S=w.SID
def req(v,msg):c.require(v,msg)
def child(root,crash):
    try:
        with writer_lease(root):
            if crash:os._exit(73)
    except WriterBusy:sys.exit(75)
def run(out,inputs):
    began=time.monotonic()
    src,batches,units,cfgs,identity,want=resume.prepared(out/"census",inputs)
    plan=w.load(w.D/"EXECUTION_PLAN_V1.json")["batches"]["job_budget"]
    req((plan["stop_new_units_at_minutes"]*60,plan["timeout_minutes"],plan["max_batches_per_job"],plan["retry_limit"])==(STOP_SECONDS,45,MAX_BATCHES,MAX_RETRIES) and MAX_UNITS==w.MAX,"locked budget drift")
    identity["p03_policy_code"]={p:resume.sha(Path(p)) for p in ("scripts/vanilla_presurvey/van001_p03_execution_policy.py","scripts/vanilla_presurvey/van001_p03_policy_probe.py",".github/workflows/van001-p03-policy.yml")}
    root=out/"store";w.initialize(root,src,batches,units,cfgs,identity)
    log=out/"events.jsonl";controls={}
    cmd=[sys.executable,__file__,"lease","--root",str(root)]
    req(subprocess.run(cmd+["--crash"],check=False).returncode==73,"lease crash")
    with writer_lease(root):
        req(subprocess.run(cmd,check=False).returncode==75,"second process lease accepted")
        controls["crashed_owner_released_lease"]=True;controls["concurrent_process_rejected"]=True
        with closing(dbapi.open_db(root/"fixture.sqlite","rw")) as db, closing(dbapi.open_db(root/"fixture.sqlite","rw")) as blocker:
            db.execute("PRAGMA busy_timeout=0")
            w.start(db,batches,B,identity,probe=True)
            def pos():return resume.verify(db,root,identity,want)
            def write(i,j,values=None):return w.write(db,root,A,want,i,j,want[i:j] if values is None else values)
            before=c.logical_db_digest(db);blocker.execute("BEGIN IMMEDIATE")
            waits=[]
            def release_after_two(delay):
                waits.append(delay);time.sleep(delay)
                if len(waits)==2:blocker.rollback()
            p=Policy(log,"busy_then_success",began,[B],pause=release_after_two)
            req(p.execute(B,0,16,lambda:write(0,16))=="COMMITTED" and len(waits)==2 and pos()==16,"transient recovery")
            controls["actual_busy_recovered_after_two_retries"]=True
            before=c.logical_db_digest(db);blocker.execute("BEGIN IMMEDIATE")
            try:
                p=Policy(log,"busy_exhaustion",time.monotonic(),[B])
                req(p.execute(B,16,32,lambda:write(16,32))=="HOLD_RETRY_EXHAUSTED","busy exhaustion")
                req(p.execute(B,16,32,lambda:write(16,32))=="STOP_TERMINAL_OR_RETRY_LIMIT","extra retry accepted")
            finally:blocker.rollback()
            req(pos()==16 and c.logical_db_digest(db)==before,"busy exhaustion changed DB")
            controls["retry_exhaustion_no_rows"]=True
            bad=copy.deepcopy(want[16:32]);bad[0]["source"]["sha256"]="0"*64
            p=Policy(log,"deterministic_mismatch",time.monotonic(),[B])
            req(p.execute(B,16,32,lambda:write(16,32,bad))=="FAIL_DETERMINISTIC","deterministic mismatch retried")
            req(p.execute(B,16,32,lambda:write(16,32))=="STOP_TERMINAL_OR_RETRY_LIMIT","same invocation correction")
            req(pos()==16 and c.logical_db_digest(db)==before,"deterministic failure changed DB")
            controls["deterministic_fail_no_retry"]=True
            # New invocation is an explicit correction/retest, not a transient retry.
            # Offset start only for accelerated real monotonic-clock deadline test.
            started=time.monotonic()-(STOP_SECONDS-2)
            p=Policy(log,"accelerated_deadline",started,[B])
            req(p.execute(B,16,32,lambda:write(16,32))=="COMMITTED","pre-deadline write")
            wait=max(0,STOP_SECONDS-p.elapsed()+.02)
            time.sleep(wait)
            before=c.logical_db_digest(db)
            req(p.execute(B,32,48,lambda:write(32,48))=="STOP_DEADLINE" and pos()==32 and c.logical_db_digest(db)==before,"deadline leaked write")
            controls["real_clock_offset_deadline_no_rows"]=True
            # Exact boundary and batch cap fixtures use synthetic clock / callbacks only.
            calls=[];clock=[STOP_SECONDS-.001]
            p=Policy(log,"boundary_fixture",0,[B],clock=lambda:clock[0])
            req(p.execute(B,0,1,lambda:calls.append(1) or True)=="COMMITTED","before boundary")
            clock[0]=STOP_SECONDS
            req(p.execute(B,1,2,lambda:calls.append(2) or True)=="STOP_DEADLINE" and calls==[1],"exact boundary")
            controls["exact_35_minute_boundary"]=True
            fake=[f"fixture-{i}" for i in range(5)]
            p=Policy(log,"batch_cap_fixture",0,fake,clock=lambda:0)
            for b in fake[:4]:req(p.execute(b,0,1,lambda:True)=="COMMITTED","batch admission")
            req(p.execute(fake[4],0,1,lambda:True)=="STOP_BATCH_LIMIT","fifth batch accepted")
            req(p.execute(fake[0],1,18,lambda:True)=="FAIL_POLICY","checkpoint cap accepted")
            controls["four_batch_and_sixteen_unit_caps"]=True
            # Deadline during retry backoff: genuine BUSY then injected clock reaches boundary.
            blocker.execute("BEGIN IMMEDIATE");clock=[STOP_SECONDS-.1]
            try:
                p=Policy(log,"retry_deadline_fixture",0,[B],clock=lambda:clock[0],pause=lambda _:clock.__setitem__(0,STOP_SECONDS))
                req(p.execute(B,32,48,lambda:write(32,48))=="STOP_DEADLINE","retry crossed deadline")
            finally:blocker.rollback()
            req(pos()==32 and c.logical_db_digest(db)==before,"retry deadline mutated DB")
            controls["retry_deadline_gate"]=True
            p=Policy(log,"resume_after_deadline",time.monotonic(),[B])
            for i in (32,48):req(p.execute(B,i,i+16,lambda i=i:write(i,i+16))=="COMMITTED","resume after stop")
            req(pos()==64,"final cursor")
            with dbapi.write_transaction(db):db.execute("UPDATE research_attempt SET lifecycle='FINISHED',ended_at=? WHERE attempt_id=?",(NOW,A))
            req(w.next_batch(db,batches)=="SOURCE-0001","real queue advanced")
            req(db.execute("SELECT count(*) FROM validation_result").fetchone()[0]==64 and db.execute("SELECT count(*) FROM task_checkpoint").fetchone()[0]==4,"final rows")
            m=resume.backup(db,root,out/"verified",identity,64,dict(policy_event_sha256=resume.sha(log)))
    req(subprocess.run(cmd,check=False).returncode==0,"lease not released")
    controls["lease_reacquired"]=True
    events=[json.loads(l) for l in log.read_text().splitlines()]
    actual=[v for v in events if "fixture" not in v["invocation"]]
    req(sum(v["status"]=="COMMITTED" for v in actual)==4 and sum(v["status"]=="FAIL_DETERMINISTIC" for v in actual)==1,"event counts")
    counts=Counter(v["status"] for v in events)
    result=dict(status="PASS_BOUNDED_P03_POLICY",gate="PARTIAL",batch=B,controls=controls,events=dict(counts),actual_events=dict(Counter(v["status"] for v in actual)),rows=64,checkpoint_count=4,db_sha256=m["db_sha256"],manifest_sha256=resume.sha(out/"verified/manifest.json"),logical_sha256=w.sha(w.enc(m["manifest"]["logical_db"])),event_sha256=resume.sha(log),evidence=len(m["manifest"]["evidence"]),verdicts=dict(Counter(v["status"] for v in want)),rights="UNKNOWN",limits="Linux cooperative local file lease and SQLite transaction contention; no distributed lease or production runner. Actual 35-minute elapsed duration not run; offset monotonic and exact synthetic boundary. Retry only SQLite BUSY, not all transient classes. Policy FAIL event is preflight attempt evidence, not a production validation_result.")
    (out/"verified/events.jsonl").write_bytes(log.read_bytes());(out/"verified/summary.json").write_bytes(w.enc(result));print("VAN001_P03_POLICY "+c.canonical(result),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("mode",choices=("run","lease"));a.add_argument("--out",type=Path);a.add_argument("--inputs",type=Path);a.add_argument("--root",type=Path);a.add_argument("--crash",action="store_true");v=a.parse_args()
    if v.mode=="lease":child(v.root,v.crash)
    else:run(v.out,v.inputs)
