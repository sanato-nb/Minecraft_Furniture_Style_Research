#!/usr/bin/env python3
"""Actual declared single-axis elements: candidate matrix versus official calculation, Blender loops."""
import argparse, hashlib, json, math, sys
from collections import Counter
from pathlib import Path
import bpy
from mathutils import Matrix,Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_math_compare as c
import van001_state_mesh as source
D=source.D
def require(ok,msg):
    if not ok:raise ValueError(msg)
def matrix(axis,angle,rescale):
    m=c.rot(axis,angle)
    if rescale:
        factors=[1/max(abs(m[i][j]) for i in range(3)) for j in range(3)]
        return [[m[i][j]*factors[j] for j in range(3)] for i in range(3)]
    return m
def position(m,p,origin):
    return [v+o for v,o in zip(c.mv(m,[v-o for v,o in zip(p,origin)]),origin)]
def load_reference(p):
    refs={};errors=[]
    for line in p.read_text().splitlines():
        q=line.split("\t")
        if q[0]!="ELEMENT":continue
        _,axis,angle,scale,origin,raw,point=q
        g=(axis,float(angle),scale=="true")
        require(g not in refs,"duplicate official matrix")
        vals=c.parse(raw);m=c.tr([vals[i:i+3] for i in range(0,9,3)])
        own=matrix(*g);err=max(c.err(c.flat(own),vals),c.err(position(own,[9/16,11/16,14/16],c.parse(origin)),c.parse(point)))
        require(err<=1e-6,"official matrix/point mismatch "+str(g)+" "+str(err))
        refs[g]=m;errors.append(err)
    require(set(refs)=={(a,d,s) for a in "xyz" for d in (-45,-22.5,0,22.5,45) for s in (False,True)},"official element matrix denominator")
    return refs,max(errors)
def actual_mesh(e,g):
    m=matrix(*g);origin=e["rotation"]["origin"];verts=[];polys=[];uvs=[];keys=[]
    for f,fd in sorted(e.get("faces",{}).items()):
        off=len(verts);rect=fd.get("uv",c.default_uv(f,e["from"],e["to"]))
        for j,p in enumerate(c.corners(f,e["from"],e["to"])):
            verts.append(source.mc_to_b(position(m,p,origin)))
            u,v=c.uv_corner(rect,fd.get("rotation",0),j);uvs.append((u,1-v))
        polys.append(tuple(range(off,off+4)));keys.append(f)
    mesh=bpy.data.meshes.new("VAN001_element_probe");mesh.from_pydata(verts,[],polys);mesh.update()
    layer=mesh.uv_layers.new(name="UVMap")
    for p in mesh.polygons:
        for j in p.loop_indices:layer.data[j].uv=uvs[j]
    return mesh,keys
def expected(e,f,official,face_table):
    # Re-read provider separately; official corner order determines vertex identity.
    fd=e["faces"][f];r=fd.get("rotation",0);lo=e["from"];hi=e["to"];origin=Vector(e["rotation"]["origin"])
    points=[];base=[]
    for j in range(4):
        p,u=face_table[f,r,j];points.append(tuple(lo[i] if t==(2,3,5)[i] else hi[i] for i,t in enumerate(p)));base.append(u)
    projected=[source.ref_projection(f,p) for p in points]
    rect=fd.get("uv",[min(p[0] for p in projected),min(p[1] for p in projected),max(p[0] for p in projected),max(p[1] for p in projected)])
    mi=[min(v[i] for v in base) for i in range(2)]
    out=[]
    for p,u in zip(points,base):
        pos=Matrix(official)@(Vector(p)-origin)+origin
        uv=((rect[0] if u[0]==mi[0] else rect[2])/16,1-(rect[1] if u[1]==mi[1] else rect[3])/16)
        out.append((source.mc_to_b(pos),uv))
    return out
def main(reference,out):
    refs,materr=load_reference(reference)
    ft,_=source.reference()
    prior=json.loads((D/"PREFLIGHT_P04_A_EVIDENCE.json").read_bytes())["summary"]["model"]["element_rotations"]
    wanted={(x["axis"],x["angle"],x["rescale"]):x["count"] for x in prior}
    counts=Counter();details=[];maxerr=0.;faces=loops=negative=0;rescaled=0
    for p in sorted((source.ROOT/"assets/minecraft/models/block").glob("**/*.json")):
        for i,e in enumerate(source.read(p).get("elements",[])):
            rot=e.get("rotation")
            if rot is None:continue
            g=(rot["axis"],rot["angle"],rot.get("rescale",False));counts[g]+=1
            ref_e=source.read(p)["elements"][i]
            m,keys=actual_mesh(e,g)
            require(len(keys)==len(m.polygons),"polygon denominator")
            err=0.;n=0;bad=0
            for poly,f in zip(m.polygons,keys):
                exp=expected(ref_e,f,refs[g],ft)
                require(len(poly.loop_indices)==len(exp)==4,"loop denominator")
                for j,(v,u) in zip(poly.loop_indices,exp):
                    actual=m.vertices[m.loops[j].vertex_index].co;uv=m.uv_layers.active.data[j].uv
                    err=max(err,c.err(actual,v),c.err(uv,u));n+=1
                if g[2]:
                    unscaled=expected(ref_e,f,refs[g[0],g[1],False],ft)
                    bad+=sum(c.err(a[0],b[0])>1e-6 for a,b in zip(exp,unscaled))
            require(err<=1e-6,"element mesh mismatch "+str(p)+" "+str(i)+" "+str(err))
            maxerr=max(maxerr,err);faces+=len(keys);loops+=n;negative+=bad;rescaled+=int(g[2])
            details.append(dict(path=str(p),element=i,axis=g[0],angle=g[1],rescale=g[2],faces=len(keys),loops=n,max_component_error=err,rescale_negative_loops=bad))
            bpy.data.meshes.remove(m)
    require(dict(counts)==wanted and len(details)==267 and rescaled==97 and len(counts)==17,"actual element denominator")
    require(negative>0,"rescale negative control not discriminated")
    result=dict(status="PASS_BOUNDED_ELEMENT_MESH",official_matrix_cases=len(refs),official_matrix_and_point_max_error=materr,actual_elements=len(details),rescale_elements=rescaled,actual_rotation_groups=len(counts),faces=faces,loops=loops,max_mesh_error=maxerr,rescale_negative_loops=negative,blender=bpy.app.version_string,official_reference_sha256=hashlib.sha256(reference.read_bytes()).hexdigest(),details=details,limits="Declared rotated elements only, no combined state transforms, no final baked winding/atlas/texel comparison or JSON codec validation.")
    out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n")
    print("VAN001_ELEMENT_MESH "+json.dumps({k:v for k,v in result.items() if k!="details"},sort_keys=True),flush=True)
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--reference",type=Path,required=True);ap.add_argument("--out",type=Path,required=True);a=ap.parse_args(sys.argv[sys.argv.index("--")+1:]);main(a.reference,a.out)
