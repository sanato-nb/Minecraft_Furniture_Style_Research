"""Independent screen-plane interpolation/visibility oracle for six pinned opaque fixtures."""
import argparse,hashlib,io,json,math,platform,subprocess,time
from pathlib import Path
from PIL import Image
import van001_render_domain as rd
from van001_model_domain import enc

S=256
INPUT="51c3a850702c5dacbbd4476a398167104fe75809d1d8b181a997d67a5ad9c321"
REPORT="646a6486ec06eeff821864f17b307f8841d35199b0d8829f1f7e3bc32f184f08"
def sha(raw):return hashlib.sha256(raw).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def prepare(previous,root):
    raw=(previous/"input_records.json").read_bytes();rep=(previous/"report.json").read_bytes()
    req(sha(raw)==INPUT and sha(rep)==REPORT,"prior artifact pin")
    records=json.loads(raw);report=json.loads(rep);req(len(records)==6 and report["ready"]==6 and report["faces"]==66,"denominator")
    for name,v in records.items():req(sha(enc(v))==report["cases"][name]["input_sha256"],"record pin "+name)
    textures={}
    for name,base in (("a",20),("b",90)):
        path="assets/fixture/textures/block/"+name+".png";im=Image.new("RGBA",(8,8));im.putdata([(base+x*12,y*19,30+x*y,255) for y in range(8) for x in range(8)])
        p=root/path;p.parent.mkdir(parents=True,exist_ok=True);im.save(p,format="PNG");textures[path]=list(im.getdata())
        for rec in records.values():
            if path in rec["materials"]:
                m=rec["materials"][path];req(sha(p.read_bytes())==m["sha256"] and sha(im.tobytes())==m["rgba_sha256"] and m["size"]==[8,8],"texture reconstruction")
    req(set(textures)=={t for rec in records.values() for t in rec["materials"]},"texture set")
    return records,textures

def expected(rec,textures,*,cutout=False):
    c=rec["camera"];center=c["center"];right=c["right"];up=c["up"];n=c["direction"];scale=c["scale"];k=S/scale
    # Separate analytic screen projection: fit affine coordinates from three
    # corners of each quad, not Blender rasterizer or generated mesh loop data.
    frames=[None]*(S*S);geom=set();ties=set();all_texels=set()
    for path, material in rec["materials"].items():
        width,height=material["size"]
        req(type(width)==type(height)==int and width>0 and height>0,"texture dimensions")
        req(len(textures[path])==width*height,"texel count")
    for idx,f in enumerate(rec["faces"]):
        v=f["vertices"];normal=cross(sub(v[1],v[0]),sub(v[3],v[0]))
        if dot(normal,n)<=1e-14:continue
        pp=[(S/2+k*dot(sub(q,center),right),S/2-k*dot(sub(q,center),up),dot(sub(q,center),n)) for q in v]
        a,b,d=pp[0],pp[1],pp[3];ex,ey=b[0]-a[0],b[1]-a[1];fx,fy=d[0]-a[0],d[1]-a[1];det=ex*fy-ey*fx
        req(abs(det)>1e-12,"front face projection")
        gx=(fy/det,-fx/det);gy=(-ey/det,ex/det);hx=math.hypot(*gx);hy=math.hypot(*gy)
        path=f["texture"];width,height=rec["materials"][path]["size"];pixels=textures[path]
        uv=f["uv"];du=sub(uv[1],uv[0]);dv=sub(uv[3],uv[0])
        gu=math.hypot(du[0]*gx[0]+dv[0]*gy[0],du[0]*gx[1]+dv[0]*gy[1])
        gv=math.hypot(du[1]*gx[0]+dv[1]*gy[0],du[1]*gx[1]+dv[1]*gy[1])
        for y in range(max(0,math.floor(min(q[1] for q in pp)-1)),min(S,math.ceil(max(q[1] for q in pp)+1))):
            for x in range(max(0,math.floor(min(q[0] for q in pp)-1)),min(S,math.ceil(max(q[0] for q in pp)+1))):
                i=y*S+x;dx=x+.5-a[0];dy=y+.5-a[1];u=dx*gx[0]+dy*gx[1];w=dx*gy[0]+dy*gy[1]
                # Exact distance to finite screen edge segments (not an arbitrary band).
                edge=False
                for j in range(4):
                    A,B=pp[j],pp[(j+1)%4];X,Y=B[0]-A[0],B[1]-A[1];L=X*X+Y*Y
                    t=max(0,min(1,((x+.5-A[0])*X+(y+.5-A[1])*Y)/L))
                    if (x+.5-A[0]-t*X)**2+(y+.5-A[1]-t*Y)**2<=1:edge=True;break
                if edge:geom.add(i)
                if not (0<=u<=1 and 0<=w<=1):continue
                z=a[2]+u*(b[2]-a[2])+w*(d[2]-a[2]);U=uv[0][0]+u*du[0]+w*dv[0];V=uv[0][1]+u*du[1]+w*dv[1]
                ix=min(width-1,max(0,math.floor(U*width)));iy=min(height-1,max(0,math.floor((1-V)*height)))
                tex=(gu>0 and abs(U-round(U*width)/width)<=gu) or (gv>0 and abs(V-round(V*height)/height)<=gv)
                color=pixels[iy*width+ix]
                if cutout:
                    req(color[3] in (0,255),"nonbinary oracle")
                    if tex:all_texels.add(i)
                    if color[3]==0:continue
                old=frames[i]
                if old is None or z>old[0]+1e-10:
                    frames[i]=(z,idx,color,tex);ties.discard(i)
                elif abs(z-old[0])<=1e-10 and color!=old[2]:ties.add(i)
    colors=[f[2] if f else (0,0,0,0) for f in frames]
    texels=(all_texels if cutout else {i for i,f in enumerate(frames) if f and f[3]})-geom
    return colors,geom,texels,ties

