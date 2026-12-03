"""Bounded common render evidence writer; archived synthetic inputs only, no rerender.
One strict validation result per checkpoint unit; bounded verdict retained separately.
"""
import argparse,copy,json,os,shutil,sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile
import van001_preflight as pre
import van001_render_domain as rd
from van001_archive_restore import pack,restore
from van001_retention_audit import audit
SID="p05-common-render-fixture";TASK="archived-render-writer";AID="attempt-1"
D=pre.D;C=pre.c;enc=pre.enc;sha=C.sha;req=pre.require;put=pre.put
CODE="p05-common-render-writer-v1"
IMAGE="sha256:09331cb77ffc7d180e418606ae0484556d05a16202cc20f55c66fc5ce6e37fe6"
LOCK="fe50c306359bb3d58a3d453b7572b0c774ce4c1b46e7d31656e96ef279b07592"
SETS={
 "opaque":dict(review="PREFLIGHT_P05_OPAQUE_BRIDGE_DIRECT_REVIEW.json",artifact=15454967861,input_artifact=15453533019,summary="b2544865cb47f587d8a4d8dfc2e4c9c502bded7e6324a4ddca899ff1eca03619",manifest="e7267559e05b55bef2be125a30d648c1c51821f653540fca10da2c9ef1fe0054",records="51c3a850702c5dacbbd4476a398167104fe75809d1d8b181a997d67a5ad9c321",negative="variant_0_negative",normal_for_negative="variant_0"),
 "cutout":dict(review="PREFLIGHT_P05_CUTOUT_FRAME_DIRECT_REVIEW.json",artifact=15457895428,input_artifact=15457895428,summary="a5c4572b77d513a6b19c2c9ec9bdd9b9b78e7e3080ce5145431417225d9346db",manifest="839fd6eb73b8b062a49c8cc3a35ae78e6ee90c83bd387a3e5c5e11f7c87e64c2",records="dc50dabd17f707f0063268b0a52ef87992a74961372e5432fb2ef93b3702241d",negative="animation_wrong_frame",normal_for_negative="animation_first")}
def read_json(path,pin):
    raw=path.read_bytes();req(sha(raw)==pin,"archived input hash "+str(path));return json.loads(raw)
