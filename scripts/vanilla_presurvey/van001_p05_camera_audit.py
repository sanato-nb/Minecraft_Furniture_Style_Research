"""P05 bounded camera intervention, exact RGBA and face comparison on unchanged rays."""
import argparse,json,math,struct
from pathlib import Path
from collections import Counter
import van001_p05_assembly_oracle as o
import van001_p05_synthetic_audit as a
from van001_p05_stage_audit import cp_triangles,ray,desc,face,vec,clip_sample
ROOT=Path("project/research_scope/vanilla/VAN001")
OFFSETS=(-.02,-.002,-.0005,0,.0005,.002,.02)
MODES=("analytic_euler","analytic_quaternion")
N=384
def req(v,m):o.req(v,m)
def orientation_ok(right,up,direction):
    return max(abs(a-b) for v,t in ((right,o.RIGHT),(up,o.UP),(direction,o.D)) for a,b in zip(v,t))<2e-6
def run(root):
    pins={"SCOPE_LOCK_V1.json":"f062658c88c404393befbe3cb7a796f6fb94a0f0","EXECUTION_PLAN_V1.json":"0a6fa978c55678680e84cceeb7fc70ba18a84521","PREFLIGHT_P05_STAGE_DIRECT_AUDIT.json":"237d73ec8d474f66317d1af124c1d151666e36e0","PREFLIGHT_P05_CENTER_RAY_AUDIT.json":"aac3c3c631e396ad20a40ebf8c4a0ac3b396743f"}
    for n,h in pins.items():req(o.git((ROOT/n).read_bytes())==h,"pin "+n)
    req(o.git(o.RENDER.read_bytes())=="ed5996955a9fd71fe4c861cec08ae0927db96bad","fixture")
    prior=json.loads((ROOT/"PREFLIGHT_P05_STAGE_DIRECT_AUDIT.json").read_bytes())["ci"]
    p=json.loads((root/"camera.json").read_bytes());meta=json.loads((root/"render.json").read_bytes())
    req(p["offsets"]==list(OFFSETS) and p["modes"]==list(MODES) and len(p["rows"])==14 and p["resolution"]==[N,N] and p["scale"]==3 and p["synthetic_renders"]==34 and p["minecraft_renders"]==0 and p["raw_png_rewritten"] is False and p["samples"]==1 and p["engine"]=="BLENDER_EEVEE","scope")
    req(not any(meta["stamp_flags"].values()) and meta["raw_png_rewritten"] is False and meta["minecraft_renders"]==0,"stamp")
    ids={int(k):v for k,v in meta["face_ids"].items()};req(len(ids)==18,"face ids")
    objects=p["objects"];req([x["name"] for x in objects]==["base","upright","angled"],"object set")
    for obj in objects:
        req(len(obj["local_vertices"])==len(obj["world_vertices"])==8 and len(obj["faces"])==6,"topology")
        req(all(f["index"]==i and f["vertices"]==list(o.FACES[i][1]) and f["uv"]==[list(v) for v in o.UV] for i,f in enumerate(obj["faces"])),"topology/uv")
    ideal=o.triangles();rows=[];controls=[]
    for mode in MODES:
        for i,offset in enumerate(OFFSETS):
            entry=p["rows"][MODES.index(mode)*7+i]
            req((entry["mode"],entry["index"],entry["offset"])==(mode,i,offset),"case identity")
            names={f"camera_{mode}_{i}_clip.png",f"camera_{mode}_{i}_uv.bin",f"camera_{mode}_{i}_uv.exr"}
            req(set(entry["files"])==names,"file set")
            for n,h in entry["files"].items():req(o.sha((root/n).read_bytes())==h,"file hash")
            raw=(root/f"camera_{mode}_{i}_clip.png").read_bytes();w,h,rgba=o.decode(raw);req((w,h)==(N,N),"PNG size")
            b=(root/f"camera_{mode}_{i}_uv.bin").read_bytes();req(len(b)==N*N*16,"buffer size")
            vals=struct.unpack("<"+"f"*(N*N*4),b);req(all(math.isfinite(v) for v in vals),"finite")
            m=entry["camera_world"];pr=entry["projection"];origin=vec(m,3);right=vec(m,0);up=vec(m,1);direction=o.mul(vec(m,2),-1)
            req(abs(pr[0][0]-.8)<1e-6 and abs(pr[1][1]-.8)<1e-6 and abs(pr[0][3])<1e-6 and abs(pr[1][3])<1e-6,"projection")
            shift=o.mul(o.RIGHT,offset*2.5/128);req(max(abs(a-b) for a,b in zip(origin,o.add(o.mul(o.CAM,5),shift)))<2e-6,"camera position")
            # Preserve actual location across candidates, not a tuned pixel-specific offset.
            if mode==MODES[1]:req(origin==vec(p["rows"][i]["camera_world"],3),"location changed")
            req(orientation_ok(right,up,direction),"orientation identity")
            world=cp_triangles(objects,direction,"world")
            counts=Counter();expected=bytearray();actual=bytearray();details=[]
            for y in range(128):
                for x in range(128):
                    dx=(x+.5-64)*2.5/128;dy=(64-y-.5)*2.5/128
                    ih=ray(ideal,o.add(o.add(o.mul(o.CAM,5),shift),o.add(o.mul(o.RIGHT,dx),o.mul(o.UP,dy))),o.D)
                    wh=ray(world,o.add(origin,o.add(o.mul(right,dx),o.mul(up,dy))),direction)
                    e=o.sample(ih);expected.extend(e)
                    k=4*((3*y+1)*N+3*x+1);v=rgba[k:k+4];actual.extend(v)
                    k=4*((N-1-(3*y+1))*N+3*x+1);R,G,B,A=vals[k:k+4];U=(R-.25)*2;V=(G-.25)*2;observed=ids.get(round(B*32)) if A>.5 else None
                    outside=bool(ih and observed and not(0<=U<=1 and 0<=V<=1))
                    counts["pixels"]+=1;counts["alpha_mismatch"]+=abs(A-(1 if ih else 0))>1e-6
                    counts["rgba_mismatch"]+=v!=e;counts["cpu_face_diff"]+=face(wh)!=face(ih);counts["cpu_color_diff"]+=o.sample(wh)!=e
                    counts["observed_face_diff"]+=observed!=face(ih);counts["observed_uv_outside"]+=outside
                    if v!=e or observed!=face(ih) or face(wh)!=face(ih) or outside:
                        details.append(dict(x=x,y=y,ideal=desc(ih),cpu=desc(wh),observed_face=observed,observed_uv=[U,V],actual=list(v)))
            req(o.sha(expected)==prior["rows"][i]["expected_sha256"],"ideal expectation changed")
            rows.append(dict(mode=mode,index=i,offset=offset,counts=dict(counts),details=details,expected_sha256=o.sha(expected),center_rgba_sha256=o.sha(actual),camera_world=m,files=entry["files"]))
    totals={}
    for mode in MODES:
        c=Counter()
        for row in rows:
            if row["mode"]==mode:c.update(row["counts"])
        totals[mode]=dict(c)
    exact=[m for m in MODES if all(totals[m][k]==0 for k in ("alpha_mismatch","rgba_mismatch","cpu_face_diff","cpu_color_diff","observed_face_diff","observed_uv_outside"))]
    # Explicit negative control: direction reversal cannot retain ideal camera basis.
    req(orientation_ok(o.RIGHT,o.UP,o.D) and not orientation_ok(o.RIGHT,o.UP,o.mul(o.D,-1)),"direction control");controls.append("reversed_direction_rejected_by_orientation_check")
    result=dict(status="CANDIDATE_EXACT_FIXED_RAYS" if exact else "HOLD_CAMERA_INTERVENTION",gate="PARTIAL_READ_ONLY",rows=rows,totals=totals,exact_modes=exact,controls=controls,synthetic_renders=34,minecraft_renders=0,limits="Two camera parameterizations of same ideal basis. CPU capture and separate diagnostic shader not GPU vertex capture. No production change or UV tolerance waiver.")
    (root/"summary.json").write_text(a.canon(result),encoding="utf-8");print("VAN001_P05_CAMERA "+a.canon(result),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root",type=Path);run(p.parse_args().root)
