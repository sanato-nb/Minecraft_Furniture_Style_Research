"""Candidate frame extraction, original pinned byte verification."""
import json,hashlib,subprocess,sys
from pathlib import Path
from PIL import Image
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    tree={}
    for row in subprocess.check_output(["git","ls-tree","-rlz","b2960c684f8e48ef3b413d408853cfd8a96d7746","--","1.21.11/assets"]).split(b"\0"):
        if row:
            m,p=row.split(b"\t",1);_,k,s,n=m.decode().split()
            if k=="blob":tree[p.decode()]=(s,int(n))
    def read(p):
        raw=p.read_bytes();assert (hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),len(raw))==tree[str(p)];return raw
    root=Path("1.21.11/assets/minecraft/textures/block")
    manifest={}
    for name in ("acacia_planks","lever","cobblestone","dandelion","sea_lantern"):
        p=root/(name+".png");read(p);im=Image.open(p).convert("RGBA");w,h=im.size
        meta=Path(str(p)+".mcmeta");a=json.loads(read(meta)).get("animation") if meta.exists() else None
        if a is None:fw,fh=w,h;seq=[0]
        else:
            fw=a.get("width",w if "height" in a else min(w,h));fh=a.get("height",h if "width" in a else min(w,h));assert w%fw==h%fh==0
            seq=[v["index"] if isinstance(v,dict) else v for v in a.get("frames",[]) or range(w//fw*h//fh)]
        for ordinal in range(min(len(seq),2)):
            i=seq[ordinal];x=i%(w//fw)*fw;y=i//(w//fw)*fh
            crop=im.crop((x,y,x+fw,y+fh));path=out/(name+"_"+str(ordinal)+".png");crop.save(path)
            manifest[str(p)+"#"+str(ordinal)]={"file":str(path.resolve()),"index":i,"size":[fw,fh],"rgba_sha256":hashlib.sha256(crop.tobytes()).hexdigest()}
    (out/"frames.json").write_text(json.dumps(manifest,sort_keys=True))
if __name__=="__main__":main(Path(sys.argv[1]))