def load(incoming):
    rows=[];pngs={};provenance={}
    for kind,s in SETS.items():
        folder=incoming/kind;inp=incoming/"input" if kind=="opaque" else folder
        summary=read_json(folder/"summary.json",s["summary"]);manifest=read_json(folder/"frames/render.json",s["manifest"]);records=read_json(inp/"input_records.json",s["records"])
        review_path=D/s["review"];review=json.loads(review_path.read_bytes())
        req(review["summary_sha256"]==s["summary"] and review["render_manifest_sha256"]==s["manifest"] and review["input_records_sha256"]==s["records"],"review provenance")
        req(manifest["input_sha256"]==s["records"] and manifest["minecraft_renders"]==0 and manifest["raw_png_rewritten"] is False and not any(manifest["stamp_flags"].values()),"render manifest")
        direct={v["name"]:v for v in review["direct_audit"]["cases"]}
        req(set(summary["cases"])==set(manifest["frames"])==set(direct),"case set")
        provenance[kind]=dict(artifact=s["artifact"],input_artifact=s["input_artifact"],summary_sha256=s["summary"],manifest_sha256=s["manifest"],records_sha256=s["records"],review_sha256=sha(review_path.read_bytes()))
        for name in sorted(direct):
            check=summary["cases"][name];witness=direct[name];frame=manifest["frames"][name];negative=name==s["negative"]
            source=records[s["normal_for_negative"] if negative else name]
            actual=records.get(name,source)
            req(check["negative"]==negative and frame["case_id"]==source["case_id"]==actual["case_id"],"case identity")
            req(source["status"]=="READY_BOUNDED_INPUT_ONLY" and not source["render_executed"] and not source["runtime_selection"],"input status")
            req(frame["faces"]==len(actual["faces"]) and frame["loops"]==4*len(actual["faces"]) and frame["materials"]==len(actual["materials"]),"geometry binding")
            for key in ("png_sha256","actual_rgba_sha256","expected_rgba_sha256","rgba_mismatch","interior_mismatch","interior"):
                req(check[key]==witness[key],"direct audit disagreement "+name+" "+key)
            raw=(folder/"frames"/(name+".png")).read_bytes();metrics=rd.validate_png(raw,frame)
            req(sha(raw)==check["png_sha256"] and metrics["rgba_sha256"]==check["actual_rgba_sha256"],"PNG binding")
            req(check["pixels"]==65536==check["interior"]+check["geometry_boundary"]+check["texel_boundary"],"pixel partition")
            req(0<=check["interior_mismatch"]<=check["rgba_mismatch"]<=65536,"error count")
            if negative:
                req(check["interior_mismatch"]>0 and witness["boundary_status"]=="NEGATIVE_DETECTED","negative not detected");status="FAIL";bounded="NEGATIVE_DETECTED"
            else:
                req(check["interior_mismatch"]==0 and witness["boundary_status"]=="PASS_BOUNDED","bounded result")
                status="PASS" if check["rgba_mismatch"]==0 else "HOLD";bounded="PASS_BOUNDED"
                req(check["strict_status"]==status==witness["strict_status"],"strict result")
            cid=sha(enc([kind,name,source["case_id"]]))
            item=dict(case_id=cid,source_case_id=source["case_id"],name=name,dataset=kind,kind="ASSEMBLY" if name.startswith(("variant","multipart")) else "MODEL",generation="GENERATED",status=status,bounded=bounded,negative=negative,input=source,actual_input=actual,render=frame,metrics=metrics,checks=check,provenance=provenance[kind],negative_change=("SWAPPED_MATERIALS" if kind=="opaque" else "WRONG_FRAME_INDEX") if negative else None)
            rows.append(item);pngs[cid]=raw
        if kind=="cutout":
            req(summary["hold_controls"]=={"partial":"PARTIAL_ALPHA_SORTING_UNSUPPORTED","empty":"ALL_TRANSPARENT_UNSUPPORTED","interp":"INTERPOLATION_UNSUPPORTED","bad":"ANIMATION_SCHEDULE","meta":"METADATA_UNSUPPORTED"},"hold set")
            for name,reason in sorted(summary["hold_controls"].items()):
                rows.append(dict(case_id=sha(enc([kind,"hold_control",name,reason])),source_case_id=None,name=name,dataset=kind,kind="OTHER",generation="NOT_GENERATED",status="HOLD",bounded="HOLD",negative=False,hold_control=True,reason=reason,provenance=provenance[kind]))
    # Order: 7 opaque + 5 cutout generated + 5 explicit HOLD controls.
    req(len(rows)==17 and len({v["case_id"] for v in rows})==17 and len(pngs)==12,"denominator")
    req(Counter(v["status"] for v in rows)=={"PASS":4,"HOLD":11,"FAIL":2},"status denominator")
    paths=[pre.SCOPE,pre.PLAN,pre.DBD/"schema_proposal.sql",pre.DBD/"design_contract.py",Path(__file__),Path(__file__).with_name("van001_render_domain.py"),Path(__file__).with_name("van001_archive_restore.py"),Path(__file__).with_name("van001_preflight.py"),Path("src/mcfr/research_db.py")]
    req(C.git_blob(pre.SCOPE.read_bytes())=="f062658c88c404393befbe3cb7a796f6fb94a0f0" and C.git_blob(pre.PLAN.read_bytes())=="0a6fa978c55678680e84cceeb7fc70ba18a84521","scope/plan pin")
    identity=dict(head=os.environ["P05_HEAD"],code={str(v.resolve().relative_to(Path.cwd())):sha(v.read_bytes()) for v in paths},provenance=provenance,case_hashes=[sha(enc(v)) for v in rows],image=IMAGE,runtime_lock=LOCK,synthetic_only=True)
    return rows,pngs,identity
