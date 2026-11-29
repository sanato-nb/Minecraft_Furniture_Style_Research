#!/usr/bin/env python3
"""D2: actual mesh UV sampling for previously held static metadata and noninterpolated frames."""
import argparse,hashlib,json,math,sys,struct
from pathlib import Path
from collections import Counter
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_c2_mesh as c2
import van001_combined_mesh as b
import van001_state_mesh as s
import van001_element_mesh as el
D=s.D
def check(v,m):
    if not v:raise ValueError(m)
def main(out):
    check(b.blob(D/"PREFLIGHT_P04_D1_EVIDENCE.json")=="e4b31a8ec58a292c45474e80cb7d5e5421dfc64a","D1 pin")
    check(b.blob(D/"PREFLIGHT_P04_B1_OFFICIAL.tsv")=="9b853998fab6aa25d6e625ec7ff04878124ce4f2","B1 pin")
    check(b.blob(D/"PREFLIGHT_P04_B3_OFFICIAL.tsv")=="61d4140642b5d0a9b9dc001636646adadf25f8c0","B3 pin")
    ft,st=s.reference();et,_=el.load_reference(D/"PREFLIGHT_P04_B3_OFFICIAL.tsv")
    out.mkdir(parents=True,exist_ok=True)
    geo={};bindings={};metadata={};counts=Counter();samplehash=hashlib.sha256();paths=set();rows=0;all_options=all_faces=0
    with (out/"samples.jsonl").open("w") as stream:
        for p in sorted((s.ROOT/"assets/minecraft/blockstates").glob("**/*.json")):
            doc=s.read(p);defs=list(doc["variants"].values()) if "variants" in doc else [v["apply"] for v in doc["multipart"]]
            for ri,raw in enumerate(defs):
                for oi,o in enumerate(raw if isinstance(raw,list) else [raw]):
                    all_options+=1;model=o["model"];pv,els=s.provider(model);x,y,lock=s.group(o)
                    for i,e in enumerate(els):
                        for f,fd in sorted(e.get("faces",{}).items()):
                            all_faces+=1
                            if "tintindex" in fd:continue
                            key=(model,i,f)
                            if key not in bindings:
                                v=b.resolve_texture(model,fd["texture"]);check(v==c2.independent(model,i,f),"binding");bindings[key]=v
                            path,status=bindings[key]
                            if path is None or str(path)+".mcmeta" not in s.TREE:continue
                            key=(str(pv),i,f,x,y,lock)
                            if key not in geo:geo[key]=c2.loops(e,f,x,y,lock,ft,st,et)
                            au,eu,ok,_=geo[key]
                            if not ok:continue
                            if path not in metadata:
                                raw=c2.source_bytes(path);W,H=struct.unpack_from(">II",raw,16)
                                a=json.loads(c2.source_bytes(Path(str(path)+".mcmeta"))).get("animation")
                                if a is None:kind="STATIC_METADATA";w,h=W,H;seq=[0]
                                else:
                                    kind="ANIMATION_INTERPOLATED" if a.get("interpolate",False) else "ANIMATION_STEP"
                                    w=a.get("width",W if "height" in a else min(W,H));h=a.get("height",H if "width" in a else min(W,H))
                                    check(W%w==H%h==0,"frame shape")
                                    seq=[z["index"] if isinstance(z,dict) else z for z in a.get("frames",[]) or range(W//w*H//h)]
                                metadata[path]=(kind,w,h,seq[0])
                            kind,w,h,frame=metadata[path];counts[kind+"_FACE"]+=1
                            if kind=="ANIMATION_INTERPOLATED":continue
                            paths.add(str(path))
                            for j,(ids,weights) in enumerate(c2.POINTS):
                                a,u=c2.interp(au,ids,weights),c2.interp(eu,ids,weights);tag="ORIGINAL"
                                if c2.boundary(u,w,h)!="INTERIOR":
                                    retry=c2.retry(eu,w,h)
                                    if retry is None:counts[kind+"_HOLD_NO_CENTER"]+=1;continue
                                    ids,weights=retry;a,u=c2.interp(au,ids,weights),c2.interp(eu,ids,weights);tag="CENTER"
                                    check(c2.boundary(u,w,h)=="INTERIOR","retry")
                                counts[kind+"_"+tag]+=1
                                row=c2.canon(dict(id=[str(p),ri,oi,i,f,j],path=str(path),kind=kind,frame=frame,size=[w,h],actual=a,reference=u,tag=tag))
                                stream.write(row+"\n");samplehash.update((row+"\n").encode());rows+=1
    check((all_options,all_faces)==(7592,73610),"option denominator")
    check([counts[k+"_FACE"] for k in ("STATIC_METADATA","ANIMATION_STEP","ANIMATION_INTERPOLATED")]==[338,609,982],"D1 metadata denominator "+str(counts))
    for k in ("STATIC_METADATA","ANIMATION_STEP"):
        check(sum(counts[k+"_"+t] for t in ("ORIGINAL","CENTER","HOLD_NO_CENTER"))==3*counts[k+"_FACE"],"sample denominator")
    result=dict(status="BOUNDED_D2_MESH",counts=dict(counts),sample_rows=rows,sample_sha256=samplehash.hexdigest(),selected_textures=len(paths),blender=bpy.app.version_string)
    (out/"mesh.json").write_text(c2.canon(result)+"\n");print("VAN001_D2_MESH "+c2.canon(result),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);main(a.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
