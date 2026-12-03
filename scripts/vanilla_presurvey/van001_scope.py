#!/usr/bin/env python3
"""VAN001 scope census only. Deterministic slots, no rendering or research execution."""
import argparse, hashlib, itertools, json, re, subprocess, tempfile
from collections import Counter
from pathlib import Path
from vps001 import tree, scan, kind, canonical, asset_digest, PIN, PREFIX
DIR=Path("project/research_scope/vanilla/VAN001")
def check(v,msg):
    if not v:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def emit(out,name,rows):
    rows=list(rows)
    raw="".join(canonical(x)+"\n" for x in rows).encode()
    (out/name).write_bytes(raw)
    return {"rows":len(rows),"sha256":sha(raw)}
def opts(v):
    result=v if isinstance(v,list) else [v]
    check(bool(result) and all(isinstance(x,dict) and isinstance(x.get("model"),str) for x in result),"invalid model option")
    return result
def condition_values(when,domain):
    if not isinstance(when,dict):raise ValueError("unsupported condition")
    for key,value in when.items():
        if key in ("OR","AND"):
            check(isinstance(value,list) and bool(value),"logical condition")
            for child in value:condition_values(child,domain)
        else:
            check(isinstance(value,str) and re.fullmatch(r"[a-zA-Z0-9_]+(?:\|[a-zA-Z0-9_]+)*",value),"unsupported predicate "+repr(value))
            values=set(value.split("|"))
            if values & {"true","false"}:values|={"true","false"}
            domain.setdefault(key,set()).update(values)
def matches(when,state):
    for key,value in when.items():
        if key=="OR" and not any(matches(x,state) for x in value):return False
        if key=="AND" and not all(matches(x,state) for x in value):return False
        if key not in ("OR","AND") and state.get(key) not in value.split("|"):return False
    return True
def main(out):
    policy=json.loads((DIR/"SCOPE_CANDIDATE.json").read_bytes())
    out.mkdir(parents=True,exist_ok=True)
    files=tree(PIN);current=tree("HEAD")
    check(files==current,"source tree drift")
    def read(p):
        data=Path(PREFIX+p).read_bytes()
        check((asset_digest(data,"GIT_BLOB_SHA1"),len(data))==files[p][:2],"source changed "+p)
        return data
    with tempfile.TemporaryDirectory() as tmp:
        presurvey,_=scan(files,read,Path(tmp),"git")
        check(presurvey["inventory"]["sha256"]==policy["source"]["inventory_sha256"],"presurvey digest drift")
        inventory=[json.loads(x) for x in (Path(tmp)/"git_inventory.jsonl").read_text().splitlines()]
        ref=[json.loads(x) for x in (Path(tmp)/"git_references.jsonl").read_text().splitlines()]
    core=set(x["path"] for x in inventory if x["kind"] in policy["scope_rules"]["core"])
    context=set(files)-core
    check(len(core)==4768 and len(context)==5540,"scope denominator")
    direct_context=sorted({x["target"] for x in ref if x["source"] in core and x["target"] in context})
    # Full source classification; path/hash only, not original data.
    source=[{**{k:x[k] for k in ("path","kind","bytes","sha256","git_blob")},"disposition":"CORE" if x["path"] in core else "CONTEXT","reason":"block research family" if x["path"] in core else "source index and bounded dependency only"} for x in inventory]
    cases=[];rules=[];states=[];unsupported=[];groups=Counter()
    def slot(group,path,key,view,**kwargs):
        cid=sha(canonical([group,path,key,view]).encode())
        cases.append(dict(case_id=cid,group=group,path=path,key=key,view=view,**kwargs));groups[group]+=1
    for path in sorted(core):
        k=kind(path)
        if k=="model_block":
            for view in ("ISO_NE","ISO_SW"):slot("MODEL",path,"canonical",view)
        if k!="blockstate":continue
        doc=json.loads(read(path))
        check(("variants" in doc)!=("multipart" in doc),"unrecognized blockstate "+path)
        variants="variants" in doc
        definitions=list(doc["variants"].items()) if variants else [(x.get("when",{}),x["apply"]) for x in doc["multipart"]]
        for ri,(cond,v) in enumerate(definitions):
            for ai,option in enumerate(opts(v)):
                # Store option identifiers and hashes, not original JSON bodies.
                key=[ri,ai];rules.append(dict(path=path,rule=ri,option=ai,form="variants" if variants else "multipart",option_sha256=sha(canonical(option).encode())))
                slot("STATE_OPTION",path,key,"ISO_NE")
        if variants:
            for ri,(cond,v) in enumerate(definitions):
                states.append(dict(path=path,form="VARIANT_DECLARATION",key=ri,matched_rules=[ri],option_count=len(opts(v))))
            continue
        domain={}
        try:
            for cond,v in definitions:condition_values(cond,domain)
        except ValueError as e:
            unsupported.append(dict(path=path,reason=str(e)))
            slot("MULTIPART_UNSUPPORTED",path,"unresolved_condition_domain","ISO_NE")
            continue
        keys=sorted(domain)
        check(len(keys)<20,"condition domain too large "+path)
        n=1
        for k in keys:n*=len(domain[k])
        check(n<=16384,"condition domain cap "+path)
        for vals in itertools.product(*(sorted(domain[k]) for k in keys)):
            state=dict(zip(keys,vals))
            hit=[i for i,(cond,v) in enumerate(definitions) if matches(cond,state)]
            states.append(dict(path=path,form="MULTIPART_SYNTHETIC",key=state,matched_rules=hit,option_count=sum(len(opts(definitions[i][1])) for i in hit)))
            slot("MULTIPART_ASSEMBLY",path,state,"ISO_NE",matched_rules=hit,canonical_option_index=0)
    check(len(rules)==7592,"declared option denominator")
    check(len({x["case_id"] for x in cases})==len(cases),"case identity collision")
    check(len(source)==10308,"source denominator")
    summary=dict(id="VAN001",status="CENSUS_COMPLETE",version=policy["version"],source_pin=PIN,source=emit(out,"source_scope.jsonl",source),rules=emit(out,"declared_options.jsonl",rules),states=emit(out,"syntactic_states.jsonl",states),render=emit(out,"render_slots.jsonl",cases),core_counts=dict(Counter(kind(p) for p in core)),context_count=len(context),direct_context_paths=direct_context,state_forms=dict(Counter(x["form"] for x in states)),render_groups=dict(groups),multipart_empty_matches=sum(x["form"]=="MULTIPART_SYNTHETIC" and not x["matched_rules"] for x in states),unsupported_conditions=unsupported,real_registered_states_verified=False,render_executed=0,scope_lock_created=False)
    (out/"summary.json").write_text(canonical(summary)+"\n")
    print("VAN001_SCOPE_SUMMARY "+canonical(summary),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=Path);main(p.parse_args().out)
