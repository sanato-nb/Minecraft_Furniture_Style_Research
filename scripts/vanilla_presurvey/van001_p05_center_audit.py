"""Exact center-ray test: independent existing triangle oracle, frozen slab hashes."""
import argparse,json
from pathlib import Path
from PIL import Image
import van001_p05_assembly_oracle as o
import van001_p05_synthetic_audit as a
OFFSETS=(-.02,-.002,-.0005,0,.0005,.002,.02)
SCALES=(1,3,9)
ROOT=Path("project/research_scope/vanilla/VAN001")
def req(v,m):o.req(v,m)
def run(root):
    pins={"SCOPE_LOCK_V1.json":"f062658c88c404393befbe3cb7a796f6fb94a0f0","EXECUTION_PLAN_V1.json":"0a6fa978c55678680e84cceeb7fc70ba18a84521","PREFLIGHT_P05_SWEEP_STATE_DIRECT_AUDIT.json":"4dacc9ca27e46c70b24f797162368d83716aca03"}
    for n,h in pins.items():req(o.git((ROOT/n).read_bytes())==h,"pin "+n)
    req(o.git(o.RENDER.read_bytes())=="ed5996955a9fd71fe4c861cec08ae0927db96bad","fixture")
    prior=json.loads((ROOT/"PREFLIGHT_P05_SWEEP_STATE_DIRECT_AUDIT.json").read_bytes())
    p=json.loads((root/"center.json").read_bytes());meta=json.loads((root/"render.json").read_bytes())
    req(p["offsets"]==list(OFFSETS) and p["scales"]==list(SCALES) and len(p["rows"])==21 and p["minecraft_renders"]==0 and p["synthetic_renders"]==25,"coverage")
    req(p["projection"]=="ORTHO" and p["ortho_scale"]==2.5 and p["samples"]==1 and p["filter"]=="Closest" and p["extension"]=="CLIP" and p["raw_png_rewritten"] is False,"settings")
    req(not any(meta["stamp_flags"].values()) and meta["raw_png_rewritten"] is False and meta["minecraft_renders"]==0,"stamps")
    texture=(root/"synthetic_texture.png").read_bytes();w,h,rgba=o.decode(texture)
    req((w,h)==(8,8) and rgba==b"".join(o.color(x,y) for y in range(8) for x in range(8)) and o.sha(texture)==meta["texture_sha256"],"texture")
    ts=o.triangles();rows=[];controls=[]
    for i,offset in enumerate(OFFSETS):
        shift=o.mul(o.RIGHT,offset*2.5/128)
        moved=[(name,face,o.sub(A,shift),e1,e2,h,inv,uv) for name,face,A,e1,e2,h,inv,uv in ts]
        expected=b"".join(o.sample(h[0] if h else None) for x,y,h in o.rays(moved))
        req(o.sha(expected)==prior["local_direct"]["expected_rgba_hashes"][i],"independent triangle/slab mismatch")
        for ki,k in enumerate(SCALES):
            entry=p["rows"][i*3+ki]
            req((entry["index"],entry["offset"],entry["scale"],entry["file"])==(i,offset,k,f"center_{i}_{k}.png"),"identity")
            req(max(abs(a-b) for a,b in zip(entry["camera"],o.add(o.mul(o.CAM,5),shift)))<2e-6,"camera")
            raw=(root/entry["file"]).read_bytes();w,h,rgba=o.decode(raw)
            req((w,h)==(128*k,128*k) and entry["resolution"]==[w,h] and o.sha(raw)==entry["sha256"],"raw")
            # Odd k: (k*x+(k-1)/2+.5)/(128*k) == (x+.5)/128 exactly.
            c=k//2;sample=bytearray()
            for y in range(128):
                for x in range(128):
                    pos=4*((k*y+c)*w+k*x+c);sample.extend(rgba[pos:pos+4])
            bad=[];alpha=0
            for j in range(0,len(expected),4):
                e=expected[j:j+4];v=sample[j:j+4]
                alpha+=e[3]!=v[3]
                if e!=v:bad.append(dict(x=(j//4)%128,y=(j//4)//128,expected=list(e),actual=list(v)))
            if k==1:
                pin=prior["logs"]["sweep"]["rows"][i]
                req(o.sha(raw)==pin["files"][f"sweep_{i}_clip.png"] and len(bad)==pin["counts"]["clip_mismatch"],"baseline drift")
            if i==3 and k==9:
                mutated=bytearray(sample);mutated[4*(33*128+58)]^=1
                req(o.sha(mutated)!=o.sha(sample),"tamper control");controls.append("one_channel_mutation")
                # A one-high-resolution-pixel shift is not the same ray. Prove it changes image.
                shifted=b"".join(rgba[4*((k*y+c)*w+k*x+c+1):4*((k*y+c)*w+k*x+c+1)+4] for y in range(128) for x in range(128))
                req(shifted!=sample,"shift control");controls.append("off_center_ray")
            rows.append(dict(index=i,offset=offset,scale=k,pixels=16384,alpha_mismatch=alpha,mismatches=len(bad),details=bad,png_sha256=o.sha(raw),center_rgba_sha256=o.sha(sample),expected_rgba_sha256=o.sha(expected)))
    totals={str(k):dict(pixels=7*16384,mismatches=sum(x["mismatches"] for x in rows if x["scale"]==k),alpha_mismatch=sum(x["alpha_mismatch"] for x in rows if x["scale"]==k),exact_offsets=sum(x["mismatches"]==0 for x in rows if x["scale"]==k)) for k in SCALES}
    result=dict(status="CANDIDATE_EXACT_ON_FIXED_SYNTHETIC_RAYS" if any(totals[str(k)]["mismatches"]==0 for k in (3,9)) else "HOLD_CENTER_RAY_MISMATCH",gate="PARTIAL_READ_ONLY",rows=rows,totals=totals,controls=controls,minecraft_renders=0,synthetic_renders=25,limits="Diagnostic odd-resolution center sampling only, no resampling or production resolution change. No tolerance, no renderer approval. Independent expected images match prior slab hashes.")
    (root/"summary.json").write_text(a.canon(result),encoding="utf-8")
    print("VAN001_P05_CENTER "+a.canon(result),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root",type=Path);run(p.parse_args().root)
