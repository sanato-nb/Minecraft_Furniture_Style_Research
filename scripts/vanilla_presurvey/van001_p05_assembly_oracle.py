"""Independent world-space triangle ray oracle, prior procedural fixture only.
No Blender import, no render creation. A color mismatch remains HOLD.
"""
import argparse,hashlib,io,itertools,json,math,zipfile
from collections import Counter,defaultdict
from pathlib import Path
from PIL import Image
import png
ROOT=Path("project/research_scope/vanilla/VAN001")
PRIOR=ROOT/"PREFLIGHT_P05_STAMP_REPRO_AUDIT.json"
RENDER=Path("scripts/vanilla_presurvey/van001_p05_synthetic_render.py")
OBJECTS=(("base",(-.19,.03,-.27),(1.24,.68,.24),(0,0,.17)),("upright",(-.43,.03,.14),(.22,.58,.92),(0,.18,-.11)),("angled",(.25,-.11,.15),(.78,.24,.31),(.27,-.37,.48)))
FACES=(("bottom",(3,2,1,0)),("top",(4,5,6,7)),("front",(0,1,5,4)),("right",(1,2,6,5)),("back",(2,3,7,6)),("left",(3,0,4,7)))
UV=((0,0),(1,0),(1,1),(0,1))
def req(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def git(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def norm(a):return mul(a,1/math.sqrt(dot(a,a)))
def rotate(p,a):
    x,y,z=p;rx,ry,rz=a
    y,z=y*math.cos(rx)-z*math.sin(rx),y*math.sin(rx)+z*math.cos(rx)
    x,z=x*math.cos(ry)+z*math.sin(ry),-x*math.sin(ry)+z*math.cos(ry)
    x,y=x*math.cos(rz)-y*math.sin(rz),x*math.sin(rz)+y*math.cos(rz)
    return x,y,z
CAM=norm((1,-1,1));D=mul(CAM,-1);RIGHT=norm(cross((0,0,1),CAM));UP=cross(CAM,RIGHT)
def triangles(ignore_rotation=False):
    ts=[]
    for name,loc,dim,a in OBJECTS:
        x,y,z=(v/2 for v in dim)
        vertices=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
        vertices=[add(rotate(p,(0,0,0) if ignore_rotation else a),loc) for p in vertices]
        for face,ids in FACES:
            for inds in ((0,1,2),(0,2,3)):
                A,B,C=[vertices[ids[i]] for i in inds];e1,e2=sub(B,A),sub(C,A)
                h=cross(D,e2);det=dot(e1,h)
                # front-facing triangles only; near surface of each opaque solid
                if det<=1e-12:continue
                ts.append((name,face,A,e1,e2,h,1/det,[UV[i] for i in inds]))
    return ts
def rays(ts):
    for y,x in itertools.product(range(128),repeat=2):
        origin=add(mul(CAM,5),add(mul(RIGHT,(x+.5-64)*2.5/128),mul(UP,(64-y-.5)*2.5/128)))
        hits={}
        for name,face,A,e1,e2,h,inv,uv in ts:
            s=sub(origin,A);u=dot(s,h)*inv
            if u< -1e-10 or u>1+1e-10:continue
            q=cross(s,e1);v=dot(D,q)*inv
            if v< -1e-10 or u+v>1+1e-10:continue
            t=dot(e2,q)*inv
            if t<0:continue
            uv0,uv1,uv2=uv
            U=(1-u-v)*uv0[0]+u*uv1[0]+v*uv2[0];V=(1-u-v)*uv0[1]+u*uv1[1]+v*uv2[1]
            hit=(t,name,face,U,V)
            if name not in hits or t<hits[name][0]:hits[name]=hit
        yield x,y,sorted(hits.values())
def color(x,y):return bytes((19+x*29,17+y*31,23+((x*3+y*5)%8)*27,255))
def sample(hit,mode="normal"):
    if hit is None:return bytes(4)
    _,name,face,u,v=hit
    if mode=="flip_u":u=1-u
    if mode=="swap_uv":u,v=v,u
    i=min(7,max(0,math.floor(u*8)));j=min(7,max(0,math.floor((1-v)*8)))
    return color(i,j)
def decode(raw):
    with Image.open(io.BytesIO(raw)) as im:
        req(im.mode=="RGBA","RGBA");w,h=im.size;data=im.tobytes()
    pw,ph,rows,_=png.Reader(bytes=raw).asRGBA8()
    req((w,h,data)==(pw,ph,b"".join(bytes(row) for row in rows)),"decoder mismatch")
    return w,h,data
def analyze(image):
    census=Counter();faces=defaultdict(Counter);wrong=Counter();mismatches=[];expected=bytearray()
    for x,y,hits in rays(triangles()):
        hit=hits[0] if hits else None;ex=sample(hit);expected.extend(ex)
        actual=image[4*(128*y+x):4*(128*y+x)+4]
        census["pixels"]+=1;census["hits_"+str(len(hits))]+=1
        census["alpha_mismatches"]+=actual[3]!=ex[3]
        if hit:
            t,name,face,u,v=hit;key=name+"/"+face
            margin=min(abs(u*8-round(u*8)),abs(v*8-round(v*8)))
            # diagnostic threshold selected after local discovery, NOT an acceptance tolerance.
            near=margin<.001
            census["opaque"]+=1;census["near_texel_boundary"]+=near;census["stable_pixels"]+=not near
            census["rgb_exact"]+=actual[:3]==ex[:3];census["stable_rgb_exact"]+=not near and actual[:3]==ex[:3]
            faces[key]["pixels"]+=1;faces[key]["rgb_exact"]+=actual[:3]==ex[:3]
            if len(hits)>1:
                census["occluded_pixels"]+=1;census["occluded_rgb_exact"]+=actual[:3]==ex[:3]
            if actual!=ex:mismatches.append(dict(x=x,y=y,object=name,face=face,uv=[u,v],texel_boundary_distance=margin,expected=list(ex),actual=list(actual),hits=len(hits)))
        elif actual[3]!=0:mismatches.append(dict(x=x,y=y,expected=list(ex),actual=list(actual),hits=0))
        for mode,h in (("farthest",hits[-1] if hits else None),("flip_u",hit),("swap_uv",hit)):
            wrong[mode]+=actual!=sample(h,mode)
    for x,y,hits in rays(triangles(True)):
        actual=image[4*(128*y+x):4*(128*y+x)+4];wrong["ignore_rotation"]+=actual!=sample(hits[0] if hits else None)
    return dict(census=dict(census),faces={k:dict(v) for k,v in sorted(faces.items())},mismatches=mismatches,negative_mismatch_counts=dict(wrong),expected_rgba_sha256=sha(expected))
def run(roots):
    req(git(PRIOR.read_bytes())=="90f0509bfe7c159adc1e65be73f4421476b8ab2e","prior audit pin")
    req(git(RENDER.read_bytes())=="ed5996955a9fd71fe4c861cec08ae0927db96bad","original fixture pin")
    prior=json.loads(PRIOR.read_bytes());pins=prior["local_direct_readback"];expected=pins["hashes"]["assembly"]
    req(len(roots)==4,"four archive roots")
    images=[];jobs=[];summary=None
    for root,arc in zip(roots,pins["archives"]):
        req(root.is_dir(),"extracted directory required")
        req({p.name for p in root.iterdir()}=={"environment.json","render.json","synthetic_texture.png","assembly_0.png","assembly_1.png","plane_0.png","plane_1.png"},"member set")
        env=json.loads((root/"environment.json").read_bytes());ren=json.loads((root/"render.json").read_bytes())
        # pull_request GITHUB_SHA is the test merge commit, not the checkout head.
        original_job=next(v for v in prior["ci"]["jobs"] if v["GITHUB_JOB"]==arc["job"])
        req(env["job"]==original_job and original_job["GITHUB_RUN_ID"]=="46386433252","job identity")
        jobs.append(env["job"])
        req(ren["minecraft_renders"]==0 and ren["raw_png_rewritten"] is False and all(v is False for v in ren["stamp_flags"].values()),"source provenance")
        raw=(root/"synthetic_texture.png").read_bytes();w,h,tex=decode(raw)
        req(sha(raw)==pins["source_texture_sha256"] and (w,h)==(8,8) and tex==b"".join(color(x,y) for y in range(8) for x in range(8)),"texture pin")
        for n in ("assembly_0.png","assembly_1.png"):
            raw=(root/n).read_bytes();w,h,data=decode(raw)
            req((w,h)==(128,128) and sha(raw)==expected["png"]==ren["cases"][n] and sha(data)==expected["rgba"],"prior image pin")
            if summary is None:summary=analyze(data)
            images.append(dict(job=arc["job"],file=n,png_sha256=sha(raw),rgba_sha256=sha(data)))
    c=summary["census"];m=summary["mismatches"]
    # Frozen diagnostic expectations from independent local inverse-box slab calculation.
    req(c["pixels"]==16384 and c["opaque"]==2846 and c["alpha_mismatches"]==0 and c["occluded_pixels"]==c["occluded_rgb_exact"]==1045,"geometry/occlusion expectation")
    req(c["rgb_exact"]==2845 and c["stable_pixels"]==c["stable_rgb_exact"]==2837 and len(m)==1 and (m[0]["x"],m[0]["y"],m[0]["expected"],m[0]["actual"])==(58,33,[222,110,131,255],[0,0,0,255]),"unexpected discrepancy")
    req(summary["negative_mismatch_counts"]=={"farthest":1028,"flip_u":2846,"swap_uv":2486,"ignore_rotation":2696},"negative expectations")
    print("VAN001_P05_ASSEMBLY "+json.dumps(dict(status="HOLD_ONE_RGB_EDGE_PIXEL",geometry="PASS_BOUNDED",occlusion="PASS_BOUNDED_RGB",color="HOLD",oracle=summary,images=images,unique_fixture_count=1,new_renders=0,gate="PARTIAL_READ_ONLY",limits="Same 8 pinned images are byte-identical; ray expectation computed once, verified against identical content. Near-boundary threshold post-hoc diagnostic, no mismatch waiver. RGB agreement does not identify hidden faces."),sort_keys=True,separators=(",",":")),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("roots",type=Path,nargs=4);run(p.parse_args().roots)
