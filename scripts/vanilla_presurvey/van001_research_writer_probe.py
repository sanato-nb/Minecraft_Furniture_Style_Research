"""A two-position isolated DBD001 probe using a previously audited synthetic PNG."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
import sqlite3
from pathlib import Path
from zipfile import ZipFile

import van001_preflight as pre
import van001_render_domain as rd
from van001_archive_restore import pack,restore
from van001_render_input_bridge import digest
from van001_research_render_writer import write
from van001_render_readiness_evidence import independent_plane, read_attestation, source_fixture

SID,TASK,AID="synthetic-normalized","RENDER-0001","isolated"
ZIP="535a2b80021a2b1f31dd0bcf3be0d37400b6c6644c604e0f7a962d26c6fef984"
C=pre.c
put=pre.put


def prepare(root,archived,observed=None):
    assert sha256(archived.read_bytes()).hexdigest()==ZIP
    with ZipFile(archived) as z:
        assert z.testzip() is None
        record=json.loads(z.read("input_records.json"))["cutout_ne"]
        manifest_raw=z.read("frames/render.json")
        manifest=json.loads(manifest_raw)
        frame=manifest["frames"]["cutout_ne"]
        texture=z.read("textures/assets/fixture/textures/block/cutout.png")
        oracle=json.loads(z.read("summary.json"))["cases"]["cutout_ne"]
        raw=z.read("frames/cutout_ne.png")
    path=record["objects"][0]["path"]
    tex=next(iter(record["materials"]))
    slots=[dict(group="MODEL",path=path,key="canonical",view=view) for view in ("ISO_NE","ISO_SW")]
    for slot in slots:
        slot["case_id"]=digest([slot[k] for k in ("group","path","key","view")])
    assert record["case_id"]==slots[0]["case_id"] and oracle["strict_status"]=="PASS"
    model_raw,texture_raw=source_fixture(record,texture)
    expected=independent_plane(model_raw,texture_raw)
    if expected!=oracle["expected_rgba_sha256"]:
        raise ValueError("source-first oracle changed")
    validated=rd.validate_png(raw,frame)
    if expected!=validated["rgba_sha256"]:
        raise ValueError("source-first PNG mismatch")
    environment=dict(archived_render=dict(run=46586420007,job=142433318343,run_attempt=1,
        artifact=15457895428,archive_sha256=ZIP,manifest_sha256=sha256(manifest_raw).hexdigest(),
        blender=manifest["blender"],engine=manifest["engine"],threads=manifest["threads"],
        samples=manifest["samples"],device=manifest["device"]),
        replay_environment=observed)
    if observed is not None:
        for n,key in (("SCOPE_LOCK_V1.json","scope"),("EXECUTION_PLAN_V1.json","plan")):
            if observed["pins"][key]!=sha256((pre.D/n).read_bytes()).hexdigest():
                raise ValueError("scope or plan attestation mismatch")
        for name in ("van001_research_render_writer.py","van001_research_writer_probe.py",
                     "van001_render_readiness_evidence.py"):
            if observed["code"][name]!=sha256(Path(__file__).with_name(name).read_bytes()).hexdigest():
                raise ValueError("writer code attestation mismatch")
    root.mkdir()
    pre.old.initialize(root/"fixture.sqlite")
    identity={k:digest(value) for k,value in {
        "input_sha256":record["pins"],"settings_sha256":dict(camera=record["camera"],materials=record["materials"],
            render_settings={k:manifest[k] for k in ("engine","threads","samples","stamp_flags")}),
        "code_sha256":Path(__file__).with_name("van001_research_render_writer.py").read_text(),
        "environment_sha256":environment}.items()}
    witness=dict(identity=identity,case_id=record["case_id"],input_sha256=digest(record),
        png_sha256=oracle["png_sha256"],actual_rgba_sha256=oracle["actual_rgba_sha256"],
        expected_rgba_sha256=expected,mismatches=0,interior_mismatches=0,
        source_sha256={p:v["sha256"] for p,v in record["pins"].items()})
    with closing(pre.old.open_db(root/"fixture.sqlite","rw")) as db:
        C.apply_proposal(db,(pre.DBD/"schema_proposal.sql").read_text())
        with pre.old.write_transaction(db):
            assets=[dict(source_path=p,kind="model" if p==path else "texture",resource_id=p,
                         hash_algorithm="SHA256",digest=v["sha256"],byte_count=v["bytes"]) for p,v in record["pins"].items()]
            assert {a["source_path"] for a in assets}=={path,tex}
            pre.old.register_release(db,dict(release_key=SID,profile="vanilla",target_id="synthetic",
                version="0",minecraft_version="1.21.11",loader="vanilla",pin_algorithm="SHA256",
                pin_digest=digest(identity),source="archive-probe"),assets)
            pre.old.create_run(db,"synthetic-render-probe",SID,"NEW",None)
            wid=pre.evidence(db,root,pre.enc(witness),"independent-oracle")
            items=[
                dict(slot=slots[0],prepared=record,frame=frame,oracle_evidence=wid,snapshots={path:"analyzed",tex:"analyzed"}),
                dict(slot=slots[1],prepared=dict(case_id=slots[1]["case_id"],status="HOLD",reason="NO_LOCKED_ORACLE")),
            ]
            for i,row in enumerate(items):
                row["unit_id"]=row["requirement_id"]=f"{TASK}:{i:04d}"
            env_id=pre.evidence(db,root,pre.enc(environment),"observed-environment")
            plan=dict(synthetic_only=True,identity=identity,environment_evidence_id=env_id,rows=items)
            ih=digest(plan)
            pid=pre.evidence(db,root,pre.enc(plan),"plan")
            put(db,"research_scope",scope_id=SID,run_id="synthetic-render-probe",revision=1,manifest_evidence_id=pid,
                plan_evidence_id=pid,manifest_sha256=ih,plan_sha256=ih,lifecycle="DRAFT")
            put(db,"research_task",scope_id=SID,task_id=TASK,task_kind="RENDER",ordinal=0,input_sha256=ih,
                tool_version="integration",config_json=pre.enc(identity).decode())
            for i,row in enumerate(items):
                uid=row["unit_id"]
                slot=row["slot"]
                put(db,"scope_unit",scope_id=SID,unit_id=uid,unit_kind="RENDER",unit_key=slot["case_id"],
                    required=1,definition_json=C.canonical(slot))
                unit=dict(key=slot["case_id"],source_path=path,unit_id=uid,batch=TASK)
                put(db,"render_case",**rd.case_row(SID,unit,slot,json.loads(pre.PLAN.read_bytes())))
                put(db,"validation_requirement",scope_id=SID,requirement_id=uid,unit_id=uid,task_id=TASK,
                    check_kind="RGBA",mandatory=1,expected_json='{"mismatches":0}',reference_evidence_id=wid if i==0 else pid)
            body=pre.enc({"scope_fingerprint":C.scope_fingerprint(db,SID)})
            mid=pre.evidence(db,root,body,"scope")
            db.execute("UPDATE research_scope SET manifest_evidence_id=?,manifest_sha256=?,lifecycle='LOCKED',"
                       "locked_at=?,approved_by=? WHERE scope_id=?",(mid,C.sha(body),pre.NOW,"probe",SID))
            put(db,"research_attempt",scope_id=SID,task_id=TASK,attempt_id=AID,attempt_no=1,input_sha256=ih,
                lifecycle="RUNNING",environment_json=C.canonical(identity),started_at=pre.NOW)
            snap="analyzed"
            put(db,"analysis_snapshot",snapshot_id=snap,scope_id=SID,attempt_id=AID,input_sha256=ih,
                analyzer_version="synthetic-probe",config_sha256=identity["settings_sha256"])
            for oid,kind,p,ptr in [
                ("model","MODEL",path,""),("element","ELEMENT",path,"/elements/0"),
                ("face","FACE",path,"/elements/0/faces/up"),("texture","TEXTURE",tex,""),
                ("frame","FRAME",tex,"/pixel-frame/0"),
            ]:
                put(db,"research_object",snapshot_id=snap,object_id=oid,object_kind=kind,object_key=p+"#"+ptr,
                    asset_release=SID,asset_path=p,json_pointer=ptr)
            put(db,"model_definition",snapshot_id=snap,object_id="model",model_format="JAVA_BLOCK_JSON",
                elements_declared=1,declared_element_count=1,raw_properties_json="{}",resolution="RESOLVED",provider_id="model")
            put(db,"model_element",snapshot_id=snap,object_id="element",model_id="model",ordinal=0,
                from_x=2,from_y=12,from_z=2,to_x=14,to_y=12,to_z=14,raw_properties_json="{}",coordinate_system="MC")
            put(db,"model_face",snapshot_id=snap,object_id="face",element_id="element",direction="up",texture_raw="#front",
                raw_properties_json="{}")
            mat=record["materials"][tex]
            put(db,"texture_definition",snapshot_id=snap,object_id="texture",width=8,height=8,color_mode="RGBA")
            put(db,"texture_frame",snapshot_id=snap,object_id="frame",texture_id="texture",frame_ordinal=0,
                x=0,y=0,width=8,height=8,rgba_sha256=mat["rgba_sha256"])
    return plan,raw


def produce(out,archive,observed=None):
    root=out/"source"
    plan,raw=prepare(root,archive,observed)
    with closing(pre.old.open_db(root/"fixture.sqlite","rw")) as db:
        assert write(db,root,SID,AID,plan,0,raw)
        initial=C.logical_db_digest(db)
        snap=out/"snapshot"
        snap.mkdir()
        with closing(sqlite3.connect(snap/"fixture.sqlite")) as target:
            db.backup(target)
        manifest=C.backup_manifest(db,pre.reader(root))
        for e in manifest["evidence"]:
            dest=snap/e["locator"]
            dest.parent.mkdir(exist_ok=True)
            dest.write_bytes(pre.reader(root)(e))
        (snap/"manifest.json").write_bytes(pre.enc(dict(cursor=1,manifest=manifest,db_sha256=pre.digest(snap/"fixture.sqlite"))))
    packed=out/"checkpoint.zip"
    pin=pack(snap,packed)
    (out/"producer.json").write_bytes(pre.enc(dict(plan=digest(plan),archive=pin,logical=digest(initial))))
    return pin


def consume(out,archive,transfer,pin,observed=None):
    plan,raw=prepare(out/"expected",archive,observed)
    previous=json.loads((transfer/"producer.json").read_bytes())
    assert previous["archive"]==pin and previous["plan"]==digest(plan)
    root=out/"restored"
    assert restore(transfer/"checkpoint.zip",pin,root)["cursor"]==1
    controls=[]
    with closing(pre.old.open_db(root/"fixture.sqlite","rw")) as db:
        initial=C.logical_db_digest(db)
        assert digest(initial)==previous["logical"]
        assert not write(db,root,SID,AID,plan,0,raw)
        def tampered_environment_file():
            ev=C.one(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(plan["environment_evidence_id"],))
            path=root/ev["locator"]
            original=path.read_bytes()
            try:
                path.write_bytes(original+b" ")
                write(db,root,SID,AID,plan,0,raw)
            finally:
                path.write_bytes(original)
        for name,fn in (
            ("changed_bytes",lambda:write(db,root,SID,AID,plan,0,raw+b"x")),
            ("missing_png",lambda:write(db,root,SID,AID,plan,0,None)),
            ("changed_input",lambda:write(db,root,SID,AID,dict(plan,identity=dict(plan["identity"],input_sha256="0"*64)),0,raw)),
            ("changed_settings",lambda:write(db,root,SID,AID,dict(plan,identity=dict(plan["identity"],settings_sha256="0"*64)),0,raw)),
            ("changed_environment",lambda:write(db,root,SID,AID,dict(plan,identity=dict(plan["identity"],environment_sha256="0"*64)),0,raw)),
            ("tampered_environment_file",tampered_environment_file),
            ("rollback",lambda:write(db,root,SID,AID,plan,1,None,inject=True)),
        ):
            try:
                fn()
            except ValueError:
                controls.append(name)
            else:
                raise ValueError("negative accepted "+name)
            assert C.logical_db_digest(db)==initial
        assert write(db,root,SID,AID,plan,1,None) and not write(db,root,SID,AID,plan,1,None)
        assert db.execute("PRAGMA integrity_check").fetchone()[0]=="ok" and not db.execute("PRAGMA foreign_key_check").fetchall()
        pairs=[tuple(r) for r in db.execute("SELECT generation_status,status FROM render_output JOIN validation_result "
                                          "ON render_output_id=output_id ORDER BY generation_status")]
        assert pairs==[("GENERATED","PASS"),("NOT_GENERATED","HOLD")]
        targets=[r[0] for r in db.execute("SELECT object_id FROM object_evidence WHERE evidence_class='CALCULATED' ORDER BY object_id")]
        assert targets==["element","face","frame","model","texture"]
        result=dict(checkpoint_restored=1,checkpoint_resumed=C.validate_checkpoint(db,SID,AID,pre.reader(root)),
                    replay_writes=0,controls=controls,normalized_targets=targets,results=pairs,logical_hash_tables=len(initial["tables"]),
                    environment_evidence_bound=True,live_replay_environment=observed is not None,
                    source_first_rgba_pixels=65536,new_renders=0)
    (out/"summary.json").write_bytes(pre.enc(result)+b"\n")
    print(json.dumps(result,sort_keys=True))


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--archive",type=Path,required=True)
    p.add_argument("--mode",choices=("produce","consume","both"),default="both")
    p.add_argument("--transfer",type=Path)
    p.add_argument("--sha")
    p.add_argument("--attestation",type=Path)
    p.add_argument("--attestation-sha")
    a=p.parse_args()
    if bool(a.attestation)!=bool(a.attestation_sha):
        p.error("attestation and externally pinned SHA-256 must be supplied together")
    observed=read_attestation(a.attestation,a.attestation_sha) if a.attestation else None
    a.out.mkdir()
    if a.mode=="consume":
        consume(a.out,a.archive,a.transfer,a.sha,observed)
    else:
        pin=produce(a.out,a.archive,observed)
        if a.mode=="both":
            consume(a.out,a.archive,a.out,pin,observed)
        else:
            print(pin)
