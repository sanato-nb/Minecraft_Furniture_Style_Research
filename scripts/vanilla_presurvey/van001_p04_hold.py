"""Fail-closed dispositions for unsupported VAN001 preflight cases, not render approval."""
import hashlib,json
from collections import Counter
from pathlib import Path
D=Path("project/research_scope/vanilla/VAN001")
def require(ok,reason):
    if not ok:raise ValueError(reason)
def rows(path):return [json.loads(x) for x in path.read_text().splitlines()]
def keyed(data,key):
    out={}
    for q in data:
        k=key(q)
        require(k not in out,"duplicate identity")
        out[k]=q
    return out
def source_sha(path):
    p=Path(path)
    require(p.is_file(),"missing source "+path)
    return hashlib.sha256(p.read_bytes()).hexdigest()
def decision(*,source_valid,evidence_valid,supported,exact):
    if not source_valid or not evidence_valid:return "FAIL"
    if not supported:return "HOLD"
    if exact is None:return "HOLD"
    return "PASS" if exact else "FAIL"
def self_test():
    cases=[(True,True,True,True,"PASS"),(True,True,True,False,"FAIL"),
           (True,True,False,True,"HOLD"),(True,True,False,None,"HOLD"),
           (True,True,True,None,"HOLD"),(False,True,False,None,"FAIL"),
           (True,False,True,True,"FAIL"),(False,False,True,True,"FAIL")]
    for a,b,c,d,w in cases:require(decision(source_valid=a,evidence_valid=b,supported=c,exact=d)==w,"verdict regression")
    try:keyed([{"id":1},{"id":1}],lambda q:q["id"])
    except ValueError:pass
    else:raise ValueError("duplicate accepted")
    print("VAN001_P04_HOLD_GUARD fixtures=9 PASS",flush=True)
def audit_holds(scope,plan,out):
    self_test()
    result=[]
    def add(kind,ident,path,reason,**kw):
        result.append(dict(kind=kind,id=ident,source_path=path,source_sha256=source_sha(path),
                           status=decision(source_valid=True,evidence_valid=True,supported=False,exact=None),
                           reason=reason,**kw))
    provider=keyed(rows(D/"PREFLIGHT_P04_D5_PROVIDERS.jsonl"),lambda q:(q["state"],q["rule"],q["option"]))
    options=rows(plan/"option_candidates.jsonl")
    require(len(options)==7592,"option denominator")
    missing=keyed([q for q in options if q["provider"] is None],lambda q:("1.21.11/"+q["path"],q["rule"],q["option"]))
    require(len(missing)==178 and set(missing)==set(provider),"provider identity drift")
    for k,q in sorted(missing.items()):
        ev=provider[k];require(ev["status"].startswith("HOLD_"),"provider incorrectly promoted")
        model=ev["model"].split(":",1)
        ns,name=model if len(model)==2 else ("minecraft",model[0])
        require(q["model"]=="assets/"+ns+"/models/"+name+".json","model identity mismatch")
        add("OPTION",list(k),k[0],ev["status"],model=ev["model"])
    slots=keyed(rows(scope/"render_slots.jsonl"),lambda q:q["case_id"])
    renders=keyed(rows(plan/"render_candidates.jsonl"),lambda q:q["case_id"])
    require(len(slots)==15284 and set(slots)==set(renders),"render identity drift")
    zero=[q for q in renders.values() if q["faces"]==0]
    require(len(zero)==350,"zero geometry denominator")
    for q in zero:
        s=slots[q["case_id"]]
        add("RENDER_SLOT",q["case_id"],"1.21.11/"+s["path"],"NO_GEOMETRY_CANDIDATE_NOT_NA",group=q["group"])
    residual=keyed([q for i in range(1,8) for q in rows(D/f"PREFLIGHT_P04_D5_RESIDUAL_{i:02d}.jsonl")],lambda q:tuple(q["id"]))
    tint=keyed([q for i in range(1,5) for q in rows(D/f"PREFLIGHT_P04_D5C_TINT_{i:02d}.jsonl")],lambda q:tuple(q["id"]))
    require(len(residual)==2405 and len(tint)==1749,"residual denominator")
    require(set(tint)=={k for k,q in residual.items() if q["status"]=="HOLD_TINT_PROVIDER_RAW_TEXEL_PASS"},"tint identity drift")
    counts=Counter()
    for k,q in residual.items():
        require(q["status"] in ("HOLD_DEGENERATE","HOLD_TINT_PROVIDER_RAW_TEXEL_PASS","PASS_BOUNDED_ALTERNATIVE"),"unexpected residual verdict")
        if q["status"]=="PASS_BOUNDED_ALTERNATIVE":continue
        if q["status"]=="HOLD_DEGENERATE":reason=q["status"]
        else:
            t=tint[k]
            if t["mode"]=="OFFICIAL_NO_WORLD_FALLBACK":
                require(t["status"]=="PASS_BOUNDED_COLOR_PRODUCT","fallback evidence status")
                continue
            require(t["mode"] in ("STATE_REQUIRED_HOLD","NO_REGISTERED_PROVIDER_STATIC") and t["status"]=="HOLD_PROVIDER_SEMANTICS_COLOR_PRODUCT_PASS","tint evidence status")
            reason=t["mode"]
        counts[reason]+=1
        add("TEXEL_SAMPLE",list(k),k[0],reason,provider=q["provider"],texture=q["texture"])
    require(counts=={"HOLD_DEGENERATE":480,"STATE_REQUIRED_HOLD":246,"NO_REGISTERED_PROVIDER_STATIC":108},"residual count drift")
    require(len(result)==1362 and all(q["status"]=="HOLD" for q in result),"HOLD denominator")
    keyed(result,lambda q:(q["kind"],json.dumps(q["id"],sort_keys=True)))
    raw="".join(json.dumps(q,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n" for q in result).encode()
    (out/"unsupported_holds.jsonl").write_bytes(raw)
    summary=dict(status="PARTIAL",HOLD=len(result),by_kind=dict(Counter(q["kind"] for q in result)),residual_reasons=dict(counts),ledger_sha256=hashlib.sha256(raw).hexdigest(),limits="Distinct option/slot/sample denominators; not a combined research completion rate. Source and plan census checked by caller; prior D5 evidence joined by identity, not new runtime reproduction. Other render slots not approved. Actual writer and runtime atlas/culling not verified.")
    print("VAN001_P04_UNSUPPORTED "+json.dumps(summary,sort_keys=True),flush=True)
    return summary
