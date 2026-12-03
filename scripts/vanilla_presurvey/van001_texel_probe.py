#!/usr/bin/env python3
"""Bounded mesh UV probe versus independently decoded actual static PNG texels."""
import argparse,hashlib,json,math,subprocess
from pathlib import Path
from collections import Counter
from PIL import Image
import PIL,png
def require(v,m):
    if not v:raise ValueError(m)
def sha(b):return hashlib.sha256(b).hexdigest()
def main(root):
    geom=json.loads((root/"geometry.json").read_bytes());raw=(root/"samples.jsonl").read_bytes()
    require(sha(raw)==geom["sample_ledger_sha256"],"sample ledger drift")
    pins={}
    for rec in subprocess.check_output(["git","ls-tree","-rlz","b2960c684f8e48ef3b413d408853cfd8a96d7746","--","1.21.11/assets"]).split(b"\0"):
        if rec:
            meta,path=rec.split(b"\t",1);_,kind,blob,size=meta.decode().split()
            if kind=="blob":pins[path.decode()]=(blob,int(size))
    cache={};cnt=Counter();digest=hashlib.sha256();neg=0
    def decode(path):
        b=Path(path).read_bytes();require((hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest(),len(b))==pins[path],"texture pin")
        with Image.open(path) as im:w,h=im.size;rgba=im.convert("RGBA").tobytes()
        rw,rh,rows,_=png.Reader(bytes=b).asRGBA8()
        other=b"".join(bytes(r) for r in rows)
        require((rw,rh,other)==(w,h,rgba),"decoder disagreement")
        return w,h,rgba,other
    for line in raw.splitlines():
        q=json.loads(line);path=q["path"]
        if path not in cache:cache[path]=decode(path)
        w,h,a,b=cache[path];u,v=q["actual"];U,V=q["reference"]
        # Blender normalized v is bottom-up. Convert to PNG top-left. No wrapping/atlas.
        ax,ay=u*w,(1-v)*h;bx,by=U*w,(1-V)*h
        if not (0<=ax<w and 0<=ay<h and 0<=bx<w and 0<=by<h):cnt["HOLD_EDGE_OR_OUTSIDE"]+=1;continue
        if min(abs(bx-round(bx)),abs(by-round(by)))<=1e-4:cnt["HOLD_TEXEL_BOUNDARY"]+=1;continue
        actual=int(ax),int(ay);expected=math.floor(bx),math.floor(by)
        require(actual==expected,"texel index mismatch "+path)
        ai=4*(actual[1]*w+actual[0]);bi=4*(expected[1]*w+expected[0]);require(a[ai:ai+4]==b[bi:bi+4],"RGBA mismatch")
        cnt["PASS_STATIC_TEXEL"]+=1
        # deliberate vertical flip control, count only discriminating interior samples
        wrong=(expected[0],h-1-expected[1]);wi=4*(wrong[1]*w+wrong[0]);neg+=int(b[wi:wi+4]!=b[bi:bi+4])
        digest.update((path+"\0"+str(expected)+"\0").encode()+b[bi:bi+4])
    require(sum(cnt.values())==geom["texture_probe_dispositions"]["SAMPLE"],"sample denominator")
    require(cnt["PASS_STATIC_TEXEL"]>0 and neg>0,"texel negative not exercised")
    result=dict(status="PASS_BOUNDED_STATIC_TEXEL",counts=dict(cnt),textures=len(cache),vertical_flip_color_differences=neg,sample_digest=digest.hexdigest(),pillow=PIL.__version__,pypng=png.__version__,limits="Actual mesh UV interpolation vs official-reference UV and two PNG decoders, static direct textures only. Not actual rendered pixels, atlas, tint, animation, or compositing.")
    (root/"texel.json").write_text(json.dumps(result,sort_keys=True,separators=(",",":"))+"\n");print("VAN001_TEXEL "+json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--root",type=Path,required=True);main(a.parse_args().root)