def setup(root,rows,identity):
    root.mkdir();pre.old.initialize(root/"fixture.sqlite")
    with closing(pre.old.open_db(root/"fixture.sqlite","rw")) as db:
        C.apply_proposal(db,(pre.DBD/"schema_proposal.sql").read_text())
        with pre.old.write_transaction(db):
            raw=enc(identity);ih=sha(raw);pid=pre.evidence(db,root,raw,"identity")
            pre.old.register_release(db,dict(release_key=SID,profile="vanilla",target_id="synthetic",version="0",minecraft_version="1.21.11",loader="vanilla",pin_algorithm="SHA256",pin_digest=ih,source=CODE),[])
            pre.old.create_run(db,"p05-common-writer",SID,"NEW",None)
            put(db,"research_scope",scope_id=SID,run_id="p05-common-writer",revision=1,manifest_evidence_id=pid,plan_evidence_id=pid,manifest_sha256=ih,plan_sha256=ih,lifecycle="DRAFT")
            put(db,"research_task",scope_id=SID,task_id=TASK,task_kind=CODE,ordinal=0,input_sha256=ih,tool_version=CODE,config_json=raw.decode())
            for i,row in enumerate(rows):
                cid=row["case_id"];u=f"u{i:03}"
                put(db,"scope_unit",scope_id=SID,unit_id=u,unit_kind="SYNTHETIC",unit_key=cid,required=1,definition_json=C.canonical(dict(case_id=cid,record_sha256=sha(enc(row)),dataset=row["dataset"],name=row["name"])))
                put(db,"render_case",scope_id=SID,case_id=cid,unit_id=u,analysis_task_id=TASK,planned_object_kind=row["kind"],planned_object_key=cid,camera_json=C.canonical(row.get("input",{}).get("camera",{})),settings_json=C.canonical(dict(synthetic=True,source_case_id=row["source_case_id"],negative=row["negative"],hold_control=row.get("hold_control",False),image=IMAGE)),width=256,height=256)
                put(db,"validation_requirement",scope_id=SID,requirement_id=f"q{i:03}",unit_id=u,task_id=TASK,check_kind="STRICT_RGBA_OR_UNSUPPORTED_DISPOSITION",mandatory=1,expected_json=C.canonical({"rgba_mismatch":0} if row["generation"]=="GENERATED" else {"status":"HOLD","reason":row["reason"]}),reference_evidence_id=pid)
            body=enc({"scope_fingerprint":C.scope_fingerprint(db,SID)});mid=pre.evidence(db,root,body,"manifest")
            db.execute("UPDATE research_scope SET manifest_evidence_id=?,manifest_sha256=?,lifecycle='LOCKED',locked_at=?,approved_by=? WHERE scope_id=?",(mid,sha(body),pre.NOW,CODE,SID))
            put(db,"research_attempt",scope_id=SID,task_id=TASK,attempt_id=AID,attempt_no=1,input_sha256=ih,lifecycle="RUNNING",started_at=pre.NOW,environment_json=C.canonical(dict(identity_sha256=ih,image=IMAGE,lock=LOCK)))
def inspect(db,root,rows,identity):
    a=C.one(db,"SELECT input_sha256,environment_json FROM research_attempt WHERE scope_id=? AND attempt_id=?",(SID,AID))
    req(a["input_sha256"]==sha(enc(identity))==json.loads(a["environment_json"])["identity_sha256"],"restored identity")
    pos=C.validate_checkpoint(db,SID,AID,pre.reader(root))
    got=C.rows(db,"SELECT c.unit_id,c.case_id,o.output_id,o.generation_status,o.png_evidence_id,o.log_evidence_id,o.snapshot_id,o.object_id,v.status,v.actual_json,v.evidence_id FROM render_case c JOIN render_output o USING(scope_id,case_id) JOIN validation_result v ON v.scope_id=o.scope_id AND v.render_output_id=o.output_id ORDER BY c.unit_id")
    req(len(got)==pos<=len(rows),"cursor/result count")
    for i,g in enumerate(got):
        row=rows[i];req(g["unit_id"]==f"u{i:03}" and g["case_id"]==row["case_id"] and g["generation_status"]==row["generation"] and g["status"]==row["status"],"stored identity/status")
        req(json.loads(g["actual_json"])==row and g["evidence_id"]==g["log_evidence_id"],"stored result")
        C.require_evidence(db,g["evidence_id"],pre.reader(root));e=C.one(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(g["evidence_id"],));req(pre.reader(root)(e)==enc(row),"result evidence")
        if row["generation"]=="GENERATED":
            C.require_evidence(db,g["png_evidence_id"],pre.reader(root));e=C.one(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(g["png_evidence_id"],))
            req(e["rights_state"]=="UNKNOWN" and rd.validate_png(pre.reader(root)(e),row["render"])==row["metrics"],"PNG linkage")
            req(db.execute("SELECT count(*) FROM object_evidence WHERE snapshot_id=? AND object_id=?",(g["snapshot_id"],g["object_id"])).fetchone()[0]==2,"object evidence count")
        else:req(g["png_evidence_id"] is None and g["snapshot_id"] is None,"fabricated HOLD PNG")
    return got
