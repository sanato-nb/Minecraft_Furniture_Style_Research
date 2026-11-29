#!/usr/bin/env python3
"""P04-C1: all declared option occurrences, combined face transforms and bounded texture probes."""
import argparse, hashlib, json, math, sys, subprocess
from collections import Counter
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_math_compare as c
import van001_state_mesh as s
import van001_element_mesh as el
D=s.D
def require(ok,msg):
    if not ok:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False)
def blob(p):return subprocess.check_output(["git","hash-object",str(p)],text=True).strip()
def group(e):
    r=e.get("rotation")
    return (r["axis"],r["angle"],r.get("rescale",False)) if r is not None else None
def candidate_face(e,f,x,y,lock):
    a=c.state_matrix(x,y);g=group(e);fd=e["faces"][f]
    rect=fd.get("uv",c.default_uv(f,e["from"],e["to"]))
    vs=[];uvs=[]
    for j,p in enumerate(c.corners(f,e["from"],e["to"])):
        if g is not None:p=el.position(el.matrix(*g),p,e["rotation"]["origin"])
        p=c.mv(a,[t-8 for t in p]);vs.append(s.mc_to_b([t+8 for t in p]))
        u,v=c.uv_corner(rect,fd.get("rotation",0),j)
        if lock:
            u,v,_=c.mv(c.locked_matrix(a,f),[u-.5,v-.5,0]);u+=.5;v+=.5
        uvs.append((u,1-v))
    return vs,uvs
def expected_face(e,f,x,y,lock,ft,st,et):
    fd=e["faces"][f];r=fd.get("rotation",0);lo=e["from"];hi=e["to"];g=group(e)
    # Official fixture corner-to-side and UV permutation, independent of candidate corner function.
    points=[];base=[]
    for j in range(4):
        p,u=ft[f,r,j];points.append(tuple(lo[i] if t==(2,3,5)[i] else hi[i] for i,t in enumerate(p)));base.append(u)
    projected=[s.ref_projection(f,p) for p in points]
    rect=fd.get("uv",[min(p[0] for p in projected),min(p[1] for p in projected),max(p[0] for p in projected),max(p[1] for p in projected)])
    mi=[min(v[i] for v in base) for i in range(2)]
    a,b=st[x,y,f];vs=[];uvs=[]
    for p,u in zip(points,base):
        p=Vector(p)
        if g is not None:
            o=Vector(e["rotation"]["origin"]);p=Matrix(et[g])@(p-o)+o
        p=a@(p-Vector((8,8,8)))+Vector((8,8,8))
        uv=Vector([(rect[0] if u[0]==mi[0] else rect[2])/16-.5,(rect[1] if u[1]==mi[1] else rect[3])/16-.5,0])
        if lock:uv=b@uv
        vs.append(s.mc_to_b(p));uvs.append((uv.x+.5,.5-uv.y))
    return vs,uvs
def direction(v):
    dirs={"east":(1,0,0),"west":(-1,0,0),"up":(0,1,0),"down":(0,-1,0),"south":(0,0,1),"north":(0,0,-1)}
    return max(dirs,key=lambda f:sum(x*y for x,y in zip(v,dirs[f])))
def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def sub(a,b):return [x-y for x,y in zip(a,b)]
def resolve_texture(model,raw):
    p=s.path_for(model);chain=[];seen=set()
    while str(p) in s.TREE:
        require(p not in seen,"texture parent cycle");seen.add(p);doc=s.read(p);chain.append(doc)
        if "parent" not in doc:break
        p=s.path_for(doc["parent"])
    table={}
    for doc in reversed(chain):table.update(doc.get("textures",{}))
    seen=set()
    while raw.startswith("#"):
        if raw in seen:return None,"ALIAS_CYCLE"
        seen.add(raw)
        if raw[1:] not in table:return None,"ALIAS_MISSING"
        raw=table[raw[1:]]
    ns,sep,key=raw.partition(":")
    if not sep:ns,key="minecraft",ns
    if any(x in ("",".","..") for x in key.split("/")):return None,"PATH_INVALID"
    p=s.ROOT/"assets"/ns/"textures"/(key+".png")
    if str(p) not in s.TREE:return None,"PATH_MISSING_OR_ATLAS"
    return p,"DIRECT"
