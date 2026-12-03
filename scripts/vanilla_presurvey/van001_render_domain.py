"""Bounded render persistence: generated evidence is distinct from accuracy."""
import io,json,math,os,shutil
from collections import Counter
from pathlib import Path
from PIL import Image
import png
import design_contract as c
from van001_preflight import put,reader,NOW
import van001_model_domain as m
MODEL="assets/minecraft/models/block/acacia_planks.json"
D=Path("project/research_scope/vanilla/VAN001")
def req(v,msg):c.require(v,msg)
def key(slot):return slot["path"]+"#"+c.canonical([slot["group"],slot["key"]])
def case_row(sid,unit,slot,plan):
    req(unit["key"]==slot["case_id"] and unit["source_path"]==slot["path"] and m.sha(m.enc([slot[k] for k in ("group","path","key","view")]))==slot["case_id"],"render slot identity")
    return dict(scope_id=sid,case_id=slot["case_id"],unit_id=unit["unit_id"],analysis_task_id=unit["batch"],planned_object_kind="MODEL" if slot["group"]=="MODEL" else "ASSEMBLY",planned_object_key=key(slot),camera_json=c.canonical(dict(view=slot["view"],plan=plan["camera"])),settings_json=c.canonical(dict(approval="PREFLIGHT_ONLY",slot=slot,analysis_task_binding="ISOLATED_RENDER_ATTEMPT_NOT_PRODUCTION_DEPENDENCY")),width=256,height=256)
def inputs(slot,geom,manifest,src):
    cid=slot["case_id"];req(geom["case_id"]==cid and geom["group"]==slot["group"],"candidate identity")
    rec=manifest.get(cid)
    if rec:
        req(slot["path"]==MODEL and all(rec[k]==slot[k] for k in ("case_id","path","group","key","view")) and geom["faces"]==6 and geom["elements"]==1,"render proof identity")
        for p,pin in rec["source_pins"].items():req(p in src and pin==m.pin(src[p]),"render input source pin")
        req(MODEL in rec["source_pins"],"root model pin")
    return dict(slot=slot,candidate=geom,generated=rec)
def validate_png(raw,rec):
    req(m.sha(raw)==rec["png_sha256"] and len(raw)==rec["bytes"],"render PNG digest")
    with Image.open(io.BytesIO(raw)) as img:
        req(img.format=="PNG" and img.mode=="RGBA" and img.size==(256,256),"render PNG format")
        img.load();rgba=img.tobytes()
    w,h,pr,_=png.Reader(bytes=raw).asRGBA8()
    req((w,h,b"".join(bytes(v) for v in pr))==(256,256,rgba),"render decoder disagreement")
    a=rgba[3::4];req(a.count(0)>0 and a.count(255)>0,"empty or unmasked render")
    return dict(rgba_sha256=m.sha(rgba),transparent=a.count(0),opaque=a.count(255),partial=len(a)-a.count(0)-a.count(255))
def check_record(q,raw):
    inp=q["render_inputs"];slot=inp["slot"];rec=inp["generated"]
    req(rec is not None and rec["resolution"]==[256,256] and rec["settings"]==dict(transparent=True,nearest=True,emission=1,srgb="Standard",exposure=0,gamma=1,dither=0),"render settings")
    req(rec["view"] in ("ISO_NE","ISO_SW") and rec["environment"]["engine"]=="BLENDER_EEVEE","environment")
    ca=rec["camera"];v=[1,1,-1] if rec["view"]=="ISO_NE" else [-1,1,1];scale=1.125*4/math.sqrt(6)
    req(ca["direction_mc"]==v and ca["center_blender"]==[0,0,0] and abs(ca["scale"]-scale)<1e-6 and abs(ca["distance"]-4*scale)<1e-5 and abs(ca["near"]-.01)<1e-6 and abs(ca["far"]-(16*scale+1))<1e-5,"independent cube camera formula")
    pins=rec["source_pins"]
    for p,pin in pins.items():m.read(pin)
    nodes,_,_=m.chain(MODEL,pins.get);pv=m.provider(nodes);req(pv==rec["provider"],"provider pin")
    els=dict(nodes)[pv]["elements"];req(len(els)==1 and els[0]["from"]==[0,0,0] and els[0]["to"]==[16,16,16] and not els[0].get("rotation") and len(els[0]["faces"])==6,"cube geometry")
    tex="assets/minecraft/textures/block/acacia_planks.png"
    req(set(pins)=={p for p,j in nodes}|{tex} and all(m.resolve_path(nodes,f["texture"])==tex and "tintindex" not in f for f in els[0]["faces"].values()),"cube texture")
    with Image.open(io.BytesIO(m.read(pins[tex]))) as im:
        req(im.convert("RGBA").getchannel("A").getextrema()==(255,255),"source alpha")
    return validate_png(raw,rec)
