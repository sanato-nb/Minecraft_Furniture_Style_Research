"""Exact verdicts separate from historical bounded D4 diagnostics."""
import hashlib,json

def channel_status(a,b,k,actual):
    if not all(type(v) is int for v in (a,b,k,actual)) or not (0<=a<=255 and 0<=b<=255 and 0<=actual<=255 and 0<=k<=1000):
        raise ValueError("invalid RGBA8 input")
    num=(1000-k)*a+k*b
    expected=(num+500)//1000
    if actual==expected:return "PASS"
    if num%1000==500 and actual==expected-1:return "HOLD"
    return "FAIL"

def facing_status(candidates,actual):
    dirs={"up","down","north","south","east","west"}
    if not candidates or len(set(candidates))!=len(candidates) or not set(candidates)<=dirs|{"NULL"} or ("NULL" in candidates and candidates!=["NULL"]):
        raise ValueError("invalid direction candidates")
    if actual not in candidates:return "FAIL"
    if len(candidates)!=1 or actual=="NULL":return "HOLD"
    return "PASS"

def ledger(path,rows):
    ids=[json.dumps(q["id"],sort_keys=True,separators=(",",":")) for q in rows]
    if len(ids)!=len(set(ids)) or any(q["status"]!="HOLD" for q in rows):
        raise ValueError("invalid hold ledger")
    raw="".join(json.dumps(q,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n" for q in rows).encode()
    path.write_bytes(raw)
    return hashlib.sha256(raw).hexdigest()

def self_test():
    assert channel_status(0,1,500,1)=="PASS"
    assert channel_status(0,1,500,0)=="HOLD"
    assert channel_status(0,2,500,0)=="FAIL"
    assert channel_status(0,1,500,2)=="FAIL"
    assert facing_status(["north","east"],"east")=="HOLD"
    assert facing_status(["north","east"],"south")=="FAIL"
    assert facing_status(["NULL"],"NULL")=="HOLD"
    assert facing_status(["north"],"north")=="PASS"
    for fn,args in ((channel_status,(0,256,500,1)),(facing_status,([], "north"))):
        try:fn(*args)
        except ValueError:pass
        else:raise AssertionError("invalid input accepted")
    print("VAN001_D4_EXACT_GUARD fixtures=10 PASS",flush=True)