def actual_model(p,els,x,y,lock,ft,st,et):
    verts=[];polys=[];uvs=[];keys=[]
    for i,e in enumerate(els):
        for f in sorted(e.get("faces",{})):
            v,u=candidate_face(e,f,x,y,lock);off=len(verts);verts.extend(v);uvs.extend(u);polys.append(tuple(range(off,off+4)));keys.append((i,f))
    mesh=bpy.data.meshes.new("VAN001_combined_probe");mesh.from_pydata(verts,[],polys);mesh.update()
    layer=mesh.uv_layers.new(name="UVMap")
    for poly in mesh.polygons:
        for j in poly.loop_indices:layer.data[j].uv=uvs[j]
    # Independent fresh source read. All loop associations preserved before any game-specific rebake.
    ref=s.read(p)["elements"];counts=Counter();negative=Counter();maxerr=0.;samples=[]
    a=c.state_matrix(x,y)
    normals={"east":(1,0,0),"west":(-1,0,0),"up":(0,1,0),"down":(0,-1,0),"south":(0,0,1),"north":(0,0,-1)}
    require(len(mesh.polygons)==len(keys),"polygon count")
    for poly,(i,f) in zip(mesh.polygons,keys):
        e=ref[i];fd=e["faces"][f];g=group(e);v,u=expected_face(e,f,x,y,lock,ft,st,et)
        require(len(poly.loop_indices)==4,"loop count")
        gotv=[];gotu=[]
        for j,(ev,eu) in zip(poly.loop_indices,zip(v,u)):
            av=tuple(mesh.vertices[mesh.loops[j].vertex_index].co);au=tuple(layer.data[j].uv)
            gotv.append(av);gotu.append(au);maxerr=max(maxerr,c.err(av,ev),c.err(au,eu))
        counts["faces"]+=1;counts["loops"]+=4
        if g is not None:
            counts["rotated_faces"]+=1
            if x or y:counts["combined_faces"]+=1
            if (x or y) and lock:counts["combined_uvlock_faces"]+=1
            if g[2]:counts["rescaled_faces"]+=1
            if (x or y):
                # Deliberate wrong order: state first, then element rotation.
                wrong=[]
                for p0 in c.corners(f,e["from"],e["to"]):
                    q=c.mv(a,[t-8 for t in p0]);q=[t+8 for t in q]
                    wrong.append(s.mc_to_b(el.position(el.matrix(*g),q,e["rotation"]["origin"])))
                negative["wrong_order_loops"]+=sum(c.err(p0,q)>1e-6 for p0,q in zip(v,wrong))
        if lock and (x or y):
            _,bad=expected_face(e,f,x,y,False,ft,st,et)
            negative["missing_lock_loops"]+=sum(c.err(p0,q)>1e-6 for p0,q in zip(u,bad))
        # Discrete winding and declared cullface direction: geometry only, no runtime neighbor culling.
        n=cross(sub(v[1],v[0]),sub(v[2],v[0]));length=math.sqrt(sum(t*t for t in n))
        if length<=1e-12:counts["degenerate_faces"]+=1
        else:
            n=[t/length for t in n]
            require(sum(t*q for t,q in zip(n,poly.normal))>1-1e-6,"winding mismatch")
            counts["winding_faces"]+=1
        if "cullface" in fd:
            cf=fd["cullface"];require(cf in normals,"unknown cullface")
            expected=direction(st[x,y,cf][0]@Vector(normals[cf]))
            actual=direction(c.mv(a,normals[cf]));require(actual==expected,"cullface direction")
            counts["cullface_directions"]+=1
        # Three non-edge barycentric points on each quad, tested later with two real PNG decoders.
        # No source PNG or pixels exported. The actual mesh UV and independently derived UV are retained only in temp.
        for tri,w in [((0,1,2),(.2,.3,.5)),((0,2,3),(.23,.31,.46)),((0,1,2),(.37,.41,.22))]:
            au=[sum(gotu[k][j]*t for k,t in zip(tri,w)) for j in range(2)]
            eu=[sum(u[k][j]*t for k,t in zip(tri,w)) for j in range(2)]
            samples.append((i,f,au,eu,length>1e-12))
    bpy.data.meshes.remove(mesh)
    require(maxerr<=1e-6,"combined loop mismatch "+str(p)+" "+str((x,y,lock))+" "+str(maxerr))
    return counts,negative,maxerr,samples
