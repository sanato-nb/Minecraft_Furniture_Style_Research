#!/usr/bin/env python3
"""P04-D1: classify unresolved original options and face occurrences, audit metadata and frame schedules."""
import argparse,hashlib,io,json,subprocess
from pathlib import Path
from collections import Counter,defaultdict
from functools import lru_cache
from PIL import Image
import PIL,png
ROOT=Path("1.21.11/assets/minecraft")
D=Path("project/research_scope/vanilla/VAN001")
PIN="b2960c684f8e48ef3b413d408853cfd8a96d7746"
def check(v,m):
    if not v:raise ValueError(m)
def canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False)
def sha(b):return hashlib.sha256(b).hexdigest()
def tree(ref):
    out={}
    for row in subprocess.check_output(["git","ls-tree","-rlz",ref,"--","1.21.11/assets"]).split(b"\0"):
        if row:
            m,p=row.split(b"\t",1);mode,k,s,n=m.decode().split()
            if k=="blob":out[p.decode()]=(s,int(n),mode)
    return out
T=tree(PIN)
@lru_cache(None)
def raw(p):
    data=Path(p).read_bytes();b,n,_=T[str(p)]
    check(len(data)==n and hashlib.sha1(b"blob "+str(n).encode()+b"\0"+data).hexdigest()==b,"original drift "+str(p))
    return data
def doc(p):return json.loads(raw(str(p)))
def resource(n,folder,ext):
    ns,sep,key=n.partition(":")
    if not sep:ns,key="minecraft",ns
    check(ns and key and all(x not in ("",".","..") for x in key.split("/")),"resource "+n)
    return "1.21.11/assets/"+ns+"/"+folder+"/"+key+ext
@lru_cache(None)
def chain(model):
    p=resource(model,"models",".json");nodes=[];seen=set()
    while p in T:
        check(p not in seen,"parent cycle "+p);seen.add(p);a=doc(p);nodes.append((p,a))
        if "parent" not in a:return nodes,"ROOT_WITHOUT_ELEMENTS",p
        p=resource(a["parent"],"models",".json")
    return nodes,("BUILTIN_PARENT" if "/models/builtin/" in p else "MISSING_PARENT_OR_MODEL"),p
@lru_cache(None)
def resolve(model,alias):
    nodes,_,_=chain(model);seen=set();trace=[]
    while alias.startswith("#"):
        if alias in seen:return None,"ALIAS_CYCLE",trace,alias
        seen.add(alias);key=alias[1:]
        found=next(((p,a["textures"][key]) for p,a in nodes if key in a.get("textures",{})),None)
        if found is None:return None,"ALIAS_MISSING",trace,alias
        p,v=found;trace.append([p,alias,v]);alias=v
    p=resource(alias,"textures",".png")
    return (p if p in T else None),("DIRECT" if p in T else "MISSING_OR_ATLAS"),trace,alias
def atlas_index():
    path=ROOT/"atlases/blocks.json";a=doc(path);m={}
    for entry in a["sources"]:
        typ=entry["type"].split(":")[-1]
        if typ=="directory":
            base=str(ROOT/"textures"/entry["source"])+"/"
            for p in sorted(T):
                if p.startswith(base) and p.endswith(".png"):
                    name="minecraft:"+entry["prefix"]+p[len(base):-4]
                    check(name not in m or m[name]==p,"atlas conflict");m[name]=p
        elif typ=="single":
            res=entry["resource"];res=res if ":" in res else "minecraft:"+res
            name=entry.get("sprite",res);name=name if ":" in name else "minecraft:"+name
            p=resource(res,"textures",".png");check(p in T,"missing atlas single")
            check(name not in m or m[name]==p,"atlas conflict");m[name]=p
        else:raise ValueError("unsupported atlas declaration "+typ)
    return m,T[str(path)][0]
def degenerate(e,f):
    # Element transform is invertible in all observed formats. Zero in a tangential axis is degenerate.
    dims=[abs(b-a) for a,b in zip(e["from"],e["to"])]
    tangential={"east":(1,2),"west":(1,2),"up":(0,2),"down":(0,2),"north":(0,1),"south":(0,1)}[f]
    return any(dims[i]<=1e-12 for i in tangential)
def alpha_info(rgba):
    a=rgba[3::4];return "OPAQUE" if min(a)==255 else "BINARY" if all(x in (0,255) for x in a) else "PARTIAL"
