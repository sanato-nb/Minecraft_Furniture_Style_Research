#!/usr/bin/env python3
"""Planning census only: enumerate declared and candidate applied subunits; no research verdicts."""
import argparse, hashlib, json, struct, tempfile, subprocess
from collections import Counter
from pathlib import Path
from van001_scope import main as scope_census, emit, opts, check
from vps001 import tree, kind, canonical, asset_digest, scan, resource, PIN, PREFIX
DIR=Path("project/research_scope/vanilla/VAN001")
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(p):return [json.loads(x) for x in p.read_text().splitlines()]
def main(out):
    lock=json.loads((DIR/"SCOPE_LOCK_V1.json").read_bytes())
    out.mkdir(parents=True,exist_ok=True)
    for p in lock["source_pins"]:
        check(subprocess.check_output(["git","hash-object",p["path"]],text=True).strip()==p["git_blob"],"pin drift "+p["path"])
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);scope_census(tmp)
        summary=json.loads((tmp/"summary.json").read_bytes())
        for key in ("source","rules","states","render"):
            check(summary[key]==lock["census"]["summary"][key],"locked ledger drift "+key)
        source=rows(tmp/"source_scope.jsonl");rules=rows(tmp/"declared_options.jsonl")
        states=rows(tmp/"syntactic_states.jsonl");slots=rows(tmp/"render_slots.jsonl")
    files=tree(PIN)
    def read(p):
        b=Path(PREFIX+p).read_bytes()
        check((asset_digest(b,"GIT_BLOB_SHA1"),len(b))==files[p][:2],"body drift "+p)
        return b
    core=[x["path"] for x in source if x["disposition"]=="CORE"]
    models={p:json.loads(read(p)) for p in core if kind(p)=="model_block"}
    definitions={p:json.loads(read(p)) for p in core if kind(p)=="blockstate"}
    direct=[];model_units=[];cnt=Counter()
    def provider(p):
        seen=set();path=p
        while path in files:
            if path in seen:return None,"CYCLE"
            seen.add(path)
            doc=models[path] if path in models else json.loads(read(path))
            if "elements" in doc:return path,"DECLARED_PROVIDER"
            if "parent" not in doc:return None,"NO_DECLARED_ELEMENTS"
            path=resource(doc["parent"],"models",".json")
        return None,"BUILTIN_OR_UNRESOLVED_PARENT"
    def dims(p):
        doc=models[p] if p in models else json.loads(read(p))
        el=doc.get("elements",[])
        return len(el),sum(len(e.get("faces",{})) for e in el),sum("uv" in f for e in el for f in e.get("faces",{}).values())
    def geometry(p):
        pv,status=provider(p)
        e,f,u=dims(pv) if pv else (0,0,0)
        return dict(model=p,provider=pv,status=status,elements=e,faces=f,explicit_uv=u,implicit_uv=f-u)
    geom={p:geometry(p) for p in models}
    for p in sorted(models):
        for ei,e in enumerate(models[p].get("elements",[])):
            direct.append(dict(path=p,element=ei,kind="ELEMENT"))
            for face,f in sorted(e.get("faces",{}).items()):
                direct.append(dict(path=p,element=ei,face=face,kind="FACE",uv="EXPLICIT" if "uv" in f else "IMPLICIT"))
        model_units.append(dict(path=p,**geom[p]))
    def option(path,ri,ai):
        doc=definitions[path]
        defs=list(doc["variants"].values()) if "variants" in doc else [x["apply"] for x in doc["multipart"]]
        return opts(defs[ri])[ai]
    def option_geom(path,ri,ai):
        o=option(path,ri,ai);p=resource(o["model"],"models",".json")
        return geom.get(p) or geometry(p)
    applied=[]
    for x in rules:
        applied.append(dict(path=x["path"],rule=x["rule"],option=x["option"],**option_geom(x["path"],x["rule"],x["option"])))
    # All declared options for matched rules, not all random combinations.
    apps=[]
    for x in states:
        for ri in x["matched_rules"]:
            doc=definitions[x["path"]];defs=list(doc["variants"].values()) if "variants" in doc else [m["apply"] for m in doc["multipart"]]
            for ai,_ in enumerate(opts(defs[ri])):
                apps.append(dict(path=x["path"],state=x["key"],rule=ri,option=ai,**option_geom(x["path"],ri,ai)))
    render=[]
    for x in slots:
        if x["group"]=="MODEL":gs=[geom[x["path"]]]
        elif x["group"]=="STATE_OPTION":gs=[option_geom(x["path"],*x["key"])]
        elif x["group"]=="MULTIPART_ASSEMBLY":gs=[option_geom(x["path"],i,0) for i in x["matched_rules"]]
        else:gs=[]
        render.append(dict(case_id=x["case_id"],group=x["group"],instances=len(gs),elements=sum(g["elements"] for g in gs),faces=sum(g["faces"] for g in gs),unresolved_instances=sum(g["provider"] is None for g in gs)))
    textures=[]
    for p in sorted([p for p in core if kind(p)=="png_block"]):
        b=read(p);w,h=struct.unpack_from(">II",b,16);meta=p+".mcmeta";a=json.loads(read(meta)).get("animation") if meta in files else None
        row=dict(path=p,width=w,height=h,pixels=w*h,animation_declared=a is not None,status="CANDIDATE_STATIC",source_frames=1,playback_entries=1)
        if a is not None:
            fw=a.get("width",w if "height" in a else min(w,h));fh=a.get("height",h if "width" in a else min(w,h))
            if not isinstance(fw,int) or not isinstance(fh,int) or min(fw,fh)<=0 or w%fw or h%fh:
                row.update(status="FRAME_GEOMETRY_UNRESOLVED",source_frames=None,playback_entries=None)
            else:
                n=(w//fw)*(h//fh);frames=a.get("frames");seq=frames if frames else list(range(n))
                valid=all(isinstance((v.get("index") if isinstance(v,dict) else v),int) and 0<=(v.get("index") if isinstance(v,dict) else v)<n for v in seq)
                row.update(status="CANDIDATE_ANIMATION" if valid else "FRAME_INDEX_UNRESOLVED",frame_width=fw,frame_height=fh,source_frames=n,playback_entries=len(seq))
        textures.append(row)
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);prior,_=scan(files,read,tmp,"git")
        refs=[x for x in rows(tmp/"git_references.jsonl") if x["source"] in set(core)]
    # Stable batch IDs, each unit assigned once per lane, no execution.
    lanes={"SOURCE":([x["path"] for x in source],256),"MODEL":(sorted(models),64),"TEXTURE":(sorted(p for p in core if kind(p) in ("png_block","mcmeta_block")),64),"STATE":(sorted(definitions),64),"RENDER":([x["case_id"] for x in slots],128),"SEMANTIC":(sorted(models),64)}
    batches=[]
    for lane,(ids,size) in lanes.items():
        for start in range(0,len(ids),size):
            batch=ids[start:start+size]
            batches.append(dict(lane=lane,batch_id=f"{lane}-{start//size+1:04d}",start=start,count=len(batch),unit_ids_sha256=sha(canonical(batch).encode())))
    def sums(xs):return {k:sum(x[k] for x in xs) for k in ("elements","faces","explicit_uv","implicit_uv")}
    result=dict(id="VAN001",status="PLAN_CENSUS_ONLY",scope_lock_blob=subprocess.check_output(["git","hash-object",str(DIR/"SCOPE_LOCK_V1.json")],text=True).strip(),locked_ledgers={k:summary[k] for k in ("source","rules","states","render")},declared=dict(Counter(x["kind"] for x in direct)),declared_uv=dict(Counter(x["uv"] for x in direct if x["kind"]=="FACE")),model_candidate=sums(model_units),model_provider_status=dict(Counter(x["status"] for x in model_units)),option_candidate=sums(applied),option_provider_status=dict(Counter(x["status"] for x in applied)),state_applications=len(apps),state_candidate=sums(apps),render_candidate={k:sum(x[k] for x in render) for k in ("instances","elements","faces","unresolved_instances")},render_zero_candidate_faces=sum(x["faces"]==0 for x in render),texture=dict(files=len(textures),pixels=sum(x["pixels"] for x in textures),source_frames=sum(x["source_frames"] or 0 for x in textures),playback_entries=sum(x["playback_entries"] or 0 for x in textures),statuses=dict(Counter(x["status"] for x in textures))),core_reference_counts=dict(Counter(x["status"] for x in refs)),core_reference_rows=len(refs),batch_counts=dict(Counter(x["lane"] for x in batches)),ledgers={})
    for name,data in [("declared_units",direct),("model_candidates",model_units),("option_candidates",applied),("state_applications",apps),("render_candidates",render),("texture_candidates",textures),("core_references",refs),("batch_queue",batches)]:
        result["ledgers"][name]=emit(out,name+".jsonl",data)
    (out/"summary.json").write_text(canonical(result)+"\n")
    print("VAN001_PLAN_SUMMARY "+canonical(result),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=Path);main(p.parse_args().out)