def main(out):
    require(blob(D/"PREFLIGHT_P04_B1_OFFICIAL.tsv")=="9b853998fab6aa25d6e625ec7ff04878124ce4f2","state reference pin")
    require(blob(D/"PREFLIGHT_P04_B3_OFFICIAL.tsv")=="61d4140642b5d0a9b9dc001636646adadf25f8c0","element reference pin")
    require(blob(D/"EXECUTION_PLAN_V1.json")=="0a6fa978c55678680e84cceeb7fc70ba18a84521","plan pin")
    ft,st=s.reference();et,err=el.load_reference(D/"PREFLIGHT_P04_B3_OFFICIAL.tsv")
    out.mkdir(parents=True,exist_ok=True)
    counts=Counter();negative=Counter();groups=Counter();combined_groups=Counter();status=Counter();tex=Counter();cache={};texcache={};maxerr=0.;ledger=hashlib.sha256();case_count=0
    with (out/"samples.jsonl").open("w") as stream:
        for p in sorted((s.ROOT/"assets/minecraft/blockstates").glob("**/*.json")):
            doc=s.read(p);defs=list(doc["variants"].values()) if "variants" in doc else [m["apply"] for m in doc["multipart"]]
            for ri,v in enumerate(defs):
                for oi,o in enumerate(v if isinstance(v,list) else [v]):
                    x,y,lock=s.group(o);groups[x,y,lock]+=1;case_count+=1;model=o["model"];pv,els=s.provider(model)
                    row=dict(path=str(p),rule=ri,option=oi,model=model,x=x,y=y,uvlock=lock,provider=str(pv) if pv else None)
                    if pv is None:
                        status["HOLD_NO_PROVIDER"]+=1;row["status"]="HOLD_NO_PROVIDER"
                    elif not any(e.get("faces") for e in els):
                        status["HOLD_NO_FACES"]+=1;row["status"]="HOLD_NO_FACES"
                    else:
                        key=(str(pv),x,y,lock)
                        if key not in cache:cache[key]=actual_model(pv,els,x,y,lock,ft,st,et)
                        q,n,e,samples=cache[key];counts.update(q);negative.update(n);maxerr=max(maxerr,e);status["PASS_BOUNDED_GEOMETRY"]+=1
                        if q["combined_faces"]:combined_groups[x,y,lock]+=1
                        row.update(status="PASS_BOUNDED_GEOMETRY",counts=dict(q),maxerr=e)
                        for i,f,au,eu,nondegenerate in samples:
                            fd=els[i]["faces"][f];tk=(model,fd["texture"])
                            if tk not in texcache:texcache[tk]=resolve_texture(*tk)
                            path,tstatus=texcache[tk]
                            if not nondegenerate:tstatus="HOLD_DEGENERATE"
                            elif "tintindex" in fd:tstatus="HOLD_TINT"
                            elif path is None:tstatus="HOLD_"+tstatus
                            elif str(path)+".mcmeta" in s.TREE:tstatus="HOLD_METADATA_OR_ANIMATION"
                            elif any(t<-1e-6 or t>1+1e-6 for t in au+eu):tstatus="HOLD_UV_OUTSIDE"
                            else:tstatus="SAMPLE"
                            tex[tstatus]+=1
                            if tstatus=="SAMPLE":
                                stream.write(canonical(dict(path=str(path),actual=au,reference=eu))+"\n")
                    ledger.update((canonical(row)+"\n").encode())
    prior=json.loads((D/"PREFLIGHT_P04_A_EVIDENCE.json").read_bytes())["summary"]["state"]["transform_groups"]
    require(dict(groups)=={(v["x"],v["y"],v["uvlock"]):v["count"] for v in prior},"group denominator")
    require(case_count==7592 and counts["faces"]==73610 and counts["loops"]==294440,"option/face denominator")
    require(sum(status.values())==7592 and sum(tex.values())==counts["faces"]*3,"disposition denominator")
    require(counts["combined_faces"]>0 and negative["wrong_order_loops"]>0,"combined negative not exercised")
    result=dict(status="BOUNDED_COMBINED_GEOMETRY",option_occurrences=case_count,unique_meshes=len(cache),option_status=dict(status),counts=dict(counts),negative_difference_loop_occurrences=dict(negative),combined_option_groups=[dict(x=x,y=y,uvlock=u,options=n) for (x,y,u),n in sorted(combined_groups.items())],max_mesh_error=maxerr,texture_probe_dispositions=dict(tex),option_ledger_sha256=ledger.hexdigest(),sample_ledger_sha256=sha((out/"samples.jsonl").read_bytes()),blender=bpy.app.version_string,limits="All declared option occurrences via deduplicated provider/state meshes; no runtime rebake or neighbor occlusion, no render PNG. Texture probes are UV interpolation, not rendered pixel accuracy.")
    (out/"geometry.json").write_text(canonical(result)+"\n")
    print("VAN001_COMBINED "+canonical(result),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);main(a.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