def write(root,i,row,raw,rows,identity,*,inject=False):
    with closing(pre.old.open_db(root/"fixture.sqlite","rw")) as db:
        pos=len(inspect(db,root,rows,identity))
        req(0<=i<len(rows) and row==rows[i],"record conflict")
        if row["generation"]=="GENERATED":req(rd.validate_png(raw,row["render"])==row["metrics"],"payload conflict")
        else:req(raw is None,"HOLD payload")
        if i<pos:return False
        req(i==pos,"noncontiguous resume")
        before=set((root/"evidence").iterdir())
        try:
            with pre.old.write_transaction(db):
                eid=pre.evidence(db,root,enc(row),"render-review")
                pngid=snap=oid=None
                if raw is not None:
                    pngid=rd.png_evidence(db,root,raw);snap=f"snapshot-{i:03}";oid=row["case_id"]
                    ih=sha(enc(identity))
                    put(db,"analysis_snapshot",snapshot_id=snap,scope_id=SID,attempt_id=AID,input_sha256=ih,analyzer_version=CODE,config_sha256=ih)
                    put(db,"research_object",snapshot_id=snap,object_id=oid,object_kind=row["kind"],object_key=oid)
                    for ev,klass,detail in ((eid,"CALCULATED",{"record_sha256":sha(enc(row))}),(pngid,"OBSERVED",row["metrics"])):
                        put(db,"object_evidence",snapshot_id=snap,object_id=oid,evidence_id=ev,evidence_class=klass,locator_detail=C.canonical(detail))
                put(db,"render_output",scope_id=SID,output_id=f"o{i:03}",case_id=row["case_id"],attempt_id=AID,snapshot_id=snap,object_id=oid,generation_status=row["generation"],png_evidence_id=pngid,log_evidence_id=eid,environment_json=C.canonical({"image":IMAGE,"source":row["provenance"],"new_render":False}),reason="ARCHIVED_SYNTHETIC_ONLY")
                put(db,"validation_result",scope_id=SID,result_id=f"r{i:03}",requirement_id=f"q{i:03}",attempt_id=AID,render_output_id=f"o{i:03}",status=row["status"],actual_json=C.canonical(row),evidence_id=eid,independent_reference=int(raw is not None),reason=row["bounded"])
                if inject:raise ValueError("injected rollback before checkpoint")
                C.append_checkpoint(db,SID,AID,i+1,eid,pre.reader(root),committed_at=pre.NOW)
        except Exception:
            # isolate only files created by the failed transaction, never remove prior evidence
            quarantine=root/"quarantine";quarantine.mkdir(exist_ok=True)
            for path in set((root/"evidence").iterdir())-before:shutil.move(str(path),quarantine/path.name)
            raise
        return True
def snapshot(root,dest,rows,identity):
    dest.mkdir()
    with closing(pre.old.open_db(root/"fixture.sqlite","ro")) as db:
        pos=len(inspect(db,root,rows,identity));manifest=C.backup_manifest(db,pre.reader(root))
        with closing(sqlite3.connect(dest/"fixture.sqlite")) as target:db.backup(target)
    for e in manifest["evidence"]:
        path=dest/e["locator"];path.parent.mkdir(exist_ok=True);shutil.copyfile(root/e["locator"],path)
    (dest/"manifest.json").write_bytes(enc(dict(cursor=pos,manifest=manifest,db_sha256=pre.digest(dest/"fixture.sqlite"))))
