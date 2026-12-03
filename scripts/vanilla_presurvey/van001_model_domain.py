"""P02 isolated model graph and local UV writer. No state/atlas/render approval."""
import hashlib,io,json,math
from collections import Counter,defaultdict
from itertools import product
from pathlib import Path
from PIL import Image
import png
import design_contract as c
from van001_preflight import put
from van001_texture_slots import resolve_slot
from van001_texture_trace import trace
import van001_math_compare as mc

ROOT=Path("1.21.11")
def req(v,m):c.require(v,m)
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(v):return c.canonical(v).encode()
def resource(name,folder,ext):
    ns,sep,key=name.partition(":")
    if not sep:ns,key="minecraft",ns
    req(ns and "/" not in ns and all(s not in ("",".","..") for s in key.split("/")),"invalid resource")
    return "assets/"+ns+"/"+folder+"/"+key+ext
def pin(s):return {k:s[k] for k in ("path","git_blob","sha256","bytes")}
def read(s):
    p=ROOT/s["path"];raw=p.read_bytes()
    req(p.resolve().is_relative_to(ROOT.resolve()) and not p.is_symlink() and len(raw)==s["bytes"] and c.git_blob(raw)==s["git_blob"] and sha(raw)==s["sha256"],"model dependency drift "+s["path"])
    return raw
def chain(path,lookup):
    seen=set();nodes=[]
    while True:
        if path in seen:return nodes,"CYCLE",path
        s=lookup(path)
        if s is None:return nodes,"UNSUPPORTED" if "/builtin/" in path else "MISSING",path
        seen.add(path);doc=json.loads(read(s));req(isinstance(doc,dict) and isinstance(doc.get("elements",[]),list),"unsupported declaration")
        nodes.append((path,doc))
        if "parent" not in doc:return nodes,"UNKNOWN",None
        path=resource(doc["parent"],"models",".json")
def provider(nodes):
    return next((p for p,j in nodes if "elements" in j),None)
def resolve_path(nodes,raw):
    v=resolve_slot(nodes,raw)
    return resource(v,"textures",".png") if v is not None else None
def model_inputs(q,src):
    selected={}
    def lookup(p):
        if p not in src:return None
        selected[p]=pin(src[p]);return selected[p]
    nodes,_,_=chain(q["source"]["path"],lookup)
    pv=provider(nodes);docs=dict(nodes)
    refs=[("#"+k) for k in nodes[0][1].get("textures",{})]
    if pv:refs.extend(f["texture"] for e in docs[pv]["elements"] for f in e.get("faces",{}).values())
    for ref in refs:
        path=resolve_path(nodes,ref)
        if path and lookup(path):lookup(path+".mcmeta")
    return selected
def snapshot_id(aid,q):return aid+":"+q["unit"]["unit_id"]
def candidate_uv(e,direction,f):
    rect=list(f["uv"]) if "uv" in f else list(mc.default_uv(direction,e["from"],e["to"]))
    rotation=f.get("rotation",0)
    corners=[list(mc.uv_corner(rect,rotation,i)) for i in range(4)]
    # Independent projection and permutation check against the declared face.
    def proj(p):
        x,y,z=p
        return {"down":(x,16-z),"up":(x,z),"north":(16-x,16-y),"south":(x,16-y),"west":(z,16-y),"east":(16-z,16-y)}[direction]
    xy=[proj(v) for v in mc.corners(direction,e["from"],e["to"])]
    alt=list(f["uv"]) if "uv" in f else [min(x[0] for x in xy),min(x[1] for x in xy),max(x[0] for x in xy),max(x[1] for x in xy)]
    u,v,U,V=alt
    reference=[[a/16,b/16] for a,b in ((u,v),(u,V),(U,V),(U,v))]
    k=rotation//90;reference=reference[k:]+reference[:k]
    req(rect==alt and corners==reference,"local UV mismatch")
    return rect,corners
def matrix_and_bbox(e):
    r=e.get("rotation");m=mc.rot("x",0)
    origin=[0,0,0]
    if r:
        origin=r["origin"];m=mc.rot(r["axis"],r["angle"])
        if r.get("rescale",False):
            factors=[1/max(abs(m[i][j]) for i in range(3)) for j in range(3)]
            m=[[m[i][j]*factors[j] for j in range(3)] for i in range(3)]
    points=[[x+o for x,o in zip(mc.mv(m,[x-o for x,o in zip(p,origin)]),origin)] for p in product(*zip(e["from"],e["to"]))]
    return dict(matrix=m,origin=origin,element_rotation=r,state_rotation=None,uvlock=None),[list(map(min,zip(*points))),list(map(max,zip(*points)))]
