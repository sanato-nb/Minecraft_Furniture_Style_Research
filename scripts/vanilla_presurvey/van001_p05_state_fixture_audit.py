"""Independent truth table, ticket intervals and rectangular pixel oracle."""
import argparse,json,itertools
from pathlib import Path
import van001_p05_synthetic_audit as a
def req(v,m):a.req(v,m)
def run(root):
    raw=(root/"plan.json").read_bytes();p=json.loads(raw);r=json.loads((root/"render.json").read_bytes())
    req(a.sha(raw)==r["plan_sha256"] and r["minecraft_renders"]==0 and r["synthetic_renders"]==12 and not any(r["stamp_flags"].values()),"provenance")
    # Independent explicit oracle in top-down pixel coordinates. Does not call state parser or rotation matrix.
    rects={"base0":(20,22,36,34,(210,43,31,255)),"base90":(30,20,42,36,(210,43,31,255)),"base180":(28,30,44,42,(210,43,31,255)),"base270":(22,28,34,44,(210,43,31,255)),"left":(26,26,42,38,(37,191,69,255)),"right":(36,24,44,40,(51,92,224,255))}
    expected={}
    for ri,(name,ang) in enumerate((("north",0),("east",90),("south",180),("west",270))):
        expected[("variant",name,())]=([ri],[(ri,0,0,{"model":"base","y":ang},1,0,1)],["base"+str(ang)])
    for av,bv in itertools.product(("false","true"),repeat=2):
        for t in (range(3) if bv=="true" else (None,)):
            sel=[];parts=[];hits=[]
            if av=="true":hits.append(0);sel.append((0,0,0,{"model":"base"},1,0,1));parts.append("base0")
            if bv=="true":
                hits.append(1)
                if t<2:sel.append((1,0,t,{"model":"left","weight":2},2,0,2));parts.append("left")
                else:sel.append((1,1,t,{"model":"right","weight":1,"y":90},3,2,3));parts.append("right")
            expected[("multipart",av,bv,t)]=(hits,sel,parts)
    rows=[];seen=set()
    for row in p["rows"]:
        if row["kind"]=="variant":key=("variant",row["assignment"]["facing"],())
        else:
            ticket=next((s["ticket"] for s in row["selected"] if s["rule"]==1),None);key=("multipart",row["assignment"]["a"],row["assignment"]["b"],ticket)
        req(key not in seen and key in expected,"case identity");seen.add(key);hits,sel,parts=expected[key];req(hits==row["hits"] and len(sel)==len(row["selected"]),"rule list")
        for s,(ri,oi,t,decl,end,start,stop) in zip(row["selected"],sel):
            w=s["interval"];req((s["rule"],s["option"],s["ticket"],s["decl"])==(ri,oi,t,decl),"selection");req((w["interval_start"],w["interval_end"])==(start,stop) and w["weight"]==stop-start and w["total_weight"]==(3 if ri==1 and row["kind"]=="multipart" else 1),"interval")
        out=bytearray(64*64*4)
        for part in parts:
            x0,y0,x1,y1,rgb=rects[part]
            for y in range(y0,y1):
                for x in range(x0,x1):out[4*(64*y+x):4*(64*y+x)+4]=bytes(rgb)
        name=row["id"]+".png";raw,w,h,data=a.decode(root/name);req((w,h)==(64,64) and a.sha(raw)==r["cases"][name],"PNG")
        bad=sum(data[k:k+4]!=out[k:k+4] for k in range(0,len(data),4))
        rows.append(dict(id=row["id"],key=key,parts=parts,expected_opaque=out[3::4].count(255),actual_opaque=data[3::4].count(255),pixel_mismatches=bad,png_sha256=a.sha(raw),rgba_sha256=a.sha(data)))
    req(seen==set(expected) and len(rows)==12 and len(r["cases"])==12,"coverage")
    result=dict(status="PASS_BOUNDED_SYNTHETIC_STATE_RENDER" if all(x["pixel_mismatches"]==0 for x in rows) else "HOLD_STATE_RENDER",gate="PARTIAL_READ_ONLY",rows=rows,variants=4,multipart=8,unique_assignments=8,explicit_weighted_ticket_cases=6,empty_cases=1,pixel_comparisons=49152,pixel_mismatches=sum(x["pixel_mismatches"] for x in rows),synthetic_renders=12,minecraft_renders=0,limits="Synthetic plates, y rotations only, explicit tickets, no registry/runtime RNG/uvlock/x rotation or actual game asset approval.")
    (root/"summary.json").write_text(a.canon(result),encoding="utf-8");print("VAN001_P05_STATE_SYNTHETIC "+a.canon(result),flush=True)
    req(result["pixel_mismatches"]==0,"state pixel mismatch")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root",type=Path);run(p.parse_args().root)
