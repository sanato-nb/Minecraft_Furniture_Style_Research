#!/usr/bin/env python3
"""P04-C2: independent binding, retry boundary samples, synthetic combined transforms."""
import argparse,hashlib,json,math,struct,sys
from collections import Counter
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_combined_mesh as b
import van001_state_mesh as s
import van001_element_mesh as el
import van001_math_compare as c
D=s.D
def check(v,m):
    if not v:raise ValueError(m)
def canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"))
def source_bytes(p):
    raw=Path(p).read_bytes()
    check((hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),len(raw))==s.TREE[str(p)],"source pin "+str(p))
    return raw
def independent(model,idx,face):
    # Independently traverse fresh original bytes leaf-first; search slot definitions on demand.
    def path(resource,folder,ext):
        parts=resource.split(":",1)
        ns,stem=parts if len(parts)==2 else ("minecraft",parts[0])
        if any(x in ("",".","..") for x in stem.split("/")):raise ValueError("invalid resource")
        return s.ROOT/"assets"/ns/folder/(stem+ext)
    nodes=[];seen=set();p=path(model,"models",".json")
    while str(p) in s.TREE:
        check(p not in seen,"cycle");seen.add(p);doc=json.loads(source_bytes(p));nodes.append(doc)
        if "parent" not in doc:break
        p=path(doc["parent"],"models",".json")
    provider=next((x for x in nodes if "elements" in x),None)
    check(provider is not None,"reference provider missing")
    fd=provider["elements"][idx]["faces"][face];raw=fd["texture"];visited=set()
    while raw.startswith("#"):
        k=raw[1:]
        if k in visited:return None,"ALIAS_CYCLE"
        visited.add(k)
        val=next((x["textures"][k] for x in nodes if k in x.get("textures",{})),None)
        if val is None:return None,"ALIAS_MISSING"
        raw=val
    try:p=path(raw,"textures",".png")
    except ValueError:return None,"PATH_INVALID"
    return (p,"DIRECT") if str(p) in s.TREE else (None,"PATH_MISSING_OR_ATLAS")
def loops(e,f,x,y,lock,ft,st,et):
    verts,uv=b.candidate_face(e,f,x,y,lock);ev,eu=b.expected_face(e,f,x,y,lock,ft,st,et)
    mesh=bpy.data.meshes.new("C2_face");mesh.from_pydata(verts,[],[(0,1,2,3)]);mesh.update()
    layer=mesh.uv_layers.new()
    for j,u in enumerate(uv):layer.data[j].uv=u
    actual=[tuple(layer.data[j].uv) for j in mesh.polygons[0].loop_indices]
    positions=[tuple(mesh.vertices[mesh.loops[j].vertex_index].co) for j in mesh.polygons[0].loop_indices]
    err=max(max(c.err(a,z) for a,z in zip(actual,eu)),max(c.err(a,z) for a,z in zip(positions,ev)))
    bpy.data.meshes.remove(mesh);check(err<=1e-6,"mesh mismatch")
    n=b.cross(b.sub(ev[1],ev[0]),b.sub(ev[2],ev[0]))
    return actual,eu,math.sqrt(sum(x*x for x in n))>1e-12,err
def synth(ft,st,et):
    # Nonidentity locked transforms, all 12 observed nonidentity locked groups,
    # all 17 observed element formats, six faces and 4 face rotations.
    ev=json.loads((D/"PREFLIGHT_P04_A_EVIDENCE.json").read_bytes())["summary"]
    gs=[(x["x"],x["y"]) for x in ev["state"]["transform_groups"] if x["uvlock"] and (x["x"] or x["y"])]
    rs=[(x["axis"],x["angle"],x["rescale"]) for x in ev["model"]["element_rotations"]]
    cnt=Counter();maxerr=0.
    for x,y in gs:
        for axis,angle,rescale in rs:
            for f in c.FACES:
                for r in (0,90,180,270):
                    e={"from":[2,3,5],"to":[9,11,14],"rotation":{"axis":axis,"angle":angle,"rescale":rescale,"origin":[3,7,4]},"faces":{f:{"texture":"#fixture","uv":[1,3,10,13],"rotation":r}}}
                    a,u,ok,err=loops(e,f,x,y,True,ft,st,et);check(ok,"synthetic degenerate")
                    _,wrong=b.expected_face(e,f,x,y,False,ft,st,et)
                    cnt["missing_lock_different_loops"]+=sum(c.err(q,w)>1e-6 for q,w in zip(a,wrong))
                    cnt["cases"]+=1;cnt["loops"]+=4;maxerr=max(maxerr,err)
    check(len(gs)==12 and len(rs)==17 and cnt["cases"]==4896 and cnt["missing_lock_different_loops"]>0,"synthetic denominator")
    return dict(cnt,max_error=maxerr,lock_groups=len(gs),element_groups=len(rs))
POINTS=[((0,1,2),(.2,.3,.5)),((0,2,3),(.23,.31,.46)),((0,1,2),(.37,.41,.22))]
def interp(uv,ids,w):return [sum(uv[k][j]*v for k,v in zip(ids,w)) for j in (0,1)]
def boundary(u,w,h):
    x,y=u[0]*w,(1-u[1])*h
    if not 0<=x<w or not 0<=y<h:return "EDGE"
    if min(abs(x-round(x)),abs(y-round(y)))<=1e-4:return "BOUNDARY"
    return "INTERIOR"
