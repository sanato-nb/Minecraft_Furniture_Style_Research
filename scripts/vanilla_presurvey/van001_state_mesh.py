#!/usr/bin/env python3
"""Actual Blender mesh loop test: 29 representative state groups, no renders."""
import argparse, hashlib, json, subprocess, sys
from pathlib import Path
from collections import Counter
import bpy
from mathutils import Matrix, Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_math_compare as candidate
ROOT=Path("1.21.11")
D=Path("project/research_scope/vanilla/VAN001")
PIN="b2960c684f8e48ef3b413d408853cfd8a96d7746"
def require(v,m):
    if not v:raise ValueError(m)
def canon(x):return json.dumps(x,sort_keys=True,separators=(",",":"))
def pinned_tree():
    result={}
    raw=subprocess.check_output(["git","ls-tree","-rlz",PIN,"--","1.21.11/assets"])
    for line in raw.split(b"\0"):
        if line:
            meta,path=line.split(b"\t",1);mode,kind,sha,size=meta.decode().split()
            if kind=="blob":result[path.decode()]=(sha,int(size))
    return result
TREE=pinned_tree()
def read(p):
    raw=Path(p).read_bytes()
    expected=TREE[str(p)]
    sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    require((sha,len(raw))==expected,"source pin mismatch "+str(p))
    return json.loads(raw)
def path_for(name):
    ns,sep,stem=name.partition(":")
    if not sep:ns,stem="minecraft",ns
    return ROOT/"assets"/ns/"models"/(stem+".json")
def provider(name):
    p=path_for(name);seen=set()
    while str(p) in TREE:
        require(p not in seen,"cycle");seen.add(p);d=read(p)
        if "elements" in d:return p,d["elements"]
        if "parent" not in d:break
        p=path_for(d["parent"])
    return None,[]
def group(o):return (o.get("x",0),o.get("y",0),o.get("uvlock",False))
def selection():
    found={};totals=Counter()
    for p in sorted((ROOT/"assets/minecraft/blockstates").glob("**/*.json")):
        doc=read(p)
        defs=list(doc["variants"].values()) if "variants" in doc else [m["apply"] for m in doc["multipart"]]
        for ri,v in enumerate(defs):
            for oi,o in enumerate(v if isinstance(v,list) else [v]):
                g=group(o);totals[g]+=1
                if g in found:continue
                pp,els=provider(o["model"])
                if not els or any(e.get("rotation") is not None for e in els) or not any(e.get("faces") for e in els):continue
                found[g]=(p,ri,oi,o["model"],pp)
    historical=json.loads((D/"PREFLIGHT_P04_A_EVIDENCE.json").read_bytes())["summary"]["state"]["transform_groups"]
    expected={(x["x"],x["y"],x["uvlock"]):x["count"] for x in historical}
    require(dict(totals)==expected,"actual option distribution drift")
    return found,totals
def mc_to_b(v):return ((v[0]-8)/16,-(v[2]-8)/16,(v[1]-8)/16)
def reference():
    face={};state={}
    for line in (D/"PREFLIGHT_P04_B1_OFFICIAL.tsv").read_text().splitlines():
        q=line.split("\t")
        if q[0]=="FACE":
            _,f,r,j,p,u=q;face[f,int(r),int(j)]=(candidate.parse(p),candidate.parse(u))
        elif q[0]=="STATE":
            _,x,y,f,m,u=q;state[int(x),int(y),f]=(Matrix(candidate.tr([candidate.parse(m)[i:i+3] for i in range(0,9,3)])),Matrix(candidate.tr([candidate.parse(u)[i:i+3] for i in range(0,9,3)])))
    require(len(face)==len(state)==96,"reference coverage")
    return face,state
def ref_projection(f,p):
    x,y,z=p
    return {"down":(x,16-z),"up":(x,z),"north":(16-x,16-y),"south":(x,16-y),"west":(z,16-y),"east":(16-z,16-y)}[f]
def ref_expected(face_table,state_table,element,f,x,y,lock):
    lo,hi=element["from"],element["to"];fd=element["faces"][f];r=fd.get("rotation",0)
    corners=[];base=[]
    for j in range(4):
        p,u=face_table[f,r,j]
        corners.append(tuple(lo[i] if t==(2,3,5)[i] else hi[i] for i,t in enumerate(p)))
        base.append(u)
    projected=[ref_projection(f,p) for p in corners]
    rect=fd.get("uv",[min(u[0] for u in projected),min(u[1] for u in projected),max(u[0] for u in projected),max(u[1] for u in projected)])
    mini=[min(v[i] for v in base) for i in range(2)]
    a,b=state_table[x,y,f]
    result=[]
    for p,u in zip(corners,base):
        uv=Vector([(rect[0] if u[0]==mini[0] else rect[2])/16-.5,(rect[1] if u[1]==mini[1] else rect[3])/16-.5,0])
        if lock:uv=b@uv
        v=a@Vector([t-8 for t in p])+Vector((8,8,8))
        result.append((mc_to_b(v),(uv.x+.5,.5-uv.y)))
    return result
