#!/usr/bin/env python3
"""Read-only vanilla source presurvey. No research scope lock or game execution."""
import argparse, csv, hashlib, io, json, subprocess, tempfile, urllib.request, zipfile
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse
from mcfr.research_engine import inspect_asset, asset_digest
from mcfr.update_watch import MOJANG, latest_vanilla

PIN="b2960c684f8e48ef3b413d408853cfd8a96d7746"
BASE="455cfafcc398f0c4dafb6f0616433e439a9695eb"
PREFIX="1.21.11/"
OLD="research/vanilla_models/phase_1-2-G/final/"
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))
def git(*args):return subprocess.check_output(["git",*args])
def tree(pin):
    out={}
    for rec in git("ls-tree","-rlz",pin,"--",PREFIX+"assets").split(b"\0"):
        if not rec:continue
        meta,path=rec.split(b"\t",1)
        mode,typ,blob,size=meta.decode().split()
        if typ=="blob":out[path.decode().removeprefix(PREFIX)]=(blob,int(size),mode)
    return out
def kind(p):
    if not p.startswith("assets/minecraft/"):return "other_namespace_or_root"
    q=p.removeprefix("assets/minecraft/")
    if q.startswith("models/") and q.endswith(".json"):return "model_"+q.split("/")[1]
    if q.startswith("blockstates/") and q.endswith(".json"):return "blockstate"
    if q.startswith("items/") and q.endswith(".json"):return "item_definition"
    if q.startswith("textures/") and q.endswith(".png"):return "png_"+q.split("/")[1]
    if q.startswith("textures/") and q.endswith(".png.mcmeta"):return "mcmeta_"+q.split("/")[1]
    return "other_"+q.split("/")[0]
def resource(value,folder,ext):
    if not isinstance(value,str):return None
    namespace,sep,stem=value.partition(":")
    if not sep:namespace,stem="minecraft",namespace
    if not namespace or not stem or any(x in ("",".","..") for x in stem.split("/")):return None
    return f"assets/{namespace}/{folder}/{stem}{ext}"