def retry(ref,w,h):
    # A true texel center strictly inside the UV rectangle. Recover triangle weights.
    x0,x1=min(v[0] for v in ref),max(v[0] for v in ref);y0,y1=min(v[1] for v in ref),max(v[1] for v in ref)
    if x1-x0<1e-10 or y1-y0<1e-10:return None
    def center(lo,hi,n):
        options=[(i+.5)/n for i in range(n) if lo+1e-7<(i+.5)/n<hi-1e-7]
        return min(options,key=lambda x:abs(x-(lo+hi)/2)) if options else None
    u,v=center(x0,x1,w),center(y0,y1,h)
    if u is None or v is None:return None
    for ids in [(0,1,2),(0,2,3)]:
        p,q,r=[ref[i] for i in ids]
        a,b=q[0]-p[0],r[0]-p[0];d,e=q[1]-p[1],r[1]-p[1];det=a*e-b*d
        if abs(det)<1e-12:continue
        l=((u-p[0])*e-(v-p[1])*b)/det;m=(a*(v-p[1])-d*(u-p[0]))/det
        weights=(1-l-m,l,m)
        if min(weights)>=-1e-8:return ids,weights
    return None
def main(out):
    for name,pin in [("PREFLIGHT_P04_B1_OFFICIAL.tsv","9b853998fab6aa25d6e625ec7ff04878124ce4f2"),("PREFLIGHT_P04_B3_OFFICIAL.tsv","61d4140642b5d0a9b9dc001636646adadf25f8c0"),("PREFLIGHT_P04_C1_EVIDENCE.json","2d8ed9b577c0b60c1c75a7602a2c2b72edd699dd")]:
        check(b.blob(D/name)==pin,"reference pin")
    ft,st=s.reference();et,_=el.load_reference(D/"PREFLIGHT_P04_B3_OFFICIAL.tsv")
    syn=synth(ft,st,et);out.mkdir(parents=True,exist_ok=True)
    bindings=Counter();probes=Counter();geo={};bind={};dims={};digest=hashlib.sha256();faces=0;options=0
    with (out/"samples.jsonl").open("w") as stream:
        for p in sorted((s.ROOT/"assets/minecraft/blockstates").glob("**/*.json")):
            doc=s.read(p);defs=list(doc["variants"].values()) if "variants" in doc else [v["apply"] for v in doc["multipart"]]
            for ri,raw in enumerate(defs):
                for oi,o in enumerate(raw if isinstance(raw,list) else [raw]):
                    options+=1;model=o["model"];pv,els=s.provider(model);x,y,lock=s.group(o)
                    for i,e in enumerate(els):
                        for f,fd in sorted(e.get("faces",{}).items()):
                            faces+=1;key=(str(pv),i,f,x,y,lock)
                            if key not in geo:geo[key]=loops(e,f,x,y,lock,ft,st,et)
                            a,u,ok,_=geo[key];bk=(model,i,f)
                            if bk not in bind:
                                actual=b.resolve_texture(model,fd["texture"]);expected=independent(model,i,f)
                                check(actual==expected,"binding mismatch "+str(bk));bind[bk]=actual
                            path,status=bind[bk];bindings[status]+=1
                            reason=None
                            if not ok:reason="HOLD_DEGENERATE"
                            elif "tintindex" in fd:reason="HOLD_TINT"
                            elif path is None:reason="HOLD_"+status
                            elif str(path)+".mcmeta" in s.TREE:reason="HOLD_METADATA_OR_ANIMATION"
                            if reason:probes[reason]+=3;continue
                            if path not in dims:
                                raw=source_bytes(path);dims[path]=struct.unpack_from(">II",raw,16)
                            w,h=dims[path]
                            for j,(ids,weights) in enumerate(POINTS):
                                au,eu=interp(a,ids,weights),interp(u,ids,weights)
                                stt=boundary(eu,w,h);tag="ORIGINAL_INTERIOR"
                                if stt=="BOUNDARY":
                                    probes["ORIGINAL_BOUNDARY"]+=1
                                    repl=retry(u,w,h)
                                    if repl is None:probes["HOLD_NO_INTERIOR_CENTER"]+=1;continue
                                    ids,weights=repl;au,eu=interp(a,ids,weights),interp(u,ids,weights);tag="RETRY_CENTER"
                                    check(boundary(eu,w,h)=="INTERIOR","retry not interior")
                                elif stt=="EDGE":probes["HOLD_EDGE"]+=1;continue
                                probes[tag]+=1
                                row=canon(dict(id=[str(p),ri,oi,i,f,j],path=str(path),actual=au,reference=eu,tag=tag))
                                stream.write(row+"\n");digest.update((row+"\n").encode())
    check(options==7592 and faces==73610,"denominator")
    check(probes["ORIGINAL_BOUNDARY"]==64969 and probes["ORIGINAL_INTERIOR"]==147827,"C1 baseline replay")
    check(probes["RETRY_CENTER"]+probes["HOLD_NO_INTERIOR_CENTER"]==64969,"retry denominator")
    check(sum(bindings.values())==faces,"binding denominator")
    result=dict(status="BOUNDED_C2_MESH",options=options,faces=faces,binding_occurrences=dict(bindings),unique_bindings=len(bind),synthetic=syn,probes=dict(probes),sample_sha256=digest.hexdigest(),blender=bpy.app.version_string)
    (out/"mesh.json").write_text(canon(result)+"\n");print("VAN001_C2_MESH "+canon(result),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);main(a.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