def build(db,sid,aid,q,eid,*,analysis_identity=None):
    pins=q["model_inputs"];path=q["source"]["path"];req(pins[path]==q["source"],"root pin")
    used=set()
    def lookup(p):
        if p in pins:used.add(p);return pins[p]
        return None
    nodes,end,missing=chain(path,lookup);req(nodes and nodes[0][0]==path,"model chain")
    docs=dict(nodes);pv=provider(nodes);els=docs[pv]["elements"] if pv else []
    facts=[pv,len(els),sum(len(e.get("faces",{})) for e in els),sum("uv" in f for e in els for f in e.get("faces",{}).values())]
    proof=[x for x in q["typed_records"] if x["kind"]=="MODEL_PROVIDER"]
    req(len(proof)==1 and proof[0]["id"]==path,"provider oracle absent")
    proof=proof[0];h=sha(enc(facts))
    req(proof["actual_sha256"]==proof["expected_sha256"]==h and proof["status"]==("PASS" if pv else "HOLD"),"P04 provider digest mismatch")
    req(dict(proof["sources"])=={"1.21.11/"+n:pins[n]["git_blob"] for n,_ in nodes},"P04 chain pin mismatch")
    if analysis_identity is None:
        a=c.one(db,"SELECT * FROM research_attempt WHERE scope_id=? AND attempt_id=?",(sid,aid))
        analysis_identity=(a["input_sha256"],json.loads(a["environment_json"])["identity"]["config_sha256"])
    input_digest,config_digest=analysis_identity
    snap=snapshot_id(aid,q);out=defaultdict(list)
    def row(table,**kw):out[table].append(dict(snapshot_id=snap,**kw))
    def obj(oid,kind,p,ptr,context=""):
        row("research_object",object_id=oid,object_kind=kind,object_key=p+"#"+ptr+context,asset_release=sid,asset_path=p,json_pointer=ptr)
        s=pins[p]
        row("object_evidence",object_id=oid,evidence_id=eid,evidence_class="CALCULATED",locator_detail=c.canonical(dict(path=p,git_blob=s["git_blob"],sha256=s["sha256"],pointer=ptr,kind="PINNED_SOURCE_LOCATOR",context=context)))
    row("analysis_snapshot",scope_id=sid,attempt_id=aid,input_sha256=input_digest,analyzer_version="model-graph-local-uv-v2",config_sha256=config_digest)
    mids={p:"model" if i==0 else "parent:"+str(i) for i,(p,_) in enumerate(nodes)}
    for p,j in reversed(nodes):
        mid=mids[p];obj(mid,"MODEL",p,"")
        ancestor=provider(nodes[list(docs).index(p):])
        resolution="RESOLVED" if ancestor else end
        row("model_definition",object_id=mid,parent_raw=j.get("parent"),model_format="JAVA_BLOCK_JSON",elements_declared=int("elements" in j),declared_element_count=len(j["elements"]) if "elements" in j else None,raw_properties_json=c.canonical({k:v for k,v in j.items() if k not in ("parent","elements","textures")}),provider_id=mids[ancestor] if ancestor else None,resolution=resolution)
        if "parent" in j:
            target=resource(j["parent"],"models",".json")
            row("reference_edge",edge_id=mid+":parent",from_object_id=mid,edge_kind="PARENT",declared_reference=j["parent"],declared_namespace=j["parent"].partition(":")[0] if ":" in j["parent"] else "minecraft",target_release=sid if target in mids else None,target_path=target if target in mids else None,resolution="RESOLVED" if target in mids else end,detail="MODEL_PARENT_DECLARATION")
    textures={}
    def texture(ref):
        tp=resolve_path(nodes,ref)
        if not tp:return None,"UNKNOWN"
        s=lookup(tp)
        if not s:return None,"MISSING"
        if tp in textures:return textures[tp],"RESOLVED"
        tid="texture:"+tp;textures[tp]=tid
        raw=read(s)
        with Image.open(io.BytesIO(raw)) as im:
            im.load();w,h=im.size;mode=im.mode;rgba=im.convert("RGBA").tobytes()
        pw,ph,pr,_=png.Reader(bytes=raw).asRGBA8()
        req((w,h,rgba)==(pw,ph,b"".join(bytes(v) for v in pr)),"texture decoder mismatch")
        meta=lookup(tp+".mcmeta");animation=json.loads(read(meta)).get("animation") if meta else None
        obj(tid,"TEXTURE",tp,"")
        row("texture_definition",object_id=tid,width=w,height=h,color_mode=mode,animation_json=c.canonical(animation) if animation is not None else None,sidecar_release=sid if meta else None,sidecar_path=tp+".mcmeta" if meta else None)
        return tid,"RESOLVED"
    for p,j in nodes:
        mid=mids[p]
        for slot,ref in j.get("textures",{}).items():
            tid,status=texture("#"+slot) if p==path else (None,"UNKNOWN")
            row("model_slot",model_id=mid,slot=slot,declared_value=ref,texture_id=tid,resolution=status)
        for i,e in enumerate(j.get("elements",[])):
            oid=("element:" if p==path else mid+":element:")+str(i);ptr=f"/elements/{i}";obj(oid,"ELEMENT",p,ptr)
            coords={f"{side}_{axis}":v for side in ("from","to") for axis,v in zip("xyz",e[side],strict=True)}
            row("model_element",object_id=oid,model_id=mid,ordinal=i,rotation_json=c.canonical(e["rotation"]) if "rotation" in e else None,raw_properties_json=c.canonical({k:v for k,v in e.items() if k not in ("from","to","rotation","faces")}),coordinate_system="MC_BLOCK_0_16",**coords)
            for direction,f in e.get("faces",{}).items():
                fid=oid+":"+direction;obj(fid,"FACE",p,ptr+"/faces/"+direction)
                row("model_face",object_id=fid,element_id=oid,direction=direction,texture_raw=f["texture"],declared_uv_json=c.canonical(f["uv"]) if "uv" in f else None,uv_rotation=f.get("rotation"),cullface=f.get("cullface"),tintindex=f.get("tintindex"),raw_properties_json=c.canonical({k:v for k,v in f.items() if k not in ("texture","uv","rotation","cullface","tintindex")}))
            if p!=pv:continue
            inst="instance:"+str(i)
            obj(inst,"INSTANCE",p,ptr,":local-instance")
            transform,bbox=matrix_and_bbox(e)
            row("geometry_instance",object_id=inst,assembly_id="assembly",assembly_kind="ASSEMBLY",element_id=oid,instance_ordinal=i,transform_json=c.canonical(transform),bbox_json=c.canonical(bbox),coordinate_system="MC_BLOCK_0_16")
            for direction,f in e.get("faces",{}).items():
                fid=oid+":"+direction;bid=inst+":"+direction;obj(bid,"BINDING",p,ptr+"/faces/"+direction,":local-binding")
                tid,status=texture(f["texture"]);rect,uv=candidate_uv(e,direction,f)
                diagnostic=trace(nodes,f["texture"],resource,lambda p:p in pins)
                req((diagnostic["resolution"]=="RESOLVED")==bool(tid),"texture trace disagreement")
                status=diagnostic["resolution"]
                target=diagnostic["target_path"] if tid else None
                row("reference_edge",edge_id=bid+":texture",from_object_id=bid,edge_kind="TEXTURE",declared_reference=f["texture"],declared_namespace=target.split("/")[1] if target else None,target_release=sid if tid else None,target_path=target,resolution=status,detail=c.canonical(diagnostic))
                # Local UV is computed, not a state-specific baked result. No atlas/tint/frame PASS.
                row("face_binding",object_id=bid,instance_id=inst,element_id=oid,face_id=fid,context_key="MODEL_LOCAL_NO_STATE",texture_id=tid,frame_id=None,resolution=status,base_uv_json=c.canonical(rect),base_uv_method="DECLARED" if "uv" in f else "DEFAULT",transformed_uv_json=c.canonical(uv),transform_method="MODEL_LOCAL_FACE_ROTATION_TOP_LEFT_NORMALIZED",uv_status="PARTIAL" if tid else "HOLD")
    obj("assembly","ASSEMBLY",path,"",":local-assembly")
    req(used==set(pins),"extra dependency pin")
    req(len(out["geometry_instance"])==facts[1] and len(out["face_binding"])==facts[2],"provider geometry count")
    return out

