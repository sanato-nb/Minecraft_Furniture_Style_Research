"""Read-only old/new fixture comparison plus independently reconstructed source evidence."""
import argparse,hashlib,json,sqlite3
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
import design_contract as c
import van001_model_domain as m
from van001_texture_trace import self_test
D=Path("project/research_scope/vanilla/VAN001")
def req(v,s):c.require(v,s)
def read_db(p):
    db=sqlite3.connect("file:"+str(p.resolve())+"?mode=ro",uri=True);db.row_factory=sqlite3.Row
    req(db.execute("PRAGMA integrity_check").fetchone()[0]=="ok" and not db.execute("PRAGMA foreign_key_check").fetchall(),"DB integrity")
    return db
def rows(db,where=""):
    return [dict(x) for x in db.execute("""SELECT root.asset_path root, f.texture_raw raw, o.asset_path provider, o.json_pointer pointer, b.object_id binding, b.snapshot_id snapshot, b.resolution,b.uv_status,b.texture_id
    FROM face_binding b JOIN model_face f ON f.snapshot_id=b.snapshot_id AND f.object_id=b.face_id
    JOIN research_object o ON o.snapshot_id=b.snapshot_id AND o.object_id=b.face_id
    JOIN research_object root ON root.snapshot_id=b.snapshot_id AND root.object_id='model' """+where)]
