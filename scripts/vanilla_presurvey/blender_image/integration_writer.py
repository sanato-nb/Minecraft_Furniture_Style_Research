"""Bounded synthetic adapter: actual P02 PNG functions + DBD001 checkpoint.
Not the original acacia-specific generator or full queue writer. No game assets.
"""
import argparse, hashlib, io, json, math, os, platform, subprocess, sys, time, shutil, sqlite3
from contextlib import closing
from pathlib import Path
from zipfile import ZipFile
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
sys.path.insert(0,"/probe")
import probe
import van001_preflight as pre
import van001_render_domain as rd
# Reuse the legacy probe's two pure DB helpers verbatim, without importing
# its unrelated NumPy-dependent CPU render comparison module.
SID, TASK, AID = "p05-probe", "synthetic-render", "attempt"

def links(db, root):
    records = pre.c.rows(db, """
        SELECT c.case_id, o.output_id, o.generation_status, v.result_id, v.status,
               v.actual_json, p.content_sha256 AS png_sha, p.locator AS png, e.locator AS review
        FROM render_case c JOIN render_output o USING(scope_id,case_id)
        JOIN validation_result v ON v.scope_id=o.scope_id AND v.render_output_id=o.output_id
        JOIN evidence_item p ON p.evidence_id=o.png_evidence_id
        JOIN evidence_item e ON e.evidence_id=v.evidence_id
        ORDER BY c.unit_id
    """)
    for row in records:
        raw = (root / row["png"]).read_bytes()
        pre.require(pre.c.sha(raw) == row["png_sha"], "PNG linkage checksum")
        pre.require(json.loads((root / row["review"]).read_bytes()) == json.loads(row["actual_json"]),
                    "Validation evidence linkage")
    pre.require(len(records) == pre.c.validate_checkpoint(db, SID, AID, pre.reader(root)), "Result/cursor mismatch")
    return records


def snapshot(root, transfer):
    transfer.mkdir()
    with closing(pre.old.open_db(root / "fixture.sqlite", "ro")) as db:
        count = len(links(db, root))
        with closing(sqlite3.connect(transfer / "fixture.sqlite")) as dest:
            db.backup(dest)
        manifest = pre.c.backup_manifest(db, pre.reader(root))
    for row in manifest["evidence"]:
        dest = transfer / row["locator"]
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(root / row["locator"], dest)
    (transfer / "manifest.json").write_bytes(pre.enc(dict(cursor=count, manifest=manifest,
                                                          db_sha256=pre.digest(transfer / "fixture.sqlite"))))



from van001_archive_restore import pack,restore

IMAGE="sha256:09331cb77ffc7d180e418606ae0484556d05a16202cc20f55c66fc5ce6e37fe6"
LOCK="fe50c306359bb3d58a3d453b7572b0c774ce4c1b46e7d31656e96ef279b07592"
VIEWS=(("ISO_NE",[1,1,-1]),("ISO_SW",[-1,1,1]))
S=256
CODE="p05-image-writer-synthetic-v1"
def req(v,m):pre.require(v,m)
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(v):return pre.enc(v)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def norm(a):return tuple(x/math.sqrt(dot(a,a)) for x in a)
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def reference(direction):
    # Independent axis-aligned slab intersection, analytic camera and UV.
    v=norm((direction[0],-direction[2],direction[1]));right=norm(cross((0,0,1),v));up=cross(v,right)
    scale=1.125*max(sum(map(abs,right)),sum(map(abs,up)));origin=tuple(a*4*scale for a in v)
    colors=[];labels=[]
    for y in range(S):
        for x in range(S):
            dx=(x+.5-S/2)*scale/S;dy=(S/2-y-.5)*scale/S
            q=tuple(a+b*dx+c*dy for a,b,c in zip(origin,right,up))
            ray=tuple(-a for a in v)
            intervals=[sorted(((-.5-a)/b,(.5-a)/b)) for a,b in zip(q,ray)]
            axis=max(range(3),key=lambda i:intervals[i][0]);t=intervals[axis][0]
            if t<0 or t>min(z[1] for z in intervals):
                labels.append((-1,0,0));colors.append((0,0,0,0));continue
            X,Y,Z=(a+b*t+.5 for a,b in zip(q,ray));side=2*axis+int(ray[axis]<0)
            U=(1-Y,Y,X,1-X,X,X)[side];V=(Z,Z,Z,Z,1-Y,Y)[side]
            ix=max(0,min(7,math.floor(U*8)));iy=max(0,min(7,math.floor((1-V)*8)))
            labels.append((side,ix,iy));colors.append((19+ix*29,17+iy*31,23+((ix*3+iy*5)%8)*27,255))
    boundary=set()
    for y in range(S):
        for x in range(S):
            i=y*S+x
            for j in ([i+1] if x+1<S else [])+([i+S] if y+1<S else []):
                if labels[i]!=labels[j]:boundary.update((i,j))
    return scale,origin,right,up,v,colors,boundary