def scan(files,read,out,label):
    rows=[]; edges=[]; docs={}; cnt=Counter(); forms=Counter(); errors=[]; fields=defaultdict(Counter); png=Counter(); support=Counter()
    def edge(src,relation,raw,dst):
        state="PRESENT" if dst in files else "UNRESOLVED"
        if isinstance(raw,str) and raw.startswith("#"):state="ALIAS_CONTEXT_REQUIRED"
        elif isinstance(raw,str) and raw.removeprefix("minecraft:").startswith("builtin/"):state="BUILTIN_CONTEXT_REQUIRED"
        edges.append(dict(source=src,relation=relation,raw=raw,target=dst,status=state))
    for p in sorted(files):
        raw=read(p); k=kind(p); cnt[k]+=1
        row=dict(path=p,kind=k,bytes=len(raw),sha256=sha(raw),git_blob=asset_digest(raw,"GIT_BLOB_SHA1"))
        try:
            if k.startswith("model_") or k in ("blockstate","item_definition") or k.startswith("mcmeta_"):
                info=inspect_asset(raw,"json"); doc=json.loads(raw);docs[p]=doc
                fields[k].update(info["top_level_keys"])
                row["format_status"]="JSON_OBJECT_READ"
            elif k.startswith("png_"):
                info=inspect_asset(raw,"texture");row.update(info);png[(k,info["width"],info["height"],raw[24],raw[25])]+=1
                row["format_status"]="PNG_HEADER_READ"
            else:row["format_status"]="INDEX_ONLY"
        except (ValueError,TypeError,KeyError,IndexError) as exc:
            row["format_status"]="PARSE_ERROR";errors.append(dict(path=p,error=str(exc)))
        support[(k,row["format_status"])]+=1;rows.append(row)
    for p,doc in docs.items():
        k=kind(p)
        if k.startswith("model_"):
            forms[(k,"elements_present" if "elements" in doc else "no_elements")]+=1
            if "parent" in doc:edge(p,"parent",doc["parent"],resource(doc["parent"],"models",".json"))
            for v in doc.get("textures",{}).values():edge(p,"texture_slot",v,None if isinstance(v,str) and v.startswith("#") else resource(v,"textures",".png"))
            for e in doc.get("elements",[]):
                for face in e.get("faces",{}).values():
                    if "texture" in face:
                        v=face["texture"];edge(p,"face_texture",v,None if isinstance(v,str) and v.startswith("#") else resource(v,"textures",".png"))
        elif k=="blockstate":
            forms[(k,"variants" if "variants" in doc else "multipart" if "multipart" in doc else "other")]+=1
            options=list(doc.get("variants",{}).values())+[x.get("apply") for x in doc.get("multipart",[])]
            for group in options:
                for option in group if isinstance(group,list) else [group]:
                    if isinstance(option,dict) and "model" in option:edge(p,"state_model",option["model"],resource(option["model"],"models",".json"))
        elif k=="item_definition":
            def walk(x):
                if isinstance(x,dict):
                    t=x.get("type")
                    if isinstance(t,str):forms[(k,t)]+=1
                    if t in ("minecraft:model","model") and isinstance(x.get("model"),str):edge(p,"item_model",x["model"],resource(x["model"],"models",".json"))
                    for v in x.values():walk(v)
                elif isinstance(x,list):
                    for v in x:walk(v)
            walk(doc)
        elif k.startswith("mcmeta_"):
            forms[(k,"animation" if "animation" in doc else "other")]+=1
            edge(p,"sidecar_png",p.removesuffix(".mcmeta"),p.removesuffix(".mcmeta"))
    graph={e["source"]:e["target"] for e in edges if e["relation"]=="parent" and e["status"]=="PRESENT"}
    cycles=set()
    for start in graph:
        seen=set();node=start
        while node in graph:
            if node in seen:cycles.add(node);break
            seen.add(node);node=graph[node]
    assert len(rows)==len(files)==len({x["path"] for x in rows})
    def ledger(name,records):
        raw="".join(canonical(x)+"\n" for x in records).encode();(out/(label+"_"+name+".jsonl")).write_bytes(raw)
        return dict(rows=len(records),sha256=sha(raw))
    return dict(counts=dict(sorted(cnt.items())),total=len(rows),parse_errors=errors,formats=[dict(kind=k,status=s,count=n) for (k,s),n in sorted(support.items())],forms=[dict(kind=k,form=s,count=n) for (k,s),n in sorted(forms.items())],top_keys={k:dict(v) for k,v in sorted(fields.items())},png_headers=[dict(kind=k,width=w,height=h,bit_depth=b,color_type=c,count=n) for (k,w,h,b,c),n in sorted(png.items())],edges=[dict(relation=k,status=s,count=n) for (k,s),n in sorted(Counter((x["relation"],x["status"]) for x in edges).items())],unresolved_targets=sorted({(x["relation"],str(x["target"])) for x in edges if x["status"]=="UNRESOLVED"}),parent_cycle_nodes=sorted(cycles),inventory=ledger("inventory",rows),references=ledger("references",edges)),{x["path"]:x["sha256"] for x in rows}
