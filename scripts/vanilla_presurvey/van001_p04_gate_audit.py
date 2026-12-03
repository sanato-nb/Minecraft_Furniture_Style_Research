"""Frozen P04 evidence recheck, not a production oracle."""
import hashlib,json,re
from pathlib import Path
D=Path("project/research_scope/vanilla/VAN001")
def require(ok,msg):
    if not ok:raise ValueError(msg)
def gitblob(p):
    raw=p.read_bytes()
    return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return json.loads(p.read_bytes())
def gate(checks):
    if "FAIL" in checks:return "FAIL"
    return "PASS" if checks and all(x=="PASS" for x in checks) else "PARTIAL"
def main():
    q=load(D/"PREFLIGHT_P04_FINAL_SUPPORT_REVIEW.json")
    require(len(q["pins"])==13,"evidence denominator")
    for name,h in q["pins"].items():require(gitblob(D/name)==h,"evidence pin "+name)
    require(len(q["codePins"])==10,"code denominator")
    for name,h in q["codePins"].items():require(sha(Path(name))==h,"tested code drift "+name)
    a=load(D/"PREFLIGHT_P04_A_EVIDENCE.json")["summary"]
    require(a["state"]["applications"]==19440 and a["state"]["options"]==7592 and len(a["state"]["transform_groups"])==29,"state")
    require(a["pixels"]["counts"]["files"]==1111 and a["pixels"]["counts"]["frames"]==1651,"png")
    require(load(D/"PREFLIGHT_P04_B1_EVIDENCE.json")["counts"]=={"face":96,"state":96,"uvlock":96},"helper")
    c=load(D/"PREFLIGHT_P04_C1_EVIDENCE.json")
    require(c["geometry"]["counts"]["faces"]==73610 and c["derived"]["actual_nonidentity_state_plus_element_plus_uvlock_faces"]==0,"geometry")
    v=load(D/"PREFLIGHT_P04_VERTEX_FLOAT_REVIEW.json")["official_vertex"]["summary"]
    require(v["counts"]["direction_match"]==73610 and v["counts"]["exact_coordinate_components"]==883320 and v["counts"]["null"]==160,"float")
    g=load(D/"PREFLIGHT_P04_FLOAT_DIAGNOSTIC_REVIEW.json")["proofs"][0]["summary"]
    require(g["float_diagnostic"]["counts"]["candidate_equal"]==4814848 and g["exact_channel_audit"]["HOLD"]==3279 and g["exact_uv_sample_audit"]["HOLD"]==639,"shader")
    w=load(D/"PREFLIGHT_P04_REAL_WRITER_REVIEW.json")
    require(w["consumer"]["rows"]==5524 and w["consumer"]["verdict_counts"]=={"PASS":84,"HOLD":5440} and w["consumer"]["rights"]=="UNKNOWN","writer")
    require(q["live_writer_log"]["logical_db_sha256"]==w["consumer"]["logical_db_sha256"],"live digest")
    require(len(q["runs"])==20 and all(x["conclusion"]=="success" for x in q["runs"]),"regression records")
    require(len(q["writer_jobs"])==6 and all(x["conclusion"]=="success" for x in q["writer_jobs"]),"writer jobs")
    plan=load(D/"EXECUTION_PLAN_V1.json")
    require(plan["batches"]["job_budget"]["checkpoint_every_unit_or_at_most_16"]=="atomic committed sub-batch; resume same fixed batch with next ordinal; no new denominator","checkpoint")
    batch=int(re.search(r"^BATCH=(\d+)$",Path("scripts/vanilla_presurvey/van001_p04_writer.py").read_text(),re.M).group(1))
    require(batch==256 and batch>16,"writer mismatch changed; re-review")
    require(len(q["registry"])==10 and {x["id"] for x in q["blockers"]}=={"P04-B01","P04-B02","P02-B01","P03-B01","P05-B01","P06-B01"},"coverage")
    require(all(x["status"]=="OPEN" for x in q["blockers"]),"unreviewed closure")
    for args,expected in [(["PASS"],"PASS"),(["PASS","HOLD"],"PARTIAL"),(["PASS","FAIL"],"FAIL"),([],"PARTIAL")]:require(gate(args)==expected,"gate fixture")
    require(gate(["PASS","PARTIAL"])==q["gates"]["P04"]=="PARTIAL" and q["research_11B"]=="BLOCKED","premature approval")
    print("VAN001_P04_FINAL_GATE "+json.dumps(dict(status="PARTIAL",evidence_pins=13,code_pins=10,registry=10,open_blockers=6,p04_blockers=2,checkpoint_observed=batch,checkpoint_limit=16,regression_records=20,writer_jobs=6,fixtures=4,research_11B="BLOCKED"),sort_keys=True),flush=True)
if __name__=="__main__":main()
