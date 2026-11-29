#!/usr/bin/env python3
"""Verify retry sample index and RGBA using two independent decoders."""
import argparse,hashlib,json,math
from pathlib import Path
from collections import Counter
from PIL import Image
import png
def main(out):
    meta=json.loads((out/"mesh.json").read_bytes());raw=(out/"samples.jsonl").read_bytes()
    assert hashlib.sha256(raw).hexdigest()==meta["sample_sha256"]
    cache={};counts=Counter();ids=set();digest=hashlib.sha256()
    for line in raw.splitlines():
        q=json.loads(line);p=q["path"];key=tuple(q["id"]);assert key not in ids;ids.add(key)
        if p not in cache:
            with Image.open(p) as im:w,h=im.size;a=im.convert("RGBA").tobytes()
            rw,rh,rows,_=png.Reader(filename=p).asRGBA8();b=b"".join(bytes(x) for x in rows);assert (w,h,a)==(rw,rh,b)
            cache[p]=(w,h,a,b)
        w,h,a,b=cache[p]
        def idx(v):return math.floor(v[0]*w),math.floor((1-v[1])*h)
        actual,expected=idx(q["actual"]),idx(q["reference"])
        assert actual==expected and 0<=actual[0]<w and 0<=actual[1]<h,(key,actual,expected)
        i=4*(actual[1]*w+actual[0]);assert a[i:i+4]==b[i:i+4]
        counts[q["tag"]]+=1;digest.update(line+b"\0"+a[i:i+4])
    assert all(counts[k]==meta["probes"][k] for k in ("ORIGINAL_INTERIOR","RETRY_CENTER"))
    result=dict(status="PASS_BOUNDED_RETRY",counts=dict(counts),textures=len(cache),sample_result_sha256=digest.hexdigest())
    (out/"texel.json").write_text(json.dumps(result,sort_keys=True)+"\n");print("VAN001_C2_TEXEL "+json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);main(a.parse_args().out)