def fetch(url,limit):
    assert urlparse(url).scheme=="https" and urlparse(url).hostname in ("piston-meta.mojang.com","piston-data.mojang.com","launchermeta.mojang.com","launcher.mojang.com")
    req=urllib.request.Request(url,headers={"User-Agent":"MCFR vanilla presurvey"})
    with urllib.request.urlopen(req,timeout=60) as resp:
        data=resp.read(limit+1)
    if len(data)>limit:raise ValueError("response too large")
    return data
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    fixed=tree(PIN);base=tree(BASE);assert fixed and fixed==base,"historical assets tree differs"
    def read(p):
        raw=Path(PREFIX+p).read_bytes()
        assert (asset_digest(raw,"GIT_BLOB_SHA1"),len(raw))==fixed[p][:2] and not Path(PREFIX+p).is_symlink(),p
        return raw
    local,hashes=scan(fixed,read,out,"git")
    historical={}
    for name,pcol,hcol in [("G_FINAL_SOURCE_SHA_4669.csv","path","sha"),("G_FINAL_MCMETA_99.csv","mcmeta_path","git_sha")]:
        for row in csv.DictReader(io.StringIO(Path(OLD+name).read_text(encoding="utf-8-sig"))):
            p=row[pcol].removeprefix(PREFIX);assert p not in historical;historical[p]=(row[hcol],int(row["bytes"]))
    assert len(historical)==4768
    mismatch=[p for p,v in historical.items() if p not in fixed or fixed[p][:2]!=v]
    core={p for p in fixed if kind(p) in ("model_block","blockstate","png_block","mcmeta_block")}
    summary=dict(survey="VPS001",git_pin=PIN,base_commit=BASE,git=local,historical=dict(rows=len(historical),matched=len(historical)-len(mismatch),mismatch=mismatch,core_count=len(core),core_not_in_ledger=sorted(core-historical.keys()),ledger_not_core=sorted(historical.keys()-core)),official={"status":"NOT_CHECKED"},scope_locked=False,research_started=False,production_changed=False)
    try:
        raw=fetch(MOJANG,16*1024*1024);feed=json.loads(raw)
        latest=latest_vanilla(feed);candidates=[]
        for vid in dict.fromkeys(["1.21.11",latest["id"]]):
            v=next(x for x in feed["versions"] if x["id"]==vid)
            meta=fetch(v["url"],16*1024*1024);assert hashlib.sha1(meta).hexdigest()==v["sha1"]
            m=json.loads(meta);assert m["id"]==vid
            c=m["downloads"]["client"]
            candidates.append(dict(version=vid,type=v["type"],release_time=v["releaseTime"],metadata_sha1=v["sha1"],metadata_url=v["url"],client_sha1=c["sha1"],client_size=c["size"],client_url=c["url"]))
        summary["official"]=dict(status="METADATA_VERIFIED",feed_url=MOJANG,feed_sha256=sha(raw),latest=latest,candidates=candidates)
        c=candidates[0];jar=fetch(c["client_url"],128*1024*1024)
        assert len(jar)==c["client_size"] and hashlib.sha1(jar).hexdigest()==c["client_sha1"]
        with zipfile.ZipFile(io.BytesIO(jar)) as z:
            members=[x.filename for x in z.infolist() if not x.is_dir() and x.filename.startswith("assets/")]
            assert len(members)==len(set(members))
            official,oh=scan(set(members),z.read,out,"official_1_21_11")
        shared=set(hashes)&set(oh);changed=sorted(p for p in shared if hashes[p]!=oh[p])
        summary["official"].update(status="JAR_VERIFIED",jar_sha256=sha(jar),inventory=official,comparison=dict(shared=len(shared),identical=len(shared)-len(changed),changed=changed,git_only=sorted(set(hashes)-set(oh)),jar_only=sorted(set(oh)-set(hashes)),historical_match=sum(p in oh and hashes.get(p)==oh[p] for p in historical)))
    except Exception as exc:
        summary["official"].update(error=type(exc).__name__+": "+str(exc))
    summary["status"]="PASS_LOCAL_PRESURVEY" if not mismatch and not local["parse_errors"] else "PARTIAL"
    (out/"summary.json").write_text(canonical(summary)+"\n")
    # Compact persistent log with exhaustive counts; path-level ledger remains artifact.
    compact=json.loads(canonical(summary))
    for inv in [compact["git"],compact["official"].get("inventory",{})]:
        for key in ["png_headers","unresolved_targets"]:
            if key in inv:
                inv[key+"_count"]=len(inv[key]);inv.pop(key)
    for key in ["changed","git_only","jar_only"]:
        comp=compact["official"].get("comparison",{})
        if key in comp:comp[key+"_count"]=len(comp[key]);comp.pop(key)
    print("VPS001_SUMMARY "+canonical(compact),flush=True)
    print("VPS001_LOCAL_LEDGER "+canonical(local["inventory"]),flush=True)
    return 0 if summary["status"]=="PASS_LOCAL_PRESURVEY" else 1
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--out",type=Path,required=True);raise SystemExit(main(ap.parse_args().out))