def main(previous,out,lock):
    start=time.monotonic()
    import probe
    lock_raw=lock.read_bytes();req(sha(lock_raw)=="fe50c306359bb3d58a3d453b7572b0c774ce4c1b46e7d31656e96ef279b07592","runtime pin")
    probe.observe(json.loads(lock_raw),"sha256:09331cb77ffc7d180e418606ae0484556d05a16202cc20f55c66fc5ce6e37fe6")
    records,textures=prepare(previous,out/"textures")
    frames=out/"frames";script=Path(__file__).with_name("van001_render_bridge_blender.py")
    subprocess.run(["xvfb-run","-a","/usr/bin/blender","--background","--factory-startup","--threads","2","--python-exit-code","1","--python",str(script),"--","--input",str(previous/"input_records.json"),"--textures",str(out/"textures"),"--out",str(frames)],check=True)
    manifest=json.loads((frames/"render.json").read_bytes())
    req((manifest["blender"],manifest["engine"],manifest["threads"],manifest["samples"],manifest["input_sha256"],manifest["minecraft_renders"])==("4.0.2","BLENDER_EEVEE",2,1,INPUT,0),"environment")
    req("llvmpipe" in manifest["device"]["renderer_get"] and manifest["device"]["device_type_get"]=="SOFTWARE","actual device")
    req(not any(manifest["stamp_flags"].values()) and manifest["raw_png_rewritten"] is False,"raw PNG")
    req(set(manifest["frames"])==set(records)|{"variant_0_negative"},"render denominator")
    results={}
    for name,row in manifest["frames"].items():
        negative=name=="variant_0_negative";rec=records["variant_0" if negative else name];c=rec["camera"]
        req(row["case_id"]==rec["case_id"] and row["negative"]==negative and row["faces"]==len(rec["faces"]) and row["loops"]==4*len(rec["faces"]) and row["materials"]==len(rec["materials"]),"frame binding")
        origin=[a+b*c["distance"] for a,b in zip(c["center"],c["direction"])]
        for j,v in enumerate((c["right"],c["up"],c["direction"],origin)):req(max(abs(row["camera_world"][i][j]-v[i]) for i in range(3))<2e-6,"camera")
        req(abs(row["scale"]-c["scale"])<1e-6 and abs(row["near"]-c["near"])<1e-6 and abs(row["far"]-c["far"])<1e-5,"camera clips")
        raw=(frames/(name+".png")).read_bytes();metrics=rd.validate_png(raw,row)
        with Image.open(io.BytesIO(raw)) as im:actual=list(im.getdata())
        want,geom,tex,ties=expected(rec,textures);boundary=geom|tex
        bad=[i for i,(a,b) in enumerate(zip(actual,want)) if a!=b];inner=[i for i in bad if i not in boundary]
        silhouette=[i for i,(a,b) in enumerate(zip(actual,want)) if a[3]!=b[3]];outside=[i for i in silhouette if i not in geom]
        result=dict(pixels=S*S,geometry_boundary=len(geom),texel_boundary=len(tex),interior=S*S-len(boundary),rgba_mismatch=len(bad),interior_mismatch=len(inner),silhouette_mismatch=len(silhouette),silhouette_outside_boundary=len(outside),depth_ties=len(ties),expected_rgba_sha256=sha(bytes(q for px in want for q in px)),actual_rgba_sha256=metrics["rgba_sha256"],png_sha256=row["png_sha256"],strict_status="PASS" if not bad and not ties else "HOLD",boundary_status="PASS_BOUNDED" if not inner and not outside and not ties else "HOLD",negative=negative,first_mismatches=[dict(x=i%S,y=i//S,expected=want[i],actual=actual[i],boundary=i in boundary) for i in bad[:20]])
        results[name]=result
    good=[v for k,v in results.items() if k!="variant_0_negative"];negative=results["variant_0_negative"]
    summary=dict(status="PASS_BOUNDED_OPAQUE_BRIDGE" if all(v["boundary_status"]=="PASS_BOUNDED" for v in good) and negative["interior_mismatch"]>0 else "HOLD",cases=results,normal=6,negative=1,normal_pixels=6*S*S,normal_interior=sum(v["interior"] for v in good),normal_mismatches=sum(v["rgba_mismatch"] for v in good),normal_interior_mismatches=sum(v["interior_mismatch"] for v in good),host_kernel=platform.release(),runtime_seconds=time.monotonic()-start,minecraft_renders=0,production_approved=False)
    (out/"summary.json").write_bytes(enc(summary));print("VAN001_P05_OPAQUE_BRIDGE "+enc(summary).decode(),flush=True)
    req(summary["status"]=="PASS_BOUNDED_OPAQUE_BRIDGE","bounded render mismatch (see summary)")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for name in ("previous","out","lock"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args();main(a.previous,a.out,a.lock)
