"""Independent raster reference: analytic affine face projection, nearest RGBA and depth."""
import hashlib,itertools,json,sys,subprocess
from pathlib import Path
import numpy as np
import png
def decode(p):
    w,h,rows,_=png.Reader(filename=str(p)).asRGBA8();return np.array([list(r) for r in rows],dtype=np.uint8).reshape(h,w,4)
def main(out):
    refs=json.loads((out/"reference.json").read_bytes());results=[];cache={}
    tree={}
    for rec in subprocess.check_output(["git","ls-tree","-rlz","b2960c684f8e48ef3b413d408853cfd8a96d7746","--","1.21.11/assets"]).split(b"\0"):
        if rec:
            m,p=rec.split(b"\t",1);_,k,s,n=m.decode().split()
            if k=="blob":tree[p.decode()]=(s,int(n))
    def pinned(p):
        raw=Path(p).read_bytes();assert (hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),len(raw))==tree[str(p)];return raw
    def texture(f):
        p=f["texture"];ordinal=f["ordinal"];key=(p,ordinal)
        if key not in cache:
            pinned(p);a=decode(p);h,w=a.shape[:2];meta=Path(p+".mcmeta")
            anim=json.loads(pinned(meta)).get("animation") if str(meta) in tree else None
            if anim is None:fw,fh=w,h;idx=0;assert ordinal==0
            else:
                if "width" not in anim and "height" not in anim:fw=fh=min(w,h)
                else:fw=anim.get("width",w);fh=anim.get("height",h)
                seq=anim.get("frames") or list(range((w//fw)*(h//fh)));idx=seq[ordinal];idx=idx["index"] if isinstance(idx,dict) else idx
            yy,xx=divmod(idx,w//fw);data=a[yy*fh:(yy+1)*fh,xx*fw:(xx+1)*fw].copy()
            assert data.shape==(fh,fw,4)
            cache[key]=(data,idx)
        a,idx=cache[key]
        assert idx==f["candidate_frame"]["index"] and hashlib.sha256(a.tobytes()).hexdigest()==f["candidate_frame"]["rgba_sha256"]
        return a
    N=256
    yy,xx=np.mgrid[0:N,0:N];px=xx+.5;py=yy+.5
    for case in refs:
        n=np.array([1,1,1] if case["view"]=="ISO_NE" else [-1,-1,1])/np.sqrt(3);right=np.cross([0,0,1],n);right=right/np.linalg.norm(right);up=np.cross(n,right)
        faces=case["faces"];points=np.array([p for f in faces for p in f["vertices"]])
        lo=np.minimum(-.5,points.min(axis=0));hi=np.maximum(.5,points.max(axis=0));target=(lo+hi)/2
        corners=np.array(list(itertools.product(*zip(lo,hi))))-target
        scale=1.125*max(1,np.ptp(corners@right),np.ptp(corners@up))
        assert abs(scale-case["actual_camera"]["scale"])<1e-6 and np.max(np.abs(target-case["actual_camera"]["target"]))<1e-6
        color=np.zeros((N,N,4),dtype=np.uint8);depth=np.full((N,N),-np.inf)
        boundary=np.zeros((N,N),bool);ties=np.zeros((N,N),bool);visible=np.zeros((N,N),bool);supported=0;partial=0
        for f in faces:
            t=texture(f);h,w=t.shape[:2];p=np.array(f["vertices"])-target
            norm=np.cross(p[1]-p[0],p[2]-p[0])
            if norm@n<=1e-10:continue
            # Binary alpha only for supported renderer; nonbinary face is explicitly HOLD.
            if np.any((t[:,:,3]!=0)&(t[:,:,3]!=255)):partial+=1;continue
            supported+=1
            screen=np.column_stack((N/2+(p@right)*N/scale,N/2-(p@up)*N/scale))
            q=screen[0];M=np.column_stack((screen[1]-q,screen[3]-q));inv=np.linalg.inv(M)
            A=inv[0,0]*(px-q[0])+inv[0,1]*(py-q[1]);B=inv[1,0]*(px-q[0])+inv[1,1]*(py-q[1])
            inside=(A>=0)&(A<=1)&(B>=0)&(B<=1)
            # One-pixel edge exclusion, using distance to actual finite projected segments.
            for i in range(4):
                v=screen[i];d=screen[(i+1)%4]-v;l2=d@d
                k=np.clip(((px-v[0])*d[0]+(py-v[1])*d[1])/l2,0,1)
                boundary|=(px-v[0]-k*d[0])**2+(py-v[1]-k*d[1])**2<=1
            uv=np.array(f["uv"]);d1=uv[1]-uv[0];d2=uv[3]-uv[0]
            U=(uv[0,0]+d1[0]*A+d2[0]*B)*w;V=(1-uv[0,1]-d1[1]*A-d2[1]*B)*h
            gu=(d1[0]*inv[0]+d2[0]*inv[1])*w;gv=(-d1[1]*inv[0]-d2[1]*inv[1])*h
            du=np.linalg.norm(gu);dv=np.linalg.norm(gv)
            if du>0:boundary|=inside&(np.abs(U-np.rint(U))<=du)
            if dv>0:boundary|=inside&(np.abs(V-np.rint(V))<=dv)
            valid=inside&(U>=0)&(U<w)&(V>=0)&(V<h)
            rgba=t[np.clip(np.floor(V).astype(int),0,h-1),np.clip(np.floor(U).astype(int),0,w-1)]
            visible|=valid
            hit=valid&(rgba[:,:,3]==255);z=p[0]@n+A*((p[1]-p[0])@n)+B*((p[3]-p[0])@n)
            same=hit&np.isfinite(depth)&(np.abs(z-depth)<=1e-7)&np.any(color!=rgba,axis=2)
            newer=hit&(z>depth+1e-7);ties[newer]=False;ties|=same
            color[newer]=rgba[newer];depth[newer]=z[newer]
        actual=decode(out/(case["id"]+".png"));assert actual.shape==color.shape
        excluded=boundary|ties;mask=~excluded
        opaque=mask&(color[:,:,3]==255);clear=mask&(color[:,:,3]==0)
        mismatch=int(np.count_nonzero(opaque&np.any(color!=actual,axis=2)));alpha_mismatch=int(np.count_nonzero(clear&(actual[:,:,3]!=0)))
        status="HOLD_PARTIAL_ALPHA" if partial else ("NEGATIVE_DETECTED" if case.get("negative") and mismatch>0 else "PASS_BOUNDED" if not case.get("negative") and mismatch==alpha_mismatch==0 and opaque.sum()>0 else "FAIL")
        results.append(dict(id=case["id"],model=case["model"],status=status,faces=len(faces),front_supported_faces=supported,partial_alpha_faces=partial,opaque_pixels=int(opaque.sum()),clear_pixels=int(clear.sum()),transparent_inside_pixels=int((clear&visible).sum()),excluded=int(excluded.sum()),depth_tie_pixels=int(ties.sum()),opaque_mismatch=mismatch,clear_alpha_mismatch=alpha_mismatch,png_sha256=case["png_sha256"],frames=sorted({(f["texture"],f["candidate_frame"]["index"]) for f in faces})))
    samples=json.loads((out/"samples.json").read_bytes());assert len(samples)==18 and len({(q["face"],q["sample"]) for q in samples})==18
    tags={}
    for q in samples:
        p=q["texture"];pinned(p);src=decode(p);h,w=src.shape[:2]
        u,v=q["actual"];U,V=q["reference"]
        a=(int(u*w),int((1-v)*h));b=(int(U*w),int((1-V)*h))
        assert a==b and 0<=a[0]<w and 0<=a[1]<h
        # candidate extracted frame decoded separately, compare actual source texel.
        cand=decode(out/"heavy_core_0.png");assert np.array_equal(cand[a[1],a[0]],src[b[1],b[0]])
        tags[q["tag"]]=tags.get(q["tag"],0)+1
    result=dict(status="BOUNDED_D3",cases=results,samples=dict(pass_count=len(samples),tags=tags),limits="Heavy core only, two ISO views; actual flipped UV negative. Independent original texture and official binding, no runtime atlas, game bake or neighbor culling.")
    (out/"summary.json").write_text(json.dumps(result,sort_keys=True)+"\n");print("VAN001_D3_PIXELS "+json.dumps(result,sort_keys=True),flush=True)
    assert [x["status"] for x in results]==["PASS_BOUNDED","PASS_BOUNDED","NEGATIVE_DETECTED"]
    assert any(x["status"]=="NEGATIVE_DETECTED" for x in results)
if __name__=="__main__":main(Path(sys.argv[1]))