def audit_frames(out,lock_raw):
    manifest=json.loads((out/"render.json").read_bytes())
    req((manifest["blender"],manifest["engine"],manifest["threads"],manifest["samples"],manifest["synthetic_renders"],manifest["minecraft_renders"])==("4.0.2","BLENDER_EEVEE",2,1,2,0),"render environment")
    req(not any(manifest["stamp_flags"].values()) and manifest["raw_png_rewritten"] is False,"stamp")
    req(manifest["device"]["device_type_get"]=="SOFTWARE" and "llvmpipe" in manifest["device"]["renderer_get"],"device")
    with Image.open(out/"texture.png") as im:
        req(im.size==(8,8) and im.mode=="RGBA" and list(im.getdata())==[(19+x*29,17+y*31,23+((x*3+y*5)%8)*27,255) for y in range(8) for x in range(8)],"procedural texture")
    req(sha((out/"texture.png").read_bytes())==manifest["texture_sha256"],"texture hash")
    req(len(manifest["rows"])==2,"view count")
    data={}
    for i,(view,direction) in enumerate(VIEWS):
        rec=manifest["rows"][i];req(rec["view"]==view and rec["direction_mc"]==direction and rec["resolution"]==[S,S],"camera view")
        scale,origin,right,up,v,expected,boundary=reference(direction)
        req(abs(rec["scale"]-scale)<1e-6 and abs(rec["distance"]-4*scale)<1e-5 and abs(rec["near"]-.01)<1e-6 and abs(rec["far"]-(16*scale+1))<1e-5,"camera extent")
        matrix=rec["camera_world"]
        for col,want in enumerate((right,up,v,origin)):
            req(max(abs(matrix[j][col]-want[j]) for j in range(3))<2e-6,"camera matrix")
        raw=(out/(view+".png")).read_bytes()
        metrics=rd.validate_png(raw,rec)
        with Image.open(io.BytesIO(raw)) as im:actual=list(im.getdata())
        bad=[n for n,(a,b) in enumerate(zip(actual,expected)) if a!=b]
        inner=[n for n in bad if n not in boundary]
        silhouette=[n for n,(a,b) in enumerate(zip(actual,expected)) if a[3]!=b[3]]
        req(not inner,"nonboundary mismatch "+view+" "+str(inner[:10]))
        checks=dict(pixels=S*S,boundary_pixels=len(boundary),interior_pixels=S*S-len(boundary),rgba_mismatch=len(bad),interior_mismatch=len(inner),silhouette_mismatch=len(silhouette),expected_rgba_sha256=sha(bytes(c for px in expected for c in px)),actual_rgba_sha256=metrics["rgba_sha256"],mismatches=[dict(x=n%S,y=n//S,expected=expected[n],actual=actual[n],boundary=n in boundary) for n in bad],strict_status="PASS" if not bad else "HOLD",plan_interior="PASS_BOUNDED")
        data[i]=dict(case_id="synthetic-unit-cube-"+view,view=view,render=rec,comparisons=checks)
    paths=["project/research_scope/vanilla/VAN001/SCOPE_LOCK_V1.json","project/research_scope/vanilla/VAN001/EXECUTION_PLAN_V1.json","project/research_scope/vanilla/VAN001/PREFLIGHT_P05_IMAGE_WRITER_TEST_LOCK.md","scripts/vanilla_presurvey/blender_image/integration_render.py","scripts/vanilla_presurvey/blender_image/integration_writer.py","scripts/vanilla_presurvey/van001_render_domain.py","scripts/vanilla_presurvey/van001_p05_render_restore_probe.py","scripts/vanilla_presurvey/van001_archive_restore.py","scripts/vanilla_presurvey/van001_preflight.py","project/design/research_db/DBD001/design_contract.py","project/design/research_db/DBD001/schema_proposal.sql","src/mcfr/research_db.py"]
    pins={paths[0]:"f062658c88c404393befbe3cb7a796f6fb94a0f0",paths[1]:"0a6fa978c55678680e84cceeb7fc70ba18a84521",paths[5]:"b25ce83f4d8ea6bc4eb8022dd1fa6175840c8251",paths[6]:"e1fb41c4a1664537f7c74a0c85e2868e23b08c02",paths[7]:"5366a1b25c0d429a2dc87fcd80bc1beb90213a0f"}
    # verify actual pins (archive restore pin supplied below)
    for name,pin in pins.items():req(pre.c.git_blob(Path(name).read_bytes())==pin,"code/scope drift "+name)
    identity=dict(image=IMAGE,runtime_lock_sha256=sha(lock_raw),head=os.environ["P05_HEAD"],code={p:sha(Path(p).read_bytes()) for p in paths},manifest=manifest,records=data)
    return data,identity

def setup(root,data,identity):
    root.mkdir();pre.old.initialize(root/"fixture.sqlite")
    with closing(pre.old.open_db(root/"fixture.sqlite","rw")) as db:
        pre.c.apply_proposal(db,(pre.DBD/"schema_proposal.sql").read_text())
        with pre.old.write_transaction(db):
            plan=canon(identity);ih=sha(plan)
            pre.old.register_release(db,dict(release_key=SID,profile="vanilla",target_id="synthetic",version="0",minecraft_version="1.21.11",loader="vanilla",pin_algorithm="SHA256",pin_digest=ih,source=CODE),[])
            pre.old.create_run(db,"p05-image-integration",SID,"NEW",None)
            pid=pre.evidence(db,root,plan,"plan")
            pre.put(db,"research_scope",scope_id=SID,run_id="p05-image-integration",revision=1,manifest_evidence_id=pid,plan_evidence_id=pid,manifest_sha256=ih,plan_sha256=ih,lifecycle="DRAFT")
            pre.put(db,"research_task",scope_id=SID,task_id=TASK,task_kind=CODE,ordinal=0,input_sha256=ih,tool_version=CODE,config_json=plan.decode())
            for i,rec in data.items():
                cid=rec["case_id"]
                pre.put(db,"scope_unit",scope_id=SID,unit_id=f"u{i}",unit_kind="SYNTHETIC",unit_key=cid,required=1,definition_json=pre.c.canonical(rec))
                pre.put(db,"render_case",scope_id=SID,case_id=cid,unit_id=f"u{i}",analysis_task_id=TASK,planned_object_kind="MODEL",planned_object_key=cid,camera_json=pre.c.canonical(rec["render"]),settings_json=pre.c.canonical({"synthetic":True,"rgba":"RGBA8","image":IMAGE}),width=S,height=S)
                pre.put(db,"validation_requirement",scope_id=SID,requirement_id=f"q{i}",unit_id=f"u{i}",task_id=TASK,check_kind="STRICT_RGBA",mandatory=1,expected_json='{"rgba":0}',reference_evidence_id=pid)
            body=canon({"scope_fingerprint":pre.c.scope_fingerprint(db,SID)});mid=pre.evidence(db,root,body,"manifest")
            db.execute("UPDATE research_scope SET manifest_evidence_id=?,manifest_sha256=?,lifecycle='LOCKED',locked_at=?,approved_by=? WHERE scope_id=?",(mid,sha(body),pre.NOW,CODE,SID))
            pre.put(db,"research_attempt",scope_id=SID,task_id=TASK,attempt_id=AID,attempt_no=1,input_sha256=ih,lifecycle="RUNNING",started_at=pre.NOW,environment_json=pre.c.canonical({"image":IMAGE,"lock":LOCK,"identity_sha256":ih}))

def verify_identity(db,identity):
    row=pre.c.one(db,"SELECT input_sha256,environment_json FROM research_attempt WHERE attempt_id=?",(AID,))
    req(row["input_sha256"]==sha(canon(identity)) and json.loads(row["environment_json"])["identity_sha256"]==row["input_sha256"],"restored identity")

def write_frame(root,i,rec,raw,identity):
    with closing(pre.old.open_db(root/"fixture.sqlite","rw")) as db:
        verify_identity(db,identity);seen=links(db,root);pos=len(seen);checks=rec["comparisons"];cid=rec["case_id"]
        metrics=rd.validate_png(raw,rec["render"]);req(metrics["rgba_sha256"]==checks["actual_rgba_sha256"],"validation linkage")
        if i<pos:
            req(seen[i]["case_id"]==cid and seen[i]["png_sha"]==sha(raw) and json.loads(seen[i]["actual_json"])==checks,"conflicting replay")
            return False
        req(i==pos,"noncontiguous resume")
        with pre.old.write_transaction(db):
            # Reuse actual render-domain persistence, conservatively leaves rights UNKNOWN.
            pngid=rd.png_evidence(db,root,raw)
            eid=pre.evidence(db,root,canon(checks),"frame-audit")
            ih=sha(canon(identity));snap=f"snapshot-{i}"
            pre.put(db,"analysis_snapshot",snapshot_id=snap,scope_id=SID,attempt_id=AID,input_sha256=ih,analyzer_version=CODE,config_sha256=ih)
            pre.put(db,"research_object",snapshot_id=snap,object_id=cid,object_kind="MODEL",object_key=cid)
            pre.put(db,"render_output",scope_id=SID,output_id=f"o{i}",case_id=cid,attempt_id=AID,snapshot_id=snap,object_id=cid,generation_status="GENERATED",png_evidence_id=pngid,log_evidence_id=eid,environment_json=pre.c.canonical({"image":IMAGE,"runtime_lock_sha256":LOCK}),reason="SYNTHETIC_IMAGE_WRITER_PROBE")
            pre.put(db,"validation_result",scope_id=SID,result_id=f"r{i}",requirement_id=f"q{i}",attempt_id=AID,render_output_id=f"o{i}",status=checks["strict_status"],actual_json=pre.c.canonical(checks),evidence_id=eid,independent_reference=1,reason="Synthetic exact RGBA; plan interior separately recorded")
            pre.c.append_checkpoint(db,SID,AID,i+1,eid,pre.reader(root),committed_at=pre.NOW)
        return True

def main(mode,out,lock,transfer=None,expected=None,producer_sha=None):
    started=time.monotonic();lock_raw=lock.read_bytes();req(sha(lock_raw)==LOCK,"prior runtime lock pin")
    gl=probe.observe(json.loads(lock_raw),IMAGE)
    host=dict(kernel=platform.release(),cpu=next(line.split(":",1)[1].strip() for line in Path("/proc/cpuinfo").read_text().splitlines() if line.startswith("model name")),glx=gl)
    frames=out/"frames"
    subprocess.run(["xvfb-run","-a","/usr/bin/blender","--background","--factory-startup","--threads","2","--python-exit-code","1","--python",str(Path(__file__).with_name("integration_render.py")),"--","--out",str(frames)],check=True)
    data,identity=audit_frames(frames,lock_raw)
    job={k:os.environ[k] for k in ("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_JOB","P05_HEAD")}
    root=out/"store"
    if mode=="produce":
        setup(root,data,identity)
        req(write_frame(root,0,data[0],(frames/"ISO_NE.png").read_bytes(),identity),"first checkpoint")
        snapshot(root,out/"snapshot")
        digest=pack(out/"snapshot",out/"checkpoint.zip")
        result=dict(status="PASS_BOUNDED_PRODUCER",job=job,host=host,identity_sha256=sha(canon(identity)),checkpoint_sha256=digest,cursor=1,records=data)
    else:
        raw=(transfer/"producer.json").read_bytes();req(sha(raw)==producer_sha,"producer summary hash");prior=json.loads(raw)
        req(prior["job"]["GITHUB_JOB"]!=job["GITHUB_JOB"] and all(prior["job"][k]==job[k] for k in ("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","P05_HEAD")),"independent Job")
        req(prior["identity_sha256"]==sha(canon(identity)) and prior["checkpoint_sha256"]==expected,"independent render or identity drift")
        archive=transfer/"checkpoint.zip";restored=restore(archive,expected,root)
        req(restored["cursor"]==restored["checkpoints"]==1,"initial cursor")
        with closing(pre.old.open_db(root/"fixture.sqlite","ro")) as db:verify_identity(db,identity);req(len(links(db,root))==1,"restore links");before=pre.c.logical_db_digest(db)
        req(not write_frame(root,0,data[0],(frames/"ISO_NE.png").read_bytes(),identity),"replay")
        with closing(pre.old.open_db(root/"fixture.sqlite","ro")) as db:req(pre.c.logical_db_digest(db)==before,"replay changed DB")
        pre.reject(lambda:write_frame(root,0,data[0],(frames/"ISO_NE.png").read_bytes()+b"x",identity))
        # Missing and altered evidence, with freshly calculated outer archive digest.
        controls=["conflicting_replay"]
        for kind in ("missing","altered"):
            bad=out/(kind+".zip")
            with ZipFile(archive) as orig,ZipFile(bad,"w") as variant:
                witness=next(n for n in orig.namelist() if n.endswith(".png"))
                for n in orig.namelist():
                    if n==witness and kind=="missing":continue
                    variant.writestr(n,orig.read(n)+(b"x" if n==witness else b""))
            dest=out/(kind+"-rejected")
            pre.reject(lambda:restore(bad,sha(bad.read_bytes()),dest));req(not dest.exists(),"invalid archive published");controls.append(kind)
        req(write_frame(root,1,data[1],(frames/"ISO_SW.png").read_bytes(),identity),"resume")
        req(not any(write_frame(root,i,data[i],(frames/(data[i]["view"]+".png")).read_bytes(),identity) for i in data),"duplicate write")
        with closing(pre.old.open_db(root/"fixture.sqlite","ro")) as db:
            verify_identity(db,identity);final=links(db,root)
            req(len(final)==2 and db.execute("PRAGMA integrity_check").fetchone()[0]=="ok" and not db.execute("PRAGMA foreign_key_check").fetchall(),"final integrity")
        snapshot(root,out/"snapshot");final_pin=pack(out/"snapshot",out/"final.zip")
        result=dict(status="PASS_BOUNDED_IMAGE_WRITER_RESTORE",job=job,host=host,producer_host=prior["host"],identity_sha256=sha(canon(identity)),restored=restored,cursor=2,links=final,records=data,controls=controls,replay_writes=0,final_zip_sha256=final_pin,strict_legacy="HOLD",gate="PARTIAL_READ_ONLY",minecraft_renders=0)
    req(time.monotonic()-started<35*60,"stop budget")
    (out/("producer.json" if mode=="produce" else "summary.json")).write_bytes(canon(result))
    print("VAN001_P05_IMAGE_WRITER "+canon(result).decode(),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("mode",choices=("produce","consume"));p.add_argument("--out",type=Path,required=True);p.add_argument("--lock",type=Path,required=True);p.add_argument("--transfer",type=Path);p.add_argument("--expected");p.add_argument("--producer-sha");a=p.parse_args()
    main(a.mode,a.out,a.lock,a.transfer,a.expected,a.producer_sha)
