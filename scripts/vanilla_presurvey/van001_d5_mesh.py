#!/usr/bin/env python3
"""D5A: replay residual sample IDs, separate source texel, tint and undefined UV cases."""
import argparse,hashlib,json,math,struct,sys
from pathlib import Path
from collections import Counter
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_c2_mesh as c2
import van001_combined_mesh as b
import van001_state_mesh as s
import van001_element_mesh as el
from van001_texture_slots import resolve_slot
D=s.D
def check(v,m):
    if not v:raise ValueError(m)
def chain(model):
    p=s.path_for(model);out=[];seen=set()
    while str(p) in s.TREE:
        check(p not in seen,"cycle");seen.add(p);a=s.read(p);out.append((str(p),a))
        if "parent" not in a:break
        p=s.path_for(a["parent"])
    return out
def choose_axis(lo,hi,n):
    # Open intersections with nearest-texel cells, with a small margin from integer boundaries.
    lo,hi=lo*n,hi*n
    if hi-lo<1e-6:
        if 0<=lo<n and abs(lo-round(lo))>1e-4:return lo/n
        return None
    candidates=[]
    for i in range(n):
        a=max(lo+1e-7,i+1e-3);z=min(hi-1e-7,i+1-1e-3)
        if a<z:candidates.append((a+z)/2/n)
    return min(candidates,key=lambda x:abs(x-(lo+hi)/2/n)) if candidates else None
def alternative(ref,w,h):
    # UV is affine across original quad; collapsed axes may have a unique interior coordinate.
    u=choose_axis(min(v[0] for v in ref),max(v[0] for v in ref),w)
    v=choose_axis(min(v[1] for v in ref),max(v[1] for v in ref),h)
    if u is None or v is None:return None
    p,q,_,r=ref
    du=[q[j]-p[j] for j in range(2)];dv=[r[j]-p[j] for j in range(2)]
    # UV transforms are rectangular, but permit a degenerate rectangle.
    target=[u-p[0],v-p[1]]
    a=sum(x*y for x,y in zip(du,du));z=sum(x*y for x,y in zip(dv,dv))
    l=sum(x*y for x,y in zip(du,target))/a if a>1e-16 else .5
    m=sum(x*y for x,y in zip(dv,target))/z if z>1e-16 else .5
    if not(-1e-7<=l<=1+1e-7 and -1e-7<=m<=1+1e-7):return None
    ids,weights=((0,1,2),(1-l,l-m,m)) if l>=m else ((0,2,3),(1-m,l,m-l))
    got=c2.interp(ref,ids,weights)
    if max(abs(got[0]-u),abs(got[1]-v))>1e-6 or c2.boundary(got,w,h)!="INTERIOR":return None
    return ids,weights
def no_center_reason(uv,w,h):
    spans=[(min(z[i] for z in uv)*n,max(z[i] for z in uv)*n) for i,n in enumerate((w,h))]
    if any(hi-lo<=1e-6 and abs(lo-round(lo))<=1e-4 for lo,hi in spans):return "COLLAPSED_ON_TEXEL_BOUNDARY"
    if any(hi-lo<=1e-6 for lo,hi in spans):return "COLLAPSED_UV_AXIS"
    return "NO_STRICT_CENTER"
