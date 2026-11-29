#!/usr/bin/env python3
"""Compare raw source texels independently; never promote unresolved tint to final PASS."""
import hashlib,io,json,math,sys
from collections import Counter
from pathlib import Path
from PIL import Image
import png
import van001_d1 as d
def main(out):
    m=json.loads((out/"mesh.json").read_bytes());raw=(out/"samples.jsonl").read_bytes();assert hashlib.sha256(raw).hexdigest()==m["samples_sha256"]
    cache={};cnt=Counter();groups=Counter();hashes=hashlib.sha256();dispositions=[]
    for l in raw.splitlines():
        q=json.loads(l);tag=q["status"];p=q["texture"]
        if tag in ("TINT_RAW_ORIGINAL","TINT_RAW_REPLACEMENT","NO_CENTER_ALTERNATIVE"):
            key=(p,q["frame"],tuple(q["size"]))
            if key not in cache:
                data=d.raw(p)
                with Image.open(io.BytesIO(data)) as im:im=im.convert("RGBA");W,H=im.size
                rw,rh,rows,_=png.Reader(bytes=data).asRGBA8();rows=[bytes(r) for r in rows];assert (W,H)==(rw,rh)
                w,h=q["size"];fy,fx=divmod(q["frame"],W//w);x,y=fx*w,fy*h
                a=im.crop((x,y,x+w,y+h)).tobytes();b=b"".join(rows[j][4*x:4*(x+w)] for j in range(y,y+h));assert a==b
                cache[key]=(w,h,a,b)
            w,h,a,b=cache[key]
            def xy(uv):return math.floor(uv[0]*w),math.floor((1-uv[1])*h)
            x,y=xy(q["actual"]);assert (x,y)==xy(q["reference"]) and 0<=x<w and 0<=y<h
            i=4*(y*w+x);assert a[i:i+4]==b[i:i+4];hashes.update(l+b"\0"+a[i:i+4])
            final="PASS_BOUNDED_ALTERNATIVE" if tag=="NO_CENTER_ALTERNATIVE" else "HOLD_TINT_PROVIDER_RAW_TEXEL_PASS"
        else:final=tag
        cnt[final]+=1;groups[q["model"],final]+=1
        dispositions.append(dict(id=q["id"],model=q["model"],provider=q["provider"],texture=p,status=final,reason=q.get("reason"),tintindex=q.get("tintindex")))
    assert sum(cnt.values())==2405
    result=dict(status="PASS_BOUNDED_RESIDUAL_AUDIT",counts=dict(cnt),raw_texture_frame_count=len(cache),raw_comparison_sha256=hashes.hexdigest(),group_counts=[dict(model=m,status=s,count=n) for (m,s),n in sorted(groups.items())],limits="Raw tint texel or replacement interior only. No block-specific provider, rendered tint, runtime culling or special renderer proof. Degenerate and unresolved boundary remain HOLD.")
    (out/"dispositions.jsonl").write_text("".join(d.canon(q)+"\n" for q in dispositions))
    (out/"summary.json").write_text(d.canon(result)+"\n");print("VAN001_D5_RESIDUAL "+d.canon(result),flush=True)
    for q in dispositions:print("VAN001_D5_ROW "+d.canon(q),flush=True)
    for l in (out/"providers.jsonl").read_text().splitlines():print("VAN001_D5_PROVIDER "+l,flush=True)
if __name__=="__main__":main(Path(sys.argv[1]))
