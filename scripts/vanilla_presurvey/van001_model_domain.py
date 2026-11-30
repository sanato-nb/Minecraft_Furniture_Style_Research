"""P02 isolated declared-model domain writer; inheritance/UV resolution are not approved here."""
import hashlib,json
from pathlib import Path
import design_contract as c
from van001_preflight import put

def read_original(q):
    p=Path("1.21.11")/q["source"]["path"];raw=p.read_bytes()
    c.require(not p.is_symlink() and len(raw)==q["source"]["bytes"] and c.git_blob(raw)==q["source"]["git_blob"] and hashlib.sha256(raw).hexdigest()==q["source"]["sha256"],"model source drift")
    doc=json.loads(raw)
    c.require(isinstance(doc,dict) and isinstance(doc.get("elements",[]),list),"unsupported declaration")
    return doc

def snapshot_id(aid,q):
    return aid+":"+q["unit"]["unit_id"]

def insert_model(db,sid,aid,q,eid):
    doc=read_original(q);path=q["source"]["path"];snap=snapshot_id(aid,q)
    a=c.one(db,"SELECT * FROM research_attempt WHERE scope_id=? AND attempt_id=?",(sid,aid))
    cfg=json.loads(a["environment_json"])["identity"]["config_sha256"]
    put(db,"analysis_snapshot",snapshot_id=snap,scope_id=sid,attempt_id=aid,input_sha256=a["input_sha256"],analyzer_version="declared-model-probe-v1",config_sha256=cfg)
    def obj(oid,kind,ptr):
        put(db,"research_object",snapshot_id=snap,object_id=oid,object_kind=kind,object_key=path+"#"+ptr,asset_release=sid,asset_path=path,json_pointer=ptr)
        # The checkpoint is derived metadata, not a copy of the source bytes.
        put(db,"object_evidence",snapshot_id=snap,object_id=oid,evidence_id=eid,evidence_class="CALCULATED",locator_detail=c.canonical({"path":path,"git_blob":q["source"]["git_blob"],"sha256":q["source"]["sha256"],"pointer":ptr,"kind":"PINNED_SOURCE_LOCATOR"}))
    obj("model","MODEL","")
    elements=doc.get("elements",[])
    put(db,"model_definition",snapshot_id=snap,object_id="model",parent_raw=doc.get("parent"),model_format="JAVA_BLOCK_JSON",elements_declared=int("elements" in doc),declared_element_count=len(elements) if "elements" in doc else None,raw_properties_json="{}",provider_id="model" if elements else None,resolution="RESOLVED" if elements else "UNKNOWN")
    for slot,ref in doc.get("textures",{}).items():
        put(db,"model_slot",snapshot_id=snap,model_id="model",slot=slot,declared_value=ref,resolution="UNKNOWN")
    for i,e in enumerate(elements):
        oid=f"element:{i}";ptr=f"/elements/{i}";obj(oid,"ELEMENT",ptr)
        coords={f"{side}_{axis}":v for side in ("from","to") for axis,v in zip("xyz",e[side],strict=True)}
        put(db,"model_element",snapshot_id=snap,object_id=oid,model_id="model",ordinal=i,rotation_json=c.canonical(e["rotation"]) if "rotation" in e else None,raw_properties_json="{}",coordinate_system="MC_BLOCK_0_16",**coords)
        for direction,f in e.get("faces",{}).items():
            fid=f"{oid}:{direction}";obj(fid,"FACE",ptr+"/faces/"+direction)
            put(db,"model_face",snapshot_id=snap,object_id=fid,element_id=oid,direction=direction,texture_raw=f["texture"],declared_uv_json=c.canonical(f["uv"]) if "uv" in f else None,uv_rotation=f.get("rotation"),cullface=f.get("cullface"),tintindex=f.get("tintindex"),raw_properties_json="{}")
    audit_model(db,sid,aid,q,eid)

