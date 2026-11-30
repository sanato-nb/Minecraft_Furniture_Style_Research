"""Bounded follow-up: inventory-template slot context, not runtime use proof."""
import argparse,json,hashlib
from collections import Counter
from pathlib import Path
import design_contract as c
import van001_model_domain as m
D=Path("project/research_scope/vanilla/VAN001")
ROOT="assets/minecraft/models/block/custom_fence_inventory.json"
def req(v,s):c.require(v,s)
def walk(node,ptr=""):
    if isinstance(node,dict):
        for k,v in node.items():
            p=ptr+"/"+k.replace("~","~0").replace("/","~1")
            if k in ("model","base") and isinstance(v,str):yield p,v
            yield from walk(v,p)
    elif isinstance(node,list):
        for i,v in enumerate(node):yield from walk(v,ptr+"/"+str(i))
def main(artifact,out):
    raw=(artifact/"texture_trace_holds.jsonl").read_bytes()
    req(m.sha(raw)=="d72461464031df5619cf4b4365c0683f6380bd5493e79494b7e79a6dcc3fb932","trace ledger pin")
    req(m.sha((artifact/"fixture.sqlite").read_bytes())=="6c85228ddecf7dc2b3256876835792bbeb72f29e18bb854b532555482d256a36","geometry DB pin")
    rows=list(map(json.loads,raw.splitlines()));hold=[q for q in rows if q["witness"] is None]
    req(len(rows)==220 and len(hold)==40 and {q["root"] for q in hold}=={ROOT},"followup denominator")
    inventory=artifact/"evidence/p04-16d1a489644b4b1d8f308ab3bd085da9deb2197ad82ad0e69bf269833a65522c.json"
    raw=inventory.read_bytes();req(m.sha(raw)=="16d1a489644b4b1d8f308ab3bd085da9deb2197ad82ad0e69bf269833a65522c","inventory evidence pin")
    data=json.loads(raw);src={q["path"]:q for q in data};req(len(src)==10308,"source count")
    plan=(D/"EXECUTION_PLAN_V1.json").read_bytes();req(c.git_blob(plan)=="0a6fa978c55678680e84cceeb7fc70ba18a84521","plan pin")
    req(m.sha(b"".join(m.enc(q)+b"\n" for q in data))==json.loads(plan)["census"]["summary"]["locked_ledgers"]["source"]["sha256"],"source ledger")
    docs={};refs=[];counts=Counter();model_paths=[]
    for p,s in sorted(src.items()):
        if s["kind"] not in ("model_block","model_item","item_definition","blockstate"):continue
        j=json.loads(m.read(m.pin(s)));docs[p]=j;counts[s["kind"]]+=1
        if s["kind"] in ("model_block","model_item"):
            model_paths.append(p)
            if "parent" in j:refs.append((p,"/parent",m.resource(j["parent"],"models",".json")))
        else:
            for pointer,v in walk(j):
                refs.append((p,pointer,m.resource(v,"models",".json")))
    req(counts=={"model_block":2390,"model_item":1283,"item_definition":1505,"blockstate":1168},"context denominator")
    parent={p:t for p,k,t in refs if k=="/parent" and p in model_paths}
    desc=[]
    for p in model_paths:
        seen=set();v=p
        while v in parent:
            req(v not in seen,"parent cycle");seen.add(v);v=parent[v]
            if v==ROOT:desc.append(p);break
    linked=[dict(source=p,source_git_blob=src[p]["git_blob"],pointer=k,target=t) for p,k,t in refs if t==ROOT or t in desc]
    witness=[]
    for child in sorted(desc):
        nodes=[];p=child
        while p in docs and p in model_paths:
            nodes.append((p,docs[p]))
            if p not in parent:break
            p=parent[p]
        pv=next((p for p,j in nodes if "elements" in j),None)
        if pv!=ROOT:continue
        tp=m.resolve_path(nodes,"#texture")
        if tp in src:
            m.read(m.pin(src[tp]))
            witness.append(dict(child=child,child_git_blob=src[child]["git_blob"],texture=tp,texture_git_blob=src[tp]["git_blob"],context_refs=[v for v in linked if v["target"]==child and v["source"] not in model_paths]))
    root=docs[ROOT];req(len([f for e in root["elements"] for f in e["faces"].values()])==40 and all(f["texture"]=="#texture" for e in root["elements"] for f in e["faces"].values()),"root declaration")
    result=dict(status="PASS_BOUNDED_INVENTORY_CONTEXT_AUDIT",root=ROOT,root_git_blob=src[ROOT]["git_blob"],faces=40,root_declared_texture_slots=sorted(root.get("textures",{})),context_counts=dict(counts),static_reference_count=len(refs),direct_child_count=sum(t==ROOT for t in parent.values()),descendants=sorted(desc),matching_references=linked,witnesses=witness,classification="DESCENDANT_TEXTURE_WITNESSED" if witness else "SLOT_UNDECLARED_NO_RESOLVING_STATIC_DESCENDANT",uv_status="HOLD",limits="Pinned model parent and item/blockstate model/base string references only; no dynamic registry, generated assets, code or actual inventory rendering proof. No inference that the model is unused. No research queue advancement.")
    out.mkdir(parents=True,exist_ok=True);(out/"inventory_context_summary.json").write_bytes(m.enc(result));print("VAN001_INVENTORY_CONTEXT "+m.enc(result).decode(),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--artifact",type=Path,required=True);p.add_argument("--out",type=Path,required=True);a=p.parse_args();main(a.artifact,a.out)