def main(old,new,inventory,out):
    req(m.sha(old.read_bytes())=="f3c17a6dd876424db0230681d44a9e2fd1bc56860af64a320b74cb7f14f6e4e6","historical DB pin")
    plan=json.loads((D/"EXECUTION_PLAN_V1.json").read_bytes())
    req(c.git_blob((D/"EXECUTION_PLAN_V1.json").read_bytes())=="0a6fa978c55678680e84cceeb7fc70ba18a84521","plan pin")
    raw=inventory.read_bytes();meta=plan["census"]["summary"]["locked_ledgers"]["source"]
    req(m.sha(raw)==meta["sha256"],"source ledger pin")
    src={q["path"]:q for q in map(json.loads,raw.splitlines())};req(len(src)==10308,"source count")
    @lru_cache(None)
    def doc(p):return json.loads(m.read(m.pin(src[p])))
    @lru_cache(None)
    def graph(p):
        nodes=[];seen=set()
        while p in src:
            req(p not in seen,"parent cycle");seen.add(p);j=doc(p);nodes.append((p,j))
            if "parent" not in j:break
            p=m.resource(j["parent"],"models",".json")
        return nodes
    def independently(nodes,raw):
        # Merge ancestor-first, unlike the writer's leaf-first lookup.
        table={}
        for path,j in reversed(nodes):
            table.update({k:(path,v) for k,v in j.get("textures",{}).items()})
        key=raw.removeprefix("#");hops=[];seen=set()
        while key in table and key not in seen:
            seen.add(key);p,v=table[key];hops.append(dict(slot=key,source_path=p,value=v))
            if not isinstance(v,str) or not v:return "INVALID_SLOT_VALUE",key,None,hops
            if not v.startswith("#"):
                rid=v if ":" in v else "minecraft:"+v;target=m.resource(rid,"textures",".png")
                return ("PNG_PRESENT" if target in src else "PNG_PATH_ABSENT"),rid,target,hops
            key=v[1:]
        return ("ALIAS_CYCLE" if key in seen else "SLOT_UNDECLARED"),key,None,hops
    prior=read_db(old);current=read_db(new)
    key=lambda q:(q["root"],q["provider"],q["pointer"])
    before={key(q):q for q in rows(prior)};after={key(q):q for q in rows(current)}
    req(len(before)==len(after)==630 and set(before)==set(after),"face identity")
    holds=[q for q in before.values() if q["uv_status"]=="HOLD"];req(len(holds)==220,"hold denominator")
    # Read only frozen state declarations as contextual evidence of an actual model reference.
    state_refs=defaultdict(list)
    for p in sorted(k for k,v in src.items() if v["kind"]=="blockstate"):
        j=doc(p);defs=list(j["variants"].values()) if "variants" in j else [x["apply"] for x in j["multipart"]]
        for ri,v in enumerate(defs):
            for oi,o in enumerate(v if isinstance(v,list) else [v]):
                state_refs[m.resource(o["model"],"models",".json")].append((p,ri,oi))
    req(sum(map(len,state_refs.values()))==7592,"state option denominator")
    descendants=defaultdict(list)
    roots={q["root"] for q in holds}
    for child in sorted(state_refs):
        nodes=graph(child);chain=[p for p,_ in nodes]
        pv=next((p for p,j in nodes if "elements" in j),None)
        for root in roots.intersection(chain[1:]):
            descendants[root].append((child,nodes,pv))
    result=[];counts=Counter();all_reasons=Counter()
    for k,q in sorted(before.items()):
        a=after[k];nodes=graph(q["root"]);reason,terminal,target,hops=independently(nodes,q["raw"])
        edge=current.execute("SELECT * FROM reference_edge WHERE snapshot_id=? AND edge_id=?",(a["snapshot"],a["binding"]+":texture")).fetchone()
        req(edge is not None,"missing trace edge")
        t=json.loads(edge["detail"]);req((t["reason"],t["terminal"],t["target_path"],t["hops"])==(reason,terminal,target,hops),"independent trace mismatch")
        req(edge["resolution"]==a["resolution"] and edge["declared_reference"]==q["raw"] and edge["from_object_id"]==a["binding"],"edge identity")
        req(q["uv_status"]==a["uv_status"] and q["texture_id"]==a["texture_id"],"unexpected verdict promotion or binding change")
        all_reasons[reason]+=1
        if q["uv_status"]!="HOLD":continue
        witness=None
        for child,child_nodes,pv in descendants[q["root"]]:
            if pv!=q["provider"]:continue
            cr,ct,cp,ch=independently(child_nodes,q["raw"])
            if cr!="PNG_PRESENT":continue
            state,ri,oi=state_refs[child][0]
            witness=dict(child_model=child,child_git_blob=src[child]["git_blob"],provider=pv,texture_path=cp,texture_git_blob=src[cp]["git_blob"],state_path=state,state_git_blob=src[state]["git_blob"],rule=ri,option=oi,trace=ch)
            break
        classification="CONTEXT_DEPENDENT_SLOT_WITNESSED" if reason=="SLOT_UNDECLARED" and witness else reason
        counts[classification]+=1
        result.append(dict(root=q["root"],root_git_blob=src[q["root"]]["git_blob"],provider=q["provider"],provider_git_blob=src[q["provider"]]["git_blob"],pointer=q["pointer"],raw=q["raw"],trace=t,classification=classification,direct_state_options=len(state_refs[q["root"]]),descendant_state_models=len(descendants[q["root"]]),witness=witness,uv_status="HOLD"))
    req(len(result)==220 and sum(counts.values())==220,"classification count")
    raw=b"".join(m.enc(v)+b"\n" for v in result);out.mkdir(parents=True,exist_ok=True)
    (out/"texture_trace_holds.jsonl").write_bytes(raw)
    summary=dict(status="PASS_BOUNDED_TEXTURE_TRACE_AUDIT",historical_db_sha256=m.sha(old.read_bytes()),current_db_sha256=m.sha(new.read_bytes()),face_count=630,hold_count=220,root_models=len(roots),classifications=dict(counts),all_face_reasons=dict(all_reasons),hold_roots=sorted(roots),direct_state_options=sum(len(state_refs[p]) for p in roots),state_context_options=7592,trace_fixtures=self_test(m.resource),ledger_sha256=m.sha(raw),limits="Witness confirms a descendant declaration resolves the same provider face to a pinned PNG; not runtime rendering or proof of every child. All 220 historical HOLD remain HOLD. No research queue advancement.")
    (out/"texture_trace_summary.json").write_bytes(m.enc(summary));print("VAN001_TEXTURE_TRACE "+m.enc(summary).decode(),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("old","new","inventory","out"):p.add_argument("--"+k,type=Path,required=True)
    a=p.parse_args();main(a.old,a.new,a.inventory,a.out)