def build_mesh(els,x,y,lock):
    verts=[];polys=[];uvs=[];keys=[]
    a=candidate.state_matrix(x,y)
    for ei,e in enumerate(els):
        for f,fd in sorted(e.get("faces",{}).items()):
            base=len(verts);rect=fd.get("uv",candidate.default_uv(f,e["from"],e["to"]))
            for j,p in enumerate(candidate.corners(f,e["from"],e["to"])):
                v=candidate.mv(a,[t-8 for t in p]);verts.append(mc_to_b([t+8 for t in v]))
                u,v=candidate.uv_corner(rect,fd.get("rotation",0),j)
                if lock:
                    u,v,_=candidate.mv(candidate.locked_matrix(a,f),[u-.5,v-.5,0]);u+=.5;v+=.5
                uvs.append((u,1-v))
            polys.append(tuple(range(base,base+4)));keys.append((ei,f))
    mesh=bpy.data.meshes.new("VAN001_state_probe");mesh.from_pydata(verts,[],polys);mesh.update()
    layer=mesh.uv_layers.new(name="UVMap")
    for p in mesh.polygons:
        for j in p.loop_indices:layer.data[j].uv=uvs[j]
    return mesh,keys
def main(out):
    require(subprocess.check_output(["git","hash-object",str(D/"PREFLIGHT_P04_B1_OFFICIAL.tsv")],text=True).strip()=="9b853998fab6aa25d6e625ec7ff04878124ce4f2","official reference drift")
    math_summary=candidate.compare(D/"PREFLIGHT_P04_B1_OFFICIAL.tsv")
    ft,st=reference();found,totals=selection();details=[];face_total=loop_total=0;maxerr=0.;negative=0
    for g in sorted(totals):
        if g not in found:
            details.append(dict(x=g[0],y=g[1],uvlock=g[2],status="HOLD_NO_UNROTATED_PROVIDER"));continue
        x,y,lock=g;p,ri,oi,name,pp=found[g]
        # Reload candidate and reference source independently.
        _,els=provider(name);mesh,keys=build_mesh(els,x,y,lock)
        ref=read(pp)["elements"]
        require(len(mesh.polygons)==len(keys),"mesh polygons")
        localmax=0.;loops=0;bad=0
        for poly,(ei,f) in zip(mesh.polygons,keys):
            exp=ref_expected(ft,st,ref[ei],f,x,y,lock)
            require(len(poly.loop_indices)==4,"mesh loop count")
            for ji,(pos,uv) in zip(poly.loop_indices,exp):
                gotpos=mesh.vertices[mesh.loops[ji].vertex_index].co;gotuv=mesh.uv_layers.active.data[ji].uv
                e=max(candidate.err(gotpos,pos),candidate.err(gotuv,uv));localmax=max(localmax,e);loops+=1
            if lock and (x or y):
                wrong=ref_expected(ft,st,ref[ei],f,x,y,False)
                bad+=sum(candidate.err(a[1],b[1])>1e-6 for a,b in zip(exp,wrong))
        require(localmax<=1e-6,"mesh comparison "+str(g)+" "+str(localmax))
        face_total+=len(keys);loop_total+=loops;maxerr=max(maxerr,localmax);negative+=bad
        details.append(dict(x=x,y=y,uvlock=lock,status="PASS_BOUNDED",state=str(p),rule=ri,option=oi,model=name,provider=str(pp),faces=len(keys),loops=loops,max_component_error=localmax,missing_lock_negative_loops=bad))
        bpy.data.meshes.remove(mesh)
    require(negative>0,"missing-lock negative not distinguishable")
    result=dict(status="BOUNDED_MESH_PREFLIGHT",math=math_summary,groups=len(totals),pass_groups=sum(d["status"]=="PASS_BOUNDED" for d in details),holds=sum(d["status"].startswith("HOLD") for d in details),faces=face_total,loops=loop_total,max_component_error=maxerr,missing_lock_negative_loops=negative,blender=bpy.app.version_string,details=details,limits="One deterministic unrotated geometry representative per observed state group; no element rescale, material, full baked final order, atlas, texel or rendered PNG correctness.")
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(canon(result)+"\n")
    print("VAN001_STATE_MESH "+canon(result),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",required=True,type=Path);main(a.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
