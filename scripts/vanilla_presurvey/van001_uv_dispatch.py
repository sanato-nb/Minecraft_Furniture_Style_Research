"""Actual Blender per-face UV/geometry/cullface audit; bounded preflight."""
import argparse,hashlib,json,math,subprocess,sys
from collections import Counter
from functools import lru_cache
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_combined_mesh as b
import van001_state_mesh as s
import van001_element_mesh as el
import van001_math_compare as c
def require(v,m):
    if not v:raise ValueError(m)
def canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(v):return hashlib.sha256(v).hexdigest()
def blob(p):
    raw=Path(p).read_bytes();return hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
@lru_cache(None)
def pin(p):
    s.read(Path(p));return [p,s.TREE[p][0]]
@lru_cache(None)
def chain(model):
    p=s.path_for(model);out=[];seen=set()
    while str(p) in s.TREE:
        require(p not in seen,"cycle");seen.add(p);out.append(str(p));j=s.read(p)
        if "parent" not in j:break
        p=s.path_for(j["parent"])
    return out
def decision(av,ev,au,eu,aw,ew,ac,ec,degenerate):
    if len(av)!=4 or len(ev)!=4 or len(au)!=4 or len(eu)!=4:return "FAIL","BAD_CORNER_COUNT"
    vals=[t for q in av+ev+au+eu for t in q]
    if not all(math.isfinite(t) for t in vals):return "FAIL","NONFINITE"
    err=max(c.err(a,e) for a,e in zip(av+au,ev+eu))
    if err>1e-6 or ac!=ec or (not degenerate and aw!=ew):return "FAIL","GEOMETRY_UV_DISCRETE_MISMATCH"
    if degenerate:return "HOLD","DEGENERATE_WINDING_UNSUPPORTED"
    return "PASS","BOUNDED_MESH_UV"
