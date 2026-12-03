#!/usr/bin/env python3
"""Independent direct original frame and texel compare; no candidate crop reused."""
import argparse,hashlib,io,json,math
from pathlib import Path
from collections import Counter
from PIL import Image
import png
import van001_d1 as d
def main(out):
    meta=json.loads((out/"mesh.json").read_bytes());raw=(out/"samples.jsonl").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==meta["sample_sha256"]
    cache={};counts=Counter();seen=set();digest=hashlib.sha256();negative=0
    for line in raw.splitlines():
        q=json.loads(line);p=q["path"];ident=tuple(q["id"]);assert ident not in seen;seen.add(ident)
        if p not in cache:
            data=d.raw(p);side=d.doc(p+".mcmeta");anim=side.get("animation")
            with Image.open(io.BytesIO(data)) as img:im=img.convert("RGBA");W,H=im.size
            rw,rh,rr,_=png.Reader(bytes=data).asRGBA8();rr=[bytes(r) for r in rr];assert (rw,rh)==(W,H)
            if anim is None:w,h=W,H;idx=0;kind="STATIC_METADATA"
            else:
                assert not anim.get("interpolate",False)
                if "width" not in anim and "height" not in anim:w=h=min(W,H)
                else:w=anim.get("width",W);h=anim.get("height",H)
                first=(anim.get("frames") or [0])[0];idx=first["index"] if isinstance(first,dict) else first;kind="ANIMATION_STEP"
            fy,fx=divmod(idx,W//w);x,y=fx*w,fy*h
            a=im.crop((x,y,x+w,y+h)).tobytes()
            b=b"".join(rr[j][x*4:(x+w)*4] for j in range(y,y+h))
            assert a==b
            cache[p]=(w,h,idx,kind,a,b)
        w,h,idx,kind,a,b=cache[p];assert [w,h]==q["size"] and idx==q["frame"] and kind==q["kind"]
        u,v=q["actual"];U,V=q["reference"]
        actual=(int(u*w),int((1-v)*h));expected=(math.floor(U*w),math.floor((1-V)*h))
        assert actual==expected and 0<=actual[0]<w and 0<=actual[1]<h,(ident,actual,expected)
        i=4*(actual[1]*w+actual[0]);assert a[i:i+4]==b[i:i+4]
        z=4*((h-1-expected[1])*w+expected[0]);negative+=int(b[i:i+4]!=b[z:z+4])
        counts[kind+"_"+q["tag"]]+=1;digest.update(line+b"\0"+b[i:i+4])
    assert len(seen)==meta["sample_rows"] and negative>0
    for k in ("STATIC_METADATA","ANIMATION_STEP"):
        for tag in ("ORIGINAL","CENTER"):assert counts[k+"_"+tag]==meta["counts"].get(k+"_"+tag,0)
    result=dict(status="PASS_BOUNDED_FIRST_FRAME_TEXELS",counts=dict(counts),textures=len(cache),pass_samples=len(seen),flip_different_samples=negative,result_sha256=digest.hexdigest(),limits="First declared frame only; no runtime animation interpolation, texture metadata sampling effects, compositing, tint, or atlas packing.")
    (out/"texel.json").write_text(json.dumps(result,sort_keys=True)+"\n");print("VAN001_D2_TEXEL "+json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);main(a.parse_args().out)