@lru_cache(None)
def animation(p):
    data=raw(p)
    with Image.open(io.BytesIO(data)) as img:
        im=img.convert("RGBA");w,h=im.size
    rw,rh,rows,_=png.Reader(bytes=data).asRGBA8();rows=[bytes(x) for x in rows]
    independent=b"".join(rows)
    check((rw,rh,independent)==(w,h,im.tobytes()),"PNG decoder "+p)
    meta=p+".mcmeta";m=doc(meta) if meta in T else {};a=m.get("animation")
    if a is None:
        return dict(path=p,kind="STATIC_WITH_METADATA" if m else "STATIC",dimensions=[w,h],frames=1,entries=1,total_ticks=None,interpolate=False,alpha=alpha_info(independent),metadata_keys=sorted(m),frame_digest=sha(independent))
    # Candidate crop via Pillow. Independent frame coordinates, decode row slices, playback tick lookup via interval endpoints.
    fw=a.get("width",w if "height" in a else min(w,h));fh=a.get("height",h if "width" in a else min(w,h))
    check(type(fw)==type(fh)==int and fw>0 and fh>0 and w%fw==h%fh==0,"frame dimensions")
    n=(w//fw)*(h//fh);default=a.get("frametime",1);seq=a.get("frames") or list(range(n))
    parsed=[(v["index"],v.get("time",default)) if isinstance(v,dict) else (v,default) for v in seq]
    check(type(default)==int and default>0 and all(type(i)==type(t)==int and 0<=i<n and t>0 for i,t in parsed),"frame metadata")
    # Independently derive all source frame bytes from original PNG rows.
    hashes=[];classes=Counter();pixel_count=0
    for i in range(n):
        fx=(i%(w//fw))*fw;fy=(i//(w//fw))*fh
        cand=im.crop((fx,fy,fx+fw,fy+fh)).tobytes()
        iy,ix=divmod(i,w//fw)
        ref=b"".join(rows[y][ix*fw*4:(ix+1)*fw*4] for y in range(iy*fh,(iy+1)*fh))
        check(cand==ref,"frame bytes "+p);hashes.append(sha(ref));classes[alpha_info(ref)]+=1;pixel_count+=fw*fh
    # Schedule compare expanded tick sequence to separate endpoint binary search.
    import bisect,itertools
    end=list(itertools.accumulate(t for _,t in parsed));total=end[-1]
    check(total<=1000000,"unbounded timeline")
    expanded=[i for i,t in parsed for _ in range(t)]
    for tick,v in enumerate(expanded):
        check(v==parsed[bisect.bisect_right(end,tick)][0],"tick mismatch")
    # wrap and frame-boundary fixtures, not game runtime or interpolation.
    check(expanded[total%total]==parsed[0][0],"cycle wrap")
    return dict(path=p,kind="ANIMATION",dimensions=[w,h],frame_size=[fw,fh],frames=n,entries=len(parsed),total_ticks=total,interpolate=a.get("interpolate",False),alpha=alpha_info(independent),frame_alpha_classes=dict(classes),metadata_keys=sorted(m),frame_digest=sha(canon(hashes).encode()),schedule_digest=sha(canon(expanded).encode()),frame_pixels=pixel_count,explicit_frames="frames" in a,first_index=parsed[0][0],nondefault_durations=sum(t!=default for _,t in parsed))
def main(out):
    check(T==tree("HEAD"),"source tree drift")
    check(len(T)==10308,"source denominator")
    check(subprocess.check_output(["git","hash-object",str(D/"PREFLIGHT_P04_C2_EVIDENCE.json")],text=True).strip()=="e58c559c83ff4c1feb294d0e03f64b36a6123d87","C2 pin")
    atlas,atlas_blob=atlas_index()
    holds=[];missing=[];faces=0;opts=0;known=0;why=Counter();provider_groups=Counter();tints=Counter();metadata=Counter();alpha=Counter();deg=Counter();model_hold=[];face_atlas=Counter()
    for p in sorted(ROOT.glob("models/block/**/*.json")):
        name="minecraft:"+str(p.relative_to(ROOT/"models")).removesuffix(".json")
        nodes,reason,terminal=chain(name)
        if not any("elements" in a for _,a in nodes):
            model_hold.append(dict(model=name,reason=reason,terminal=terminal,chain=[p for p,_ in nodes]))
    for p in sorted(ROOT.glob("blockstates/**/*.json")):
        a=doc(p);defs=list(a["variants"].values()) if "variants" in a else [v["apply"] for v in a["multipart"]]
        for ri,v in enumerate(defs):
            for oi,o in enumerate(v if isinstance(v,list) else [v]):
                opts+=1;name=o["model"];nodes,reason,terminal=chain(name)
                pv=next(((q,a["elements"]) for q,a in nodes if "elements" in a),None)
                ident=dict(state=str(p),rule=ri,option=oi,model=name)
                if pv is None:
                    row=dict(**ident,reason=reason,terminal=terminal,chain=[q for q,_ in nodes])
                    holds.append(row);provider_groups[reason,terminal]+=1;continue
                known+=1;q,els=pv
                for ei,e in enumerate(els):
                    for f,fd in sorted(e.get("faces",{}).items()):
                        faces+=1;tex,status,trace,target=resolve(name,fd["texture"])
                        sprite=target if ":" in target else "minecraft:"+target
                        if tex is None:
                            missing.append(dict(**ident,provider=q,element=ei,face=f,reference=fd["texture"],target=target,status=status,trace=trace,atlas_candidate=atlas.get(sprite)))
                        if tex is not None:
                            face_atlas["STATIC_ATLAS_DECLARATION_MATCH" if atlas.get(sprite)==tex else "DIRECT_NOT_IN_BLOCK_ATLAS_DECLARATION"]+=1
                            ai=animation(tex);alpha[ai["alpha"]]+=1
                        if degenerate(e,f):
                            why["DEGENERATE"]+=1;deg[name]+=1
                        elif "tintindex" in fd:
                            why["TINT"]+=1;tints[str(p),fd["tintindex"],tex or target]+=1
                        elif tex is None:why["MISSING_OR_ATLAS"]+=1
                        elif tex+".mcmeta" in T:
                            why["METADATA"]+=1;metadata[tex]+=1
                        else:why["STATIC_ELIGIBLE"]+=1
    check(opts==7592 and known==7414 and len(holds)==178 and len(model_hold)==86 and faces==73610 and len(missing)==6,"C1 denominators")
    check({k:why[k] for k in ("DEGENERATE","TINT","MISSING_OR_ATLAS","METADATA")}=={"DEGENERATE":160,"TINT":583,"MISSING_OR_ATLAS":6,"METADATA":1929},"C2 hold precedence "+str(why))
    core=[animation(str(p)) for p in sorted(ROOT.glob("textures/block/**/*.png"))]
    check(len(core)==1111,"core PNG")
    anim=[a for a in core if a["kind"]=="ANIMATION"]
    check(len(anim)==54 and sum(a["frames"] for a in core)==1651 and sum(a["entries"] for a in core)==1687,"frame denominator")
    metarows=[dict(path=p,face_occurrences=n,**{k:v for k,v in animation(p).items() if k!="path"}) for p,n in sorted(metadata.items())]
    tintrows=[dict(state=p,tintindex=i,texture=t,face_occurrences=n) for (p,i,t),n in sorted(tints.items())]
    out.mkdir(parents=True,exist_ok=True)
    def ledger(name,rows):
        data="".join(canon(x)+"\n" for x in rows).encode();(out/(name+".jsonl")).write_bytes(data)
        return dict(rows=len(rows),sha256=sha(data))
    ledgers={name:ledger(name,rows) for name,rows in [("provider_holds",holds),("model_holds",model_hold),("missing_texture",missing),("tint_groups",tintrows),("metadata_groups",metarows),("animation",anim),("degenerate_groups",[dict(model=m,faces=n) for m,n in sorted(deg.items())])]}
    summary=dict(status="PASS_BOUNDED_DISPOSITION_AND_FRAME_AUDIT",options=opts,faces=faces,known_provider_options=known,provider_hold_options=len(holds),provider_hold_models=len(model_hold),provider_groups=[dict(reason=r,terminal=t,options=n) for (r,t),n in sorted(provider_groups.items())],provider_model_names=dict(sorted(Counter(x["model"] for x in holds).items())),model_only_hold_reasons=dict(Counter(x["reason"] for x in model_hold)),missing_texture=missing,face_hold_counts=dict(why),atlas=dict(source_blob=atlas_blob,declared_sprites=len(atlas),face_bindings=dict(face_atlas),missing_sprite_resolved=sum(x["atlas_candidate"] is not None for x in missing)),tint=dict(groups=len(tintrows),state_files=len({x["state"] for x in tintrows}),indices=dict(Counter({i:sum(x["face_occurrences"] for x in tintrows if x["tintindex"]==i) for i in sorted({x["tintindex"] for x in tintrows})}))),metadata=dict(paths=len(metarows),kind_occurrences={k:sum(x["face_occurrences"] for x in metarows if x["kind"]==k) for k in sorted({x["kind"] for x in metarows})},interpolate_occurrences=sum(x["face_occurrences"] for x in metarows if x["interpolate"])),alpha_face_occurrences=dict(alpha),core_png_alpha=dict(Counter(x["alpha"] for x in core)),animation=dict(files=len(anim),source_frames=sum(x["frames"] for x in anim),playback_entries=sum(x["entries"] for x in anim),cycle_ticks=sum(x["total_ticks"] for x in anim),interpolate_files=sum(x["interpolate"] for x in anim),explicit_frame_files=sum(x["explicit_frames"] for x in anim),nondefault_duration_entries=sum(x["nondefault_durations"] for x in anim),frame_pixels=sum(x["frame_pixels"] for x in anim)),ledgers=ledgers,environment=dict(pillow=PIL.__version__,pypng=png.__version__),limits="Static source classification, two decoder/frame slices, metadata-derived schedule only. No game runtime provider/tint/atlas packing, timing interpolation or partial-alpha render approval.")
    (out/"summary.json").write_text(canon(summary)+"\n")
    print("VAN001_D1_SUMMARY "+canon(summary),flush=True)
    # Metadata only; persist exact hold IDs and group records through log as well as temporary artifact.
    for name,rows in [("PROVIDER",holds),("MODEL",model_hold),("TINT",tintrows),("META",metarows),("ANIM",anim)]:
        for row in rows:print("VAN001_D1_"+name+" "+canon(row),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);main(a.parse_args().out)
