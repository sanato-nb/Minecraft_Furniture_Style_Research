#!/usr/bin/env python3
"""Official actual texture slot resolver and colormap helper; independent original candidate comparison."""
import hashlib,json,subprocess,sys,io
from pathlib import Path
from collections import Counter
from functools import lru_cache
from PIL import Image
import van001_d1 as d
from van001_official_oracle import get
D=d.D
def check(v,m):
    if not v:raise ValueError(m)
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    check(d.T==d.tree("HEAD"),"source drift")
    check(subprocess.check_output(["git","hash-object",str(D/"SCOPE_LOCK_V1.json")],text=True).strip()=="f062658c88c404393befbe3cb7a796f6fb94a0f0","scope pin")
    s=json.loads((D/"SCOPE_LOCK_V1.json").read_bytes())["source"]
    m=json.loads(get("https://piston-meta.mojang.com/v1/packages/"+s["metadata_sha1"]+"/1.21.11.json",s["metadata_sha1"]))
    client=get(s["official_client_url"],s["official_client_sha1"],s["official_client_size"]);check(hashlib.sha256(client).hexdigest()==s["official_client_sha256"],"client")
    jar=out/"client.jar";jar.write_bytes(client);libs=[]
    for x in m["libraries"]:
        a=x.get("downloads",{}).get("artifact")
        if not a or "natives-" in x["name"]:continue
        p=out/"lib"/a["path"];p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(get(a["url"],a["sha1"],a.get("size")));libs.append(str(p))
    models=Counter()
    for p in sorted(d.ROOT.glob("blockstates/**/*.json")):
        j=d.doc(p);defs=list(j["variants"].values()) if "variants" in j else [v["apply"] for v in j["multipart"]]
        for v in defs:
            for o in v if isinstance(v,list) else [v]:models[o["model"]]+=1
    path=out/"models.txt";path.write_text("\n".join(sorted(models))+"\n")
    expected={};old={};counts=Counter()
    for model in sorted(models):
        nodes,_,_=d.chain(model);pv=next((j["elements"] for p,j in nodes if "elements" in j),None)
        if pv is None:continue
        for i,e in enumerate(pv):
            for f,fd in e.get("faces",{}).items():
                raw=fd["texture"];key=raw[1:] if raw.startswith("#") else raw;seen=set()
                val=None
                while key not in seen:
                    seen.add(key);val=next((j["textures"][key] for _,j in nodes if key in j.get("textures",{})),None)
                    if val is None or not val.startswith("#"):break
                    key=val[1:];val=None
                norm=lambda x:x if ":" in x else "minecraft:"+x
                result=norm(val) if val is not None else "UNRESOLVED"
                expected[model,i,f]=(raw,result)
                p,_,_,_=d.resolve(model,raw);old[model,i,f]=p
    cp=":".join([str(jar),*libs]);subprocess.run(["javac","-cp",cp,"-d",str(out),"scripts/vanilla_presurvey/Van001D2.java"],check=True)
    q=subprocess.run(["java","-cp",str(out)+":"+cp,"van001.Van001D2",str(path)],capture_output=True,text=True)
    print(q.stderr,flush=True)
    (out/"official.tsv").write_text(q.stdout)
    if q.returncode:print(q.stdout[-4000:],flush=True);raise SystemExit(q.returncode)
    seen=set();changes=[];color=[];color_holds=[];imgs={}
    for line in q.stdout.splitlines():
        if line.startswith("BIND\t"):
            _,model,i,f,raw,val=line.split("\t");key=(model,int(i),f)
            check(key not in seen and key in expected,"unexpected binding")
            check(expected[key]==(raw,val),"official candidate mismatch "+str((key,expected[key],raw,val)))
            seen.add(key);n=models[model];counts["face_occurrences"]+=n
            p=d.resource(val,"textures",".png") if val!="UNRESOLVED" else None
            new=p if p in d.T else None
            counts["resolved_occurrences" if new else "unresolved_occurrences"]+=n
            if old[key]!=new:changes.append(dict(model=model,element=int(i),face=f,raw=raw,old=old[key],official=val,new=new,occurrences=n))
        elif line.startswith("COLOR\t"):
            _,name,t,h,v=line.split("\t");t,h=float(t),float(h)
            if name not in imgs:
                p=str(d.ROOT/"textures/colormap"/(name+".png"));im=Image.open(io.BytesIO(d.raw(p))).convert("RGBA");check(im.size==(256,256),"colormap");imgs[name]=im
            # Temperature-scaled rainfall and indexed original pixel (not biome selection).
            x=int((1-t)*255);y=int((1-h*t)*255);R,G,B,A=imgs[name].getpixel((x,y));expected_color=(A<<24)|(R<<16)|(G<<8)|B
            check(int(v)==expected_color,"color mismatch "+str((name,t,h,v,expected_color)))
            color.append(dict(map=name,temperature=t,downfall=h,x=x,y=y,argb=int(v)))
        elif line.startswith("COLOR_HOLD\t"):color_holds.append(line.split("\t")[1])
    check(seen==set(expected) and len(seen)==19943 and counts["face_occurrences"]==73610,"binding denominator "+str((len(seen),counts)))
    check(sum(x["occurrences"] for x in changes)==6 and all(x["model"]=="minecraft:block/heavy_core" for x in changes),"unexpected change "+str(changes))
    check(counts["resolved_occurrences"]==73610 and counts["unresolved_occurrences"]==0,"remaining unresolved")
    check(len(color)==36*len(imgs) and len(imgs)>0,"color denominator")
    result=dict(status="PASS_BOUNDED_OFFICIAL_SLOT_AND_COLORMAP",client_sha256=s["official_client_sha256"],verified_libraries=len(libs),unique_bindings=len(seen),counts=dict(counts),changes=changes,color_maps=sorted(imgs),color_cases=len(color),color_holds=color_holds,official_row_sha256=hashlib.sha256(q.stdout.encode()).hexdigest(),limits="Official face parser, texture slot resolver and lookup plus original colormap helper on specified inputs. No game bake, runtime atlas packing, block-specific tint provider, biome sampling, or rendered tint.")
    (out/"summary.json").write_text(d.canon(result)+"\n");print("VAN001_D2_BINDING "+d.canon(result),flush=True)
    for x in color:print("VAN001_D2_COLOR "+d.canon(x),flush=True)
if __name__=="__main__":main(Path(sys.argv[1]).resolve())
