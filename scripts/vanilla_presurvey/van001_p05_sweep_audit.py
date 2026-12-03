"""Independent triangle comparison for fixed synthetic offset sweep. No waiver."""
import argparse,json,math,struct
from collections import Counter
from pathlib import Path
import van001_p05_assembly_oracle as o
import van001_p05_synthetic_audit as a
OFFSETS=(-.02,-.002,-.0005,0,.0005,.002,.02)
def req(v,m):o.req(v,m)
def run(root):
    meta=json.loads((root/"render.json").read_bytes());plan=json.loads((root/"sweep.json").read_bytes())
    req(plan["offsets"]==list(OFFSETS) and len(plan["rows"])==7 and plan["minecraft_renders"]==0 and plan["synthetic_renders"]==27,"scope")
    req(o.git(o.RENDER.read_bytes())=="ed5996955a9fd71fe4c861cec08ae0927db96bad","fixture")
    prior=json.loads(o.PRIOR.read_bytes())["local_direct_readback"]
    req(meta["minecraft_renders"]==0 and meta["raw_png_rewritten"] is False and not any(meta["stamp_flags"].values()),"baseline")
    for name,pin in meta["cases"].items():req(a.sha((root/name).read_bytes())==pin==prior["hashes"][name.split("_")[0]]["png"],"baseline pin")
    ids={int(k):v for k,v in meta["face_ids"].items()};ts=o.triangles();rows=[]
    for i,entry in enumerate(plan["rows"]):
        offset=OFFSETS[i];req(entry["index"]==i and entry["offset_pixels"]==offset,"offset order")
        shift=o.mul(o.RIGHT,offset*2.5/128)
        req(max(abs(a-b) for a,b in zip(entry["camera"],o.add(o.mul(o.CAM,5),shift)))<2e-6,"camera position")
        for name,pin in entry["files"].items():req(a.sha((root/name).read_bytes())==pin,"output hash")
        c,_,_,clip=a.decode(root/f"sweep_{i}_clip.png");e,_,_,extend=a.decode(root/f"sweep_{i}_extend.png")
        raw=(root/f"sweep_{i}_uv.bin").read_bytes();req(len(raw)==262144,"float size")
        values=struct.unpack("<65536f",raw);req(all(math.isfinite(v) for v in values),"nonfinite")
        if offset==0:
            req(c==(root/"assembly_0.png").read_bytes(),"zero CLIP drift")
            req(raw==(root/"uv_face_f32le.bin").read_bytes(),"zero UV drift")
        moved=[(name,face,o.sub(A,shift),e1,e2,h,inv,uv) for name,face,A,e1,e2,h,inv,uv in ts]
        counts=Counter();suspect=None
        for x,y,hits in o.rays(moved):
            hit=hits[0] if hits else None;ex=o.sample(hit);k=4*(y*128+x);cb=clip[k:k+4];eb=extend[k:k+4]
            k=4*((127-y)*128+x);R,G,B,A=values[k:k+4];U=(R-.25)*2;V=(G-.25)*2;face=ids.get(round(B*32))
            counts["pixels"]+=1;counts["alpha_mismatch"]+=abs(A-(1 if hit else 0))>1e-6
            counts["clip_mismatch"]+=cb!=ex;counts["extend_mismatch"]+=eb!=ex
            if hit:
                counts["opaque"]+=1;counts["face_mismatch"]+=face!=list(hit[1:3]);counts["uv_gt002"]+=max(abs(U-hit[3]),abs(V-hit[4]))>.002
            if (x,y)==(58,33):
                suspect=dict(expected_face=list(hit[1:3]) if hit else None,expected_uv=list(hit[3:5]) if hit else None,observed_face=face,observed_uv=[U,V],alpha=A,expected=list(ex),clip=list(cb),extend=list(eb))
        req(suspect is not None and counts["pixels"]==16384,"sample coverage")
        rows.append(dict(offset_pixels=offset,counts=dict(counts),suspect=suspect,files=entry["files"]))
    req(rows[3]["suspect"]["observed_face"]==["upright","right"] and rows[3]["suspect"]["expected_face"]==["upright","top"],"zero observation")
    result=dict(status="OBSERVED_SYNTHETIC_EDGE_SWEEP",gate="PARTIAL_READ_ONLY",rows=rows,synthetic_renders=27,minecraft_renders=0,limits="Fixed offsets are diagnostic, not tolerance or proof of hardware rule. Exact center-ray mismatches retained. Separate UV shader; EXR decoded buffer from Blender.")
    (root/"summary.json").write_text(a.canon(result),encoding="utf-8");print("VAN001_P05_SWEEP "+a.canon(result),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root",type=Path);run(p.parse_args().root)