def audit_model(db,sid,aid,q,eid):
    # Read original pinned bytes again. Compare actual normalized SQL rows to
    # source values directly; do not derive expected values from inserted rows.
    doc=read_original(q);snap=snapshot_id(aid,q);path=q["source"]["path"]
    def many(table):return c.rows(db,"SELECT * FROM "+table+" WHERE snapshot_id=?",(snap,))
    s=c.one(db,"SELECT * FROM analysis_snapshot WHERE snapshot_id=?",(snap,))
    a=c.one(db,"SELECT * FROM research_attempt WHERE scope_id=? AND attempt_id=?",(sid,aid))
    c.require((s["scope_id"],s["attempt_id"],s["input_sha256"],s["config_sha256"],s["analyzer_version"])==(sid,aid,a["input_sha256"],json.loads(a["environment_json"])["identity"]["config_sha256"],"declared-model-probe-v1"),"snapshot identity")
    m=many("model_definition")
    c.require(len(m)==1,"model count")
    m=m[0];ee=doc.get("elements",[])
    c.require((m["object_id"],m["parent_raw"],m["elements_declared"],m["declared_element_count"],m["resolution"],m["provider_id"],m["model_format"],m["raw_properties_json"])==("model",doc.get("parent"),int("elements" in doc),len(ee) if "elements" in doc else None,"RESOLVED" if ee else "UNKNOWN","model" if ee else None,"JAVA_BLOCK_JSON","{}"),"model declaration")
    slots=many("model_slot")
    c.require({x["slot"]:x["declared_value"] for x in slots}==doc.get("textures",{}) and all(x["model_id"]=="model" and x["texture_id"] is None and x["resolution"]=="UNKNOWN" for x in slots),"slot declaration")
    es={x["ordinal"]:x for x in many("model_element")};c.require(set(es)==set(range(len(ee))),"element count")
    expected={"model":("MODEL","")};faces={(x["element_id"],x["direction"]):x for x in many("model_face")};total=0
    for i,e in enumerate(ee):
        x=es[i];oid=x["object_id"];ptr=f"/elements/{i}"
        c.require(oid==f"element:{i}" and x["model_id"]=="model" and x["coordinate_system"]=="MC_BLOCK_0_16" and x["raw_properties_json"]=="{}","element identity")
        c.require([x["from_"+a] for a in "xyz"]==e["from"] and [x["to_"+a] for a in "xyz"]==e["to"] and (json.loads(x["rotation_json"]) if x["rotation_json"] else None)==e.get("rotation"),"element coordinates")
        expected[oid]=("ELEMENT",ptr)
        for direction,f in e.get("faces",{}).items():
            y=faces.get((oid,direction));c.require(y is not None,"missing face");total+=1
            c.require(y["object_id"]==oid+":"+direction and y["texture_raw"]==f["texture"] and (json.loads(y["declared_uv_json"]) if y["declared_uv_json"] else None)==f.get("uv") and y["uv_rotation"]==f.get("rotation") and y["cullface"]==f.get("cullface") and y["tintindex"]==f.get("tintindex") and y["raw_properties_json"]=="{}","face declaration")
            expected[y["object_id"]]=("FACE",ptr+"/faces/"+direction)
    c.require(total==len(faces),"extra face")
    objs=many("research_object");c.require({x["object_id"]:(x["object_kind"],x["json_pointer"]) for x in objs}==expected and all(x["asset_path"]==path and x["asset_release"]==sid and x["object_key"]==path+"#"+x["json_pointer"] for x in objs),"object identity")
    links=many("object_evidence");c.require(len(links)==len(expected),"object evidence count")
    for x in links:
        detail=json.loads(x["locator_detail"])
        c.require(x["object_id"] in expected and x["evidence_id"]==eid and x["evidence_class"]=="CALCULATED" and detail=={"path":path,"git_blob":q["source"]["git_blob"],"sha256":q["source"]["sha256"],"pointer":expected[x["object_id"]][1],"kind":"PINNED_SOURCE_LOCATOR"},"object evidence")
    return {"model_definition":1,"model_element":len(ee),"model_face":total,"model_slot":len(slots),"research_object":len(expected),"object_evidence":len(links)}