def png_evidence(db,root,raw):
    h=m.sha(raw);eid="render-png-"+h;loc="evidence/"+eid+".png";p=root/loc;p.parent.mkdir(exist_ok=True)
    if p.exists():req(p.read_bytes()==raw,"PNG evidence collision")
    else:
        tmp=p.with_suffix(".tmp")
        with tmp.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
        os.replace(tmp,p)
    if not c.rows(db,"SELECT 1 FROM evidence_item WHERE evidence_id=?",(eid,)):
        put(db,"evidence_item",evidence_id=eid,content_sha256=h,byte_count=len(raw),locator=loc,storage_kind="LOCAL_ARCHIVE",retention_state="VERIFIED_AVAILABLE",verified_at=NOW,rights_state="UNKNOWN",origin_kind="DERIVED")
    c.require_evidence(db,eid,reader(root));return eid
def row_expected(sid,aid,q,eid,pngid=None):
    inp=q["render_inputs"];slot=inp["slot"];rec=inp["generated"];uid=q["unit"]["unit_id"]
    return dict(scope_id=sid,output_id=uid,case_id=slot["case_id"],attempt_id=aid,snapshot_id=m.snapshot_id(aid,q) if rec else None,object_id="render-object" if rec else None,generation_status="GENERATED" if rec else "NOT_GENERATED",png_evidence_id=pngid,log_evidence_id=eid,environment_json=c.canonical(rec["environment"] if rec else {"approval":"PREFLIGHT_ONLY"}),reason="GENERATED_FILE_ONLY_ACCURACY_HOLD" if rec else "EXISTING_UNSUPPORTED_RENDER_SLOT_HOLD" if inp["candidate"]["faces"]==0 else "OUTSIDE_BOUNDED_GENERATION_FIXTURE")
def insert_render(db,root,sid,aid,q,eid):
    inp=q["render_inputs"];slot=inp["slot"];rec=inp["generated"];pngid=None
    if rec:
        raw=(root/"incoming_render"/(slot["case_id"]+".png")).read_bytes();metrics=check_record(q,raw);pngid=png_evidence(db,root,raw)
        snap=m.snapshot_id(aid,q);at=c.one(db,"SELECT * FROM research_attempt WHERE scope_id=? AND attempt_id=?",(sid,aid))
        put(db,"analysis_snapshot",snapshot_id=snap,scope_id=sid,attempt_id=aid,input_sha256=at["input_sha256"],analyzer_version="render-persistence-probe-v1",config_sha256=json.loads(at["environment_json"])["identity"]["config_sha256"])
        put(db,"research_object",snapshot_id=snap,object_id="render-object",object_kind="MODEL",object_key=key(slot),asset_release=sid,asset_path=slot["path"],json_pointer="")
        put(db,"object_evidence",snapshot_id=snap,object_id="render-object",evidence_id=eid,evidence_class="CALCULATED",locator_detail=c.canonical(dict(slot=slot,pins=rec["source_pins"],camera=rec["camera"])))
        put(db,"object_evidence",snapshot_id=snap,object_id="render-object",evidence_id=pngid,evidence_class="OBSERVED",locator_detail=c.canonical(metrics))
    put(db,"render_output",**row_expected(sid,aid,q,eid,pngid));audit_render(db,root,sid,aid,q,eid)
def audit_render(db,root,sid,aid,q,eid):
    inp=q["render_inputs"];slot=inp["slot"];rec=inp["generated"]
    req(q["status"]=="HOLD","render accuracy promoted")
    if inp["candidate"]["faces"]==0:
        req(len(q["typed_records"])==1 and q["typed_records"][0]["kind"]=="UNSUPPORTED_RENDER_SLOT" and q["typed_records"][0]["id"]==slot["case_id"] and q["typed_records"][0]["status"]=="HOLD","unsupported render proof")
    else:req(not q["typed_records"],"unexpected render proof")
    plan=json.loads((D/"EXECUTION_PLAN_V1.json").read_bytes())
    expected=case_row(sid,q["unit"],slot,plan);got=c.one(db,"SELECT * FROM render_case WHERE scope_id=? AND case_id=?",(sid,slot["case_id"]))
    req(all(got[k]==v for k,v in expected.items()),"render case drift")
    got=c.one(db,"SELECT * FROM render_output WHERE scope_id=? AND output_id=?",(sid,q["unit"]["unit_id"]))
    pngid="render-png-"+rec["png_sha256"] if rec else None
    req(all(got[k]==v for k,v in row_expected(sid,aid,q,eid,pngid).items()),"render output drift")
    if rec:
        ev=c.one(db,"SELECT * FROM evidence_item WHERE evidence_id=?",(pngid,));c.require_evidence(db,pngid,reader(root));metrics=check_record(q,reader(root)(ev))
        req(ev["rights_state"]=="UNKNOWN","render rights promotion")
        ob=c.one(db,"SELECT * FROM research_object WHERE snapshot_id=? AND object_id='render-object'",(got["snapshot_id"],));req(ob["object_key"]==key(slot) and ob["asset_path"]==slot["path"],"render object mismatch")
        oe=c.one(db,"SELECT * FROM object_evidence WHERE snapshot_id=? AND object_id='render-object' AND evidence_id=?",(got["snapshot_id"],pngid));req(json.loads(oe["locator_detail"])==metrics and oe["evidence_class"]=="OBSERVED","render evidence drift")
    return Counter(slots=1,generated=int(rec is not None),not_generated=int(rec is None),zero_geometry=int(inp["candidate"]["faces"]==0),accuracy_hold=1)