ORDER=("analysis_snapshot","research_object","object_evidence","model_definition","texture_definition","model_slot","model_element","model_face","reference_edge","geometry_instance","face_binding")
def insert_model(db,sid,aid,q,eid):
    data=build(db,sid,aid,q,eid)
    for table in ORDER:
        for r in data[table]:put(db,table,**r)
    audit_model(db,sid,aid,q,eid)
def audit_model(db,sid,aid,q,eid):
    # Read pinned bytes again; compare SQL projection, not only row count.
    expected=build(db,sid,aid,q,eid);snap=snapshot_id(aid,q)
    for table in ORDER:
        want=expected[table];got=c.rows(db,"SELECT * FROM "+table+" WHERE snapshot_id=?",(snap,))
        req(len(want)==len(got),"domain row count "+table)
        if want:
            keys=tuple(want[0]);req(all(set(r)==set(keys) for r in want),"row shape")
            def norm(row):return c.canonical({k:row[k] for k in keys})
            # SQLite REAL normalizes integer values to floats.
            for r in want:
                for k in keys:
                    if table=="model_element" and k in ("from_x","from_y","from_z","to_x","to_y","to_z"):r[k]=float(r[k])
            req(sorted(map(norm,want))==sorted(map(norm,got)),"domain value mismatch "+table)
    root=next(r for r in expected["model_definition"] if r["object_id"]=="model")
    counts=Counter({t:len(expected[t]) for t in ORDER})
    counts["root_models"]=1;counts["root_provider_resolved"]=int(root["resolution"]=="RESOLVED");counts["root_inherited"]=int(root["provider_id"] not in (None,"model"))
    counts["resolved_face_bindings"]=sum(r["resolution"]=="RESOLVED" for r in expected["face_binding"])
    counts["hold_face_bindings"]=sum(r["uv_status"]=="HOLD" for r in expected["face_binding"])
    return counts