def main(mode,incoming,out,lock,transfer,expected,producer_sha):
    import probe
    raw=lock.read_bytes();req(sha(raw)==LOCK,"runtime lock")
    probe.observe(json.loads(raw),IMAGE)
    rows,pngs,identity=load(incoming);root=out/"store"
    job={k:os.environ[k] for k in ("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","P05_HEAD")}
    def save(i,**kw):return write(root,i,rows[i],pngs.get(rows[i]["case_id"]),rows,identity,**kw)
    def state():
        with closing(pre.old.open_db(root/"fixture.sqlite","ro")) as db:return C.logical_db_digest(db),len(inspect(db,root,rows,identity))
    if mode=="produce":
        setup(root,rows,identity)
        for i in range(8):req(save(i),"producer write")
        snapshot(root,out/"snapshot",rows,identity);digest=pack(out/"snapshot",out/"checkpoint.zip")
        result=dict(status="PASS_BOUNDED_PRODUCER",job=job,cursor=8,identity_sha256=sha(enc(identity)),archive_sha256=digest,new_renders=0)
        (out/"producer.json").write_bytes(enc(result))
    else:
        prior=read_json(transfer/"producer.json",producer_sha);req(prior["archive_sha256"]==expected and prior["identity_sha256"]==sha(enc(identity)),"producer identity")
        req(prior["job"]["GITHUB_JOB"]!=job["GITHUB_JOB"] and all(prior["job"][k]==job[k] for k in ("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","P05_HEAD")),"independent jobs")
        restored=restore(transfer/"checkpoint.zip",expected,root);req(restored["cursor"]==8,"restore cursor")
        before=state();req(before[1]==8,"initial count")
        req(not any(save(i) for i in range(8)) and state()==before,"replay changed data")
        controls=[]
        def reject(name,fn,reason):
            try:fn()
            except ValueError as e:req(reason in str(e),"unexpected rejection "+str(e));controls.append(name)
            else:raise ValueError("accepted "+name)
            req(state()==before,"failed write changed DB")
        reject("gap",lambda:save(9),"noncontiguous resume")
        changed=copy.deepcopy(rows[0]);changed["status"]="PASS" if changed["status"]!="PASS" else "HOLD"
        reject("changed_verdict",lambda:write(root,0,changed,pngs[rows[0]["case_id"]],rows,identity),"record conflict")
        reject("changed_png",lambda:write(root,0,rows[0],pngs[rows[0]["case_id"]]+b"x",rows,identity),"render PNG digest")
        reject("changed_identity",lambda:write(root,8,rows[8],pngs.get(rows[8]["case_id"]),rows,{**identity,"head":"changed"}),"restored identity")
        reject("rollback",lambda:save(8,inject=True),"injected rollback")
        req(any((root/"quarantine").iterdir()),"missing quarantine")
        for i in range(8,17):req(save(i),"resume write")
        final=state();req(final[1]==17 and not any(save(i) for i in range(17)) and state()==final,"final replay")
        snapshot(root,out/"snapshot",rows,identity);pin=pack(out/"snapshot",out/"final.zip");verified=audit(out/"final.zip",pin)
        req(verified["cursor"]==17 and verified["verdicts"]=={"PASS":4,"HOLD":11,"FAIL":2} and verified["retention"]["status"]=="HOLD","final archive")
        result=dict(status="PASS_BOUNDED_COMMON_WRITER",job=job,identity_sha256=sha(enc(identity)),restored=restored,final=verified,controls=controls,replay_writes=0,generation=dict(Counter(v["generation"] for v in rows)),bounded_normal_pass=10,strict_normal_pass=4,strict_normal_hold=6,negative_fail=2,unsupported_hold=5,new_renders=0,production_approved=False)
        (out/"summary.json").write_bytes(enc(result))
    print("VAN001_P05_COMMON_WRITER "+enc(result).decode(),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("mode",choices=("produce","consume"))
    for name in ("incoming","out","lock","transfer"):a.add_argument("--"+name,type=Path,required=name!="transfer")
    a.add_argument("--expected");a.add_argument("--producer-sha");q=a.parse_args();main(q.mode,q.incoming,q.out,q.lock,q.transfer,q.expected,q.producer_sha)
