"""Read-only raw PNG/rgba reproduction comparison, original procedural fixtures only."""
import argparse,itertools,json,struct,zlib
from collections import Counter
from pathlib import Path
import van001_p05_synthetic_audit as a

def req(x,msg):a.req(x,msg)
def inspect(root):
    q=a.inspect(root);r=q["render"]
    flags=r["stamp_flags"]
    req({"use_stamp","use_stamp_date","use_stamp_render_time"}<=set(flags) and all(x is False for x in flags.values()),"stamp flags")
    req(r["raw_png_rewritten"] is False and r["minecraft_renders"]==0,"raw preservation")
    device=r["device"]
    req(device.get("backend_type_get")=="OPENGL" and device.get("device_type_get")=="SOFTWARE" and "llvmpipe" in device.get("renderer_get",""),"actual device")
    texts={}
    for name in q["cases"]:
        raw=(root/name).read_bytes();req(raw[:8]==b"\x89PNG\r\n\x1a\n","PNG signature")
        pos=8;keys=[]
        while pos<len(raw):
            n=struct.unpack(">I",raw[pos:pos+4])[0];k=raw[pos+4:pos+8];body=raw[pos+8:pos+8+n]
            req(pos+n+12<=len(raw),"chunk length")
            req(zlib.crc32(k+body)&0xffffffff==struct.unpack(">I",raw[pos+8+n:pos+12+n])[0],"chunk CRC")
            if k in (b"tEXt",b"zTXt",b"iTXt"):
                key=body.split(b"\0",1)[0].decode("latin1");keys.append(key)
                req(key not in ("Date","RenderTime"),"volatile stamp remains "+key)
            pos+=n+12
        req(pos==len(raw),"chunk end");texts[name]=keys
    req(all(x["png"] and x["rgba"] for x in q["repeats"].values()),"raw repeat drift")
    q["text_keys"]=texts
    return q
def slim(m):
    return {k:m[k] for k in ("png","rgba","pixel_mismatches","visible_rgb_mismatches","alpha_mismatches","transparent_rgb_mismatches")}
def compare(roots):
    qs=[inspect(p) for p in roots]
    req(len(qs)==4,"four distinct jobs required")
    es=[q["environment"] for q in qs];js=[e["job"] for e in es]
    req(len({j["GITHUB_JOB"] for j in js})==4 and all(len({j[k] for j in js})==1 for k in ("GITHUB_RUN_ID","GITHUB_RUN_ATTEMPT","GITHUB_SHA")),"job identity")
    req(all(q["render"]["device"]==qs[0]["render"]["device"] and q["render"]["stamp_flags"]==qs[0]["render"]["stamp_flags"] for q in qs),"render environment drift")
    pairs=[]
    for i,j in itertools.combinations(range(len(qs)),2):
        drift=a.v.compare(es[i],es[j]);req(set(drift)<={"platform"},"nonhost drift")
        m={n:slim(a.diff(roots[i]/n,roots[j]/n)) for n in qs[i]["cases"]}
        pairs.append(dict(a=js[i]["GITHUB_JOB"],b=js[j]["GITHUB_JOB"],platform_different=es[i]["platform"]!=es[j]["platform"],matches=m))
    allmatches=[m for p in pairs for m in p["matches"].values()]+[slim(m) for q in qs for m in q["repeats"].values()]
    good=all(m["png"] and m["rgba"] for m in allmatches)
    cross=[p for p in pairs if p["platform_different"]]
    report=dict(status="PASS_RAW_SYNTHETIC_CROSS_PLATFORM_BOUNDED" if good and cross else "PASS_RAW_SYNTHETIC_SAME_PLATFORM_ONLY" if good else "HOLD_RAW_DRIFT",gate="PARTIAL_READ_ONLY",jobs=js,platforms=[e["platform"] for e in es],platform_counts=dict(Counter(e["platform"] for e in es)),candidate_differences=[e["strict_differences"] for e in es],cases=[q["cases"] for q in qs],repeats=[{k:slim(m) for k,m in q["repeats"].items()} for q in qs],text_keys=[q["text_keys"] for q in qs],stamp_flags=qs[0]["render"]["stamp_flags"],device=qs[0]["render"]["device"],pairs=pairs,comparison_count=len(allmatches),cross_platform_job_pairs=len(cross),raw_equal=sum(m["png"] for m in allmatches),rgba_equal=sum(m["rgba"] for m in allmatches),pixels_compared=len(allmatches)*128*128,pixel_mismatches=sum(m["pixel_mismatches"] for m in allmatches),synthetic_renders=16,minecraft_renders=0,strict_environment_approval=False)
    print("VAN001_P05_STAMP_COMPARE "+a.canon(report),flush=True)
    req(good,"raw PNG drift")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("mode",choices=("inspect","compare"));p.add_argument("paths",type=Path,nargs="+");v=p.parse_args()
    if v.mode=="inspect":
        q=inspect(v.paths[0]);print("VAN001_P05_STAMP_LOCAL "+a.canon({k:q[k] for k in ("render","cases","text_keys")}),flush=True)
    else:compare(v.paths)
