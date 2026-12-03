"""Independent post-run audit of actual dispatched ledgers, no aggregate promotion."""
import argparse,hashlib,json,re,subprocess,zipfile
from collections import Counter
from pathlib import Path
D=Path("project/research_scope/vanilla/VAN001")
def require(v,m):
    if not v:raise ValueError(m)
def canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def blob(b):return hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()
def read(p):return json.loads(p.read_bytes())
def rows(p):return list(map(json.loads,p.read_bytes().splitlines()))
def key(q):return canon(q["id"])
def main(base,out):
    from van001_state_mesh_pin import source_tree
    tree=source_tree()
    c,v,g,w=(base/n for n in ("census","vertex","shader","writer"))
    paths=[(c,"census_dispatch","census_dispatch_summary",None),(v,"vertex_dispatch","vertex_dispatch_summary",None),(g,"shader_draw_dispatch","shader_dispatch_summary","draws"),(g,"shader_sample_dispatch","shader_dispatch_summary","samples")]
    sources={};results={};allrows={}
    for root,name,summary_name,sub in paths:
        summary=read(root/(summary_name+".json"));cfg=summary["config"];ch=sha(canon(cfg));m=summary[sub] if sub else summary
        p=root/(name+".jsonl");rr=rows(p)
        require(sha(p.read_bytes())==m["ledger_sha256"] and len(rr)==m["rows"] and Counter(x["status"] for x in rr)==m["counts"],"ledger mismatch "+name)
        require(cfg["scope"]==blob((D/"SCOPE_LOCK_V1.json").read_bytes())=="f062658c88c404393befbe3cb7a796f6fb94a0f0" and cfg["plan"]==blob((D/"EXECUTION_PLAN_V1.json").read_bytes())=="0a6fa978c55678680e84cceeb7fc70ba18a84521","scope/plan")
        for p,h in cfg["code"].items():require(sha(Path(p).read_bytes())==h,"code drift "+p)
        require(len({canon([a["kind"],a["id"]]) for a in rr})==len(rr),"duplicate")
        for q in rr:
            require(q["config_sha256"]==ch and q["sources"] and q["sources"]==sorted(q["sources"]) and len({p for p,h in q["sources"]})==len(q["sources"]),"binding")
            for p,h in q["sources"]:
                require(tree.get(p)==h and sources.get(p,h)==h,"original pin "+p);sources[p]=h
            if q["status"]=="PASS":require(q["actual_sha256"]==q["expected_sha256"] and re.fullmatch("[0-9a-f]{64}",q["actual_sha256"]),"unsubstantiated pass")
        results[name]=dict(rows=len(rr),counts=dict(Counter(q["status"] for q in rr)),config_sha256=ch,ledger_sha256=m["ledger_sha256"])
        allrows[name]=rr
    cr,vr,dr,sr=(allrows[n] for n in ("census_dispatch","vertex_dispatch","shader_draw_dispatch","shader_sample_dispatch"))
    ch=rows(g/"exact_channel_holds.jsonl");sh=rows(g/"exact_sample_holds.jsonl");old=rows(v/"exact_facing_holds.jsonl");uh=rows(c/"unsupported_holds.jsonl")
    require({key(q) for q in sr if q["status"]=="HOLD"}=={key(q) for q in sh},"sample HOLD identity")
    require({key(q) for q in vr if q["status"]=="HOLD"}=={canon(o) for q in old if q["official_direction"]=="NULL" for o in q["occurrences"]},"degenerate identity")
    require({(q["kind"],key(q)) for q in cr if q["kind"].startswith("UNSUPPORTED_")}=={("UNSUPPORTED_"+q["kind"],key(q)) for q in uh},"unsupported identity")
    ids={tuple(q["id"]) for q in ch};require(len(ids)==3279 and all(tuple(x) in ids for q in sh for x in q["channel_ids"]),"channel joins")
    cc=Counter(tuple(q["id"][:4]) for q in ch)
    require({tuple(q["id"]) for q in dr if q["status"]=="HOLD"}==set(cc),"draw HOLD identity")
    require(all(q["legacy_hold_channels"]==cc[tuple(q["id"])] and q["channels"]==q["diagnostic_equal"]==q["float_bits_equal"]==q["legacy_hold_channels"]+q["legacy_exact_channels"] for q in dr),"channel counts")
    require(sum(q["channels"] for q in dr)==4814848,"channel denominator")
    faceids={key(q) for q in vr};require(all(canon(q["id"][:5]) in faceids for q in sr),"face membership")
    require([len(x) for x in (cr,vr,dr,sr)]==[42199,73610,4702,2946],"typed denominators")
    require(len(sources)==4772,"source denominator")
    for p,h in sources.items():require(blob(Path(p).read_bytes())==h,"working source drift "+p)
    ws=read(w/"writer_summary.json");require(ws["rows"]==5524 and ws["verdict_counts"]=={"PASS":84,"HOLD":5440} and ws["duplicates"]==0 and ws["rights"]=="UNKNOWN","writer regression")
    result=dict(status="PASS_BOUNDED_LEDGER_AUDIT",records=sum(x["rows"] for x in results.values()),sources=len(sources),ledgers=results,joins=dict(uv_hold=639,channel_hold=3279,draw_hold=260,degenerate=160,unsupported=1362,uv_face=2946),writer_summary_sha256=sha((w/"writer_summary.json").read_bytes()),limits="Historical same-head run artifacts; verifies pins, ledger identity/digests, not reconstruction of every raw expected value. Mixed denominators not research completion. Writer regression still subset.")
    out.write_bytes(canon(result)+b"\n");print("VAN001_DISPATCH_AUDIT "+canon(result).decode(),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--inputs",type=Path,required=True);a.add_argument("--out",type=Path,required=True);x=a.parse_args();main(x.inputs,x.out)