def model(p,els,x,y,lock,ft,st,et):
    vv=[];uu=[];faces=[];keys=[]
    for i,e in enumerate(els):
        for f in sorted(e.get("faces",{})):
            v,u=b.candidate_face(e,f,x,y,lock);n=len(vv);vv.extend(v);uu.extend(u);faces.append(tuple(range(n,n+4)));keys.append((i,f))
    mesh=bpy.data.meshes.new("van001_uv_dispatch");mesh.from_pydata(vv,[],faces);mesh.update();layer=mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for j in poly.loop_indices:layer.data[j].uv=uu[j]
    ref=s.read(p)["elements"];out={}
    normals={"east":(1,0,0),"west":(-1,0,0),"up":(0,1,0),"down":(0,-1,0),"south":(0,0,1),"north":(0,0,-1)}
    require(len(mesh.polygons)==len(keys),"mesh faces")
    for poly,(i,f) in zip(mesh.polygons,keys):
        e=ref[i];fd=e["faces"][f];ev,eu=b.expected_face(e,f,x,y,lock,ft,st,et)
        av=[list(mesh.vertices[mesh.loops[j].vertex_index].co) for j in poly.loop_indices];au=[list(layer.data[j].uv) for j in poly.loop_indices];ev=[list(t) for t in ev];eu=[list(t) for t in eu]
        n=b.cross(b.sub(ev[1],ev[0]),b.sub(ev[2],ev[0]));length=math.sqrt(sum(t*t for t in n));degenerate=length<=1e-12
        # Winding compares the actual mesh normal against independently derived ordered corners.
        aw=None if degenerate else sum(t*q/length for t,q in zip(n,poly.normal))>1-1e-6;ew=None if degenerate else True
        ac=ec=None
        if "cullface" in fd:
            cf=fd["cullface"];ec=b.direction(st[x,y,cf][0]@Vector(normals[cf]));ac=b.direction(c.mv(c.state_matrix(x,y),normals[cf]))
        status,reason=decision(av,ev,au,eu,aw,ew,ac,ec,degenerate)
        out[i,f]=dict(actual=dict(position=av,uv=au,winding=aw,cullface=ac),expected=dict(position=ev,uv=eu,winding=ew,cullface=ec),status=status,reason=reason,max_error=max(c.err(a,e) for a,e in zip(av+au,ev+eu)))
    bpy.data.meshes.remove(mesh);return out
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    refs={"PREFLIGHT_P04_B1_OFFICIAL.tsv":"9b853998fab6aa25d6e625ec7ff04878124ce4f2","PREFLIGHT_P04_B3_OFFICIAL.tsv":"61d4140642b5d0a9b9dc001636646adadf25f8c0","SCOPE_LOCK_V1.json":"f062658c88c404393befbe3cb7a796f6fb94a0f0","EXECUTION_PLAN_V1.json":"0a6fa978c55678680e84cceeb7fc70ba18a84521"}
    for p,h in refs.items():require(blob(s.D/p)==h,"pin "+p)
    code={p:sha(Path(p).read_bytes()) for p in ["scripts/vanilla_presurvey/"+n for n in ("van001_uv_dispatch.py","van001_combined_mesh.py","van001_state_mesh.py","van001_element_mesh.py","van001_math_compare.py")]}
    cfg=dict(scope=refs["SCOPE_LOCK_V1.json"],plan=refs["EXECUTION_PLAN_V1.json"],references=refs,code=code,blender=bpy.app.version_string,python=sys.version,tolerance=1e-6)
    h=sha(canon(cfg));ft,st=s.reference();et,_=el.load_reference(s.D/"PREFLIGHT_P04_B3_OFFICIAL.tsv")
    cache={};ids=set();cnt=Counter();groups=Counter();digest=hashlib.sha256();maxerr=0.;negative=0
    with (out/"uv_dispatch.jsonl").open("wb") as stream:
        for p in sorted((s.ROOT/"assets/minecraft/blockstates").glob("**/*.json")):
            doc=s.read(p);defs=list(doc["variants"].values()) if "variants" in doc else [q["apply"] for q in doc["multipart"]]
            for ri,v in enumerate(defs):
                for oi,o in enumerate(v if isinstance(v,list) else [v]):
                    x,y,lock=s.group(o);groups[x,y,lock]+=1;pv,els=s.provider(o["model"])
                    if pv is None:continue
                    k=(str(pv),x,y,lock)
                    if k not in cache:cache[k]=model(pv,els,x,y,lock,ft,st,et)
                    sources=[pin(q) for q in sorted(set([str(p)]+chain(o["model"])))]
                    for (i,f),q in cache[k].items():
                        ident=[str(p),ri,oi,i,f];ik=tuple(ident);require(ik not in ids,"duplicate");ids.add(ik)
                        row=dict(kind="MESH_UV_CULLFACE",id=ident,sources=sources,config_sha256=h,status=q["status"],reason=q["reason"],actual_sha256=sha(canon(q["actual"])),expected_sha256=sha(canon(q["expected"])),max_error=q["max_error"])
                        raw=canon(row)+b"\n";stream.write(raw);digest.update(raw);cnt[row["status"]]+=1;maxerr=max(maxerr,q["max_error"])
                        if not negative and row["status"]=="PASS":
                            a,e=q["actual"],q["expected"];bad=[list(v) for v in a["uv"]];bad[0][0]+=.01
                            require(decision(a["position"],e["position"],bad,e["uv"],a["winding"],e["winding"],a["cullface"],e["cullface"],False)[0]=="FAIL","actual UV mutation")
                            require(decision(a["position"],e["position"],a["uv"],e["uv"],False,True,a["cullface"],e["cullface"],False)[0]=="FAIL","actual winding mutation")
                            require(decision(a["position"],e["position"],a["uv"],e["uv"],a["winding"],e["winding"],"wrong",e["cullface"],False)[0]=="FAIL","actual cull mutation")
                            negative=3
    require(len(ids)==73610 and cnt=={"PASS":73450,"HOLD":160} and sum(groups.values())==7592 and len(groups)==29 and negative==3,"coverage/disposition")
    result=dict(status="PASS_BOUNDED_MESH_UV",rows=len(ids),counts=dict(cnt),groups=len(groups),options=sum(groups.values()),unique_meshes=len(cache),max_error=maxerr,negative_fixtures=negative,config=cfg,ledger_sha256=digest.hexdigest(),limits="Actual Blender ordered positions/UV, independent official fixture-based reference, winding and declared cullface direction. Not final game bake/atlas/neighbor culling or per-state assemblies. Geometry deduplicated by provider/x/y/uvlock, occurrence IDs preserved.")
    (out/"uv_dispatch_summary.json").write_bytes(canon(result)+b"\n");print("VAN001_UV_DISPATCH "+canon(result).decode(),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);main(a.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