def main(out):
    for name,pin in [("PREFLIGHT_P04_B1_OFFICIAL.tsv","9b853998fab6aa25d6e625ec7ff04878124ce4f2"),("PREFLIGHT_P04_B3_OFFICIAL.tsv","61d4140642b5d0a9b9dc001636646adadf25f8c0"),("PREFLIGHT_P04_D4A_EVIDENCE.json","74da2b0f6335be6f9a85e5db756b0f53c8484b32"),("PREFLIGHT_P04_D1_PROVIDER_HOLDS.jsonl","2bbea759186a1572e7f1d4fdfc92b3258d3111ef")]:
        check(b.blob(D/name)==pin,"pin "+name)
    out.mkdir(parents=True,exist_ok=True);ft,st=s.reference();et,_=el.load_reference(D/"PREFLIGHT_P04_B3_OFFICIAL.tsv")
    counts=Counter();groups=Counter();reasons=Counter();geo={};models={};dims={};rows=[];providers=[]
    for p in sorted((s.ROOT/"assets/minecraft/blockstates").glob("**/*.json")):
        j=s.read(p);defs=list(j["variants"].values()) if "variants" in j else [v["apply"] for v in j["multipart"]]
        for ri,v in enumerate(defs):
            for oi,o in enumerate(v if isinstance(v,list) else [v]):
                counts["options"]+=1;model=o["model"];pv,els=s.provider(model);x,y,lock=s.group(o)
                if model not in models:models[model]=chain(model)
                if pv is None:
                    counts["provider_hold"]+=1
                    # Item definitions are context only, never evidence of block renderer behavior.
                    ip=s.ROOT/"assets/minecraft/items"/(p.stem+".json")
                    item=s.read(ip) if str(ip) in s.TREE else None
                    def types(v):
                        if isinstance(v,dict):return ([v["type"]] if isinstance(v.get("type"),str) else [])+[t for z in v.values() for t in types(z)]
                        if isinstance(v,list):return [t for z in v for t in types(z)]
                        return []
                    it=sorted(set(types(item))) if item else []
                    status="HOLD_ITEM_SPECIAL_CONTEXT" if any(t.split(":")[-1]=="special" for t in it) else "HOLD_NO_ELEMENTS_RUNTIME_UNKNOWN"
                    providers.append(dict(state=str(p),rule=ri,option=oi,model=model,chain=[q for q,_ in models[model]],item_path=str(ip) if item else None,item_types=it,status=status))
                    continue
                for i,e in enumerate(els):
                    for f,fd in sorted(e.get("faces",{}).items()):
                        counts["faces"]+=1
                        key=(str(pv),i,f,x,y,lock)
                        if key not in geo:geo[key]=c2.loops(e,f,x,y,lock,ft,st,et)
                        au,eu,ok,_=geo[key]
                        slot=resolve_slot(models[model],fd["texture"]);check(slot is not None,"slot")
                        ns,stem=slot.split(":",1);path=s.ROOT/"assets"/ns/"textures"/(stem+".png")
                        check(str(path) in s.TREE,"path")
                        if not ok:
                            counts["degenerate_faces"]+=1
                            for k in range(3):
                                rows.append(dict(id=[str(p),ri,oi,i,f,k],model=model,provider=str(pv),texture=str(path),status="HOLD_DEGENERATE",bounds=[e["from"],e["to"]]))
                            continue
                        if path not in dims:
                            W,H=struct.unpack_from(">II",c2.source_bytes(path),16);a=None
                            if str(path)+".mcmeta" in s.TREE:a=json.loads(c2.source_bytes(Path(str(path)+".mcmeta"))).get("animation")
                            if a:
                                w=a.get("width",W if "height" in a else min(W,H));hh=a.get("height",H if "width" in a else min(W,H))
                                first=(a.get("frames") or [0])[0];idx=first["index"] if isinstance(first,dict) else first
                            else:w,hh,idx=W,H,0
                            dims[path]=(w,hh,idx)
                        w,hh,idx=dims[path];tint="tintindex" in fd
                        if not tint and str(path)+".mcmeta" in s.TREE:continue
                        if tint:counts["tint_faces"]+=1;groups[str(p),fd["tintindex"],str(path)]+=1
                        for k,(ids,weights) in enumerate(c2.POINTS):
                            a,u=c2.interp(au,ids,weights),c2.interp(eu,ids,weights)
                            tag=c2.boundary(u,w,hh)
                            if tint:
                                status="TINT_RAW_ORIGINAL"
                                if tag!="INTERIOR":
                                    retry=c2.retry(eu,w,hh) or alternative(eu,w,hh)
                                    if retry:
                                        ids,weights=retry;a,u=c2.interp(au,ids,weights),c2.interp(eu,ids,weights);status="TINT_RAW_REPLACEMENT"
                                    else:status="HOLD_TINT_RAW_BOUNDARY"
                            else:
                                if tag!="BOUNDARY" or c2.retry(eu,w,hh) is not None:continue
                                counts["no_center_samples"]+=1;reason=no_center_reason(eu,w,hh);reasons[reason]+=1
                                retry=alternative(eu,w,hh)
                                if retry:
                                    ids,weights=retry;a,u=c2.interp(au,ids,weights),c2.interp(eu,ids,weights);status="NO_CENTER_ALTERNATIVE"
                                else:status="HOLD_NO_INTERIOR_SAMPLE"
                            row=dict(id=[str(p),ri,oi,i,f,k],model=model,provider=str(pv),texture=str(path),status=status,actual=a,reference=u,uv=eu,size=[w,hh],frame=idx,tintindex=fd.get("tintindex"))
                            if not tint:row["reason"]=reason
                            rows.append(row)
    assert (counts["options"],counts["faces"],counts["provider_hold"],counts["degenerate_faces"],counts["tint_faces"],counts["no_center_samples"])==(7592,73610,178,160,583,176),counts
    old=[json.loads(l) for l in (D/"PREFLIGHT_P04_D1_PROVIDER_HOLDS.jsonl").read_text().splitlines()]
    assert {(q["state"],q["rule"],q["option"],q["model"]) for q in old}=={(q["state"],q["rule"],q["option"],q["model"]) for q in providers}
    prev=[json.loads(l) for l in (D/"PREFLIGHT_P04_D1_TINT_GROUPS.jsonl").read_text().splitlines()]
    assert dict(groups)=={(q["state"],q["tintindex"],q["texture"]):q["face_occurrences"] for q in prev}
    assert len(rows)==2405 and len({tuple(q["id"]) for q in rows})==2405
    def save(name,rows):
        raw="".join(c2.canon(q)+"\n" for q in rows).encode();(out/name).write_bytes(raw);return hashlib.sha256(raw).hexdigest()
    result=dict(status="BOUNDED_D5_MESH",counts=dict(counts),sample_dispositions=dict(Counter(q["status"] for q in rows)),no_center_reasons=dict(reasons),provider_dispositions=dict(Counter(q["status"] for q in providers)),samples_sha256=save("samples.jsonl",rows),providers_sha256=save("providers.jsonl",providers),blender=bpy.app.version_string)
    (out/"mesh.json").write_text(c2.canon(result)+"\n");print("VAN001_D5_MESH "+c2.canon(result),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);main(a.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
