"""Separate ideal geometry, captured CPU geometry and observed face/UV. No error waiver."""
import argparse,json,math,struct
from pathlib import Path
from collections import Counter
import van001_p05_assembly_oracle as o
import van001_p05_synthetic_audit as a
ROOT=Path("project/research_scope/vanilla/VAN001")
OFFSETS=(-.02,-.002,-.0005,0,.0005,.002,.02)
N=384
def req(v,m):o.req(v,m)
def vec(m,j):return tuple(m[i][j] for i in range(3))
def cp_triangles(objects,direction,mode):
    ts=[]
    for obj in objects:
        local=obj["local_vertices"];m=obj["world_matrix"]
        # Mode matrix: double arithmetic on captured float inputs. Mode world:
        # actual mathutils float32 world vertex outputs captured by renderer.
        verts=obj["world_vertices"] if mode=="world" else [tuple(sum(m[i][j]*v[j] for j in range(3))+m[i][3] for i in range(3)) for v in local]
        for face in obj["faces"]:
            for inds in ((0,1,2),(0,2,3)):
                A,B,C=[tuple(verts[face["vertices"][i]]) for i in inds];e1,e2=o.sub(B,A),o.sub(C,A);h=o.cross(direction,e2);det=o.dot(e1,h)
                if det<=1e-12:continue
                ts.append((obj["name"],o.FACES[face["index"]][0],A,e1,e2,h,1/det,[face["uv"][i] for i in inds]))
    return ts
def ray(ts,origin,direction):
    hits=[]
    for name,face,A,e1,e2,h,inv,uv in ts:
        s=o.sub(origin,A);u=o.dot(s,h)*inv
        if u< -1e-10 or u>1+1e-10:continue
        q=o.cross(s,e1);v=o.dot(direction,q)*inv
        if v< -1e-10 or u+v>1+1e-10:continue
        t=o.dot(e2,q)*inv
        if t<0:continue
        U=(1-u-v)*uv[0][0]+u*uv[1][0]+v*uv[2][0];V=(1-u-v)*uv[0][1]+u*uv[1][1]+v*uv[2][1]
        hits.append((t,name,face,U,V))
    return min(hits) if hits else None
def desc(h):
    return None if h is None else dict(face=list(h[1:3]),uv=list(h[3:5]),rgba=list(o.sample(h)))
def face(h):return list(h[1:3]) if h else None
def clip_sample(u,v):
    if not (0<=u<1 and 0<=v<1):return [0,0,0,255]
    return list(o.color(min(7,math.floor(u*8)),min(7,math.floor((1-v)*8))))
def run(root):
    pins={"SCOPE_LOCK_V1.json":"f062658c88c404393befbe3cb7a796f6fb94a0f0","EXECUTION_PLAN_V1.json":"0a6fa978c55678680e84cceeb7fc70ba18a84521","PREFLIGHT_P05_CENTER_RAY_AUDIT.json":"aac3c3c631e396ad20a40ebf8c4a0ac3b396743f","PREFLIGHT_P05_SWEEP_STATE_DIRECT_AUDIT.json":"4dacc9ca27e46c70b24f797162368d83716aca03"}
    for n,h in pins.items():req(o.git((ROOT/n).read_bytes())==h,"pin "+n)
    req(o.git(o.RENDER.read_bytes())=="ed5996955a9fd71fe4c861cec08ae0927db96bad","fixture")
    center=json.loads((ROOT/"PREFLIGHT_P05_CENTER_RAY_AUDIT.json").read_bytes())["ci"]
    p=json.loads((root/"stage.json").read_bytes());meta=json.loads((root/"render.json").read_bytes())
    req(p["offsets"]==list(OFFSETS) and len(p["rows"])==7 and p["resolution"]==[N,N] and p["scale"]==3 and p["synthetic_renders"]==20 and p["minecraft_renders"]==0 and p["raw_png_rewritten"] is False and p["samples"]==1 and p["engine"]=="BLENDER_EEVEE","scope")
    req(not any(meta["stamp_flags"].values()) and meta["raw_png_rewritten"] is False,"stamp")
    ids={int(k):v for k,v in meta["face_ids"].items()};req(len(ids)==18,"face ids")
    objects=p["objects"];req([x["name"] for x in objects]==["base","upright","angled"],"object set")
    for obj in objects:
        req(len(obj["local_vertices"])==len(obj["world_vertices"])==8 and len(obj["faces"])==6,"topology")
        req(all(f["index"]==i and f["vertices"]==list(o.FACES[i][1]) and f["uv"]==[list(v) for v in o.UV] for i,f in enumerate(obj["faces"])),"face topology/uv")
    ideal=o.triangles();rows=[];controls=[]
    for i,entry in enumerate(p["rows"]):
        offset=OFFSETS[i];req(entry["index"]==i and entry["offset"]==offset,"offset")
        for n,h in entry["files"].items():req(o.sha((root/n).read_bytes())==h,"file hash")
        raw=(root/f"stage_{i}_clip.png").read_bytes();w,h,rgba=o.decode(raw);req((w,h)==(N,N),"PNG size")
        b=(root/f"stage_{i}_uv.bin").read_bytes();req(len(b)==N*N*16,"buffer size")
        vals=struct.unpack("<"+"f"*(N*N*4),b);req(all(math.isfinite(v) for v in vals),"finite")
        m=entry["camera_world"];pr=entry["projection"];origin=vec(m,3);right=vec(m,0);up=vec(m,1);direction=o.mul(vec(m,2),-1)
        req(abs(pr[0][0]-.8)<1e-6 and abs(pr[1][1]-.8)<1e-6 and abs(pr[0][3])<1e-6 and abs(pr[1][3])<1e-6,"projection")
        shift=o.mul(o.RIGHT,offset*2.5/128);req(max(abs(a-b) for a,b in zip(origin,o.add(o.mul(o.CAM,5),shift)))<2e-6,"camera")
        world=cp_triangles(objects,direction,"world");matrix=cp_triangles(objects,direction,"matrix")
        counts=Counter();expected=bytearray();actual=bytearray();details=[]
        for y in range(128):
            for x in range(128):
                dx=(x+.5-64)*2.5/128;dy=(64-y-.5)*2.5/128
                ih=ray(ideal,o.add(o.add(o.mul(o.CAM,5),shift),o.add(o.mul(o.RIGHT,dx),o.mul(o.UP,dy))),o.D)
                co=o.add(origin,o.add(o.mul(right,dx),o.mul(up,dy)))
                wh=ray(world,co,direction);mh=ray(matrix,co,direction)
                e=o.sample(ih);expected.extend(e)
                k=4*((3*y+1)*N+3*x+1);v=rgba[k:k+4];actual.extend(v)
                k=4*((N-1-(3*y+1))*N+3*x+1);R,G,B,A=vals[k:k+4];U=(R-.25)*2;V=(G-.25)*2;observed=ids.get(round(B*32)) if A>.5 else None
                counts["pixels"]+=1;counts["alpha_mismatch"]+=abs(A-(1 if ih else 0))>1e-6
                counts["rgb_mismatch"]+=v!=e
                counts["cpu_world_face_diff"]+=face(wh)!=face(ih);counts["cpu_matrix_face_diff"]+=face(mh)!=face(ih)
                counts["cpu_world_color_diff"]+=o.sample(wh)!=e;counts["cpu_matrix_color_diff"]+=o.sample(mh)!=e
                counts["observed_face_diff_ideal"]+=observed!=face(ih);counts["observed_face_diff_cpu_world"]+=observed!=face(wh)
                if ih and observed:
                    counts["observed_uv_outside"]+=not(0<=U<=1 and 0<=V<=1)
                if v!=e or observed!=face(ih) or face(wh)!=face(ih) or face(mh)!=face(ih) or (ih and observed and not(0<=U<=1 and 0<=V<=1)):
                    details.append(dict(x=x,y=y,ideal=desc(ih),cpu_world=desc(wh),cpu_matrix=desc(mh),observed_face=observed,observed_uv=[U,V],observed_alpha=A,actual=list(v),diagnostic_clip_prediction=clip_sample(U,V) if observed else [0]*4))
        prior=next(x for x in center["rows"] if x["index"]==i and x["scale"]==3)
        req(o.sha(expected)==prior["expected_rgba_sha256"],"ideal hash")
        req(o.sha(actual)==prior["center_rgba_sha256"] and counts["rgb_mismatch"]==prior["mismatches"],"3x reproduction drift")
        rows.append(dict(index=i,offset=offset,counts=dict(counts),details=details,center_rgba_sha256=o.sha(actual),expected_sha256=o.sha(expected),files=entry["files"]))
    # Negative control: shift the camera enough to change the known central sample.
    req(face(ray(ideal,o.add(o.mul(o.CAM,5),o.add(o.mul(o.RIGHT,(58.5-64)*2.5/128),o.mul(o.UP,(64-33.5)*2.5/128))),o.D))!=face(ray(ideal,o.add(o.mul(o.CAM,5),o.add(o.mul(o.RIGHT,(58.5-64+.02)*2.5/128),o.mul(o.UP,(64-33.5)*2.5/128))),o.D)),"camera shift control")
    controls.append("camera_shift_face_change")
    result=dict(status="HOLD_STAGE_DIAGNOSTIC",gate="PARTIAL_READ_ONLY",rows=rows,controls=controls,synthetic_renders=20,minecraft_renders=0,limits="CPU world/matrix capture is not actual GPU clip vertices. Separate diagnostic shader. UV encoding and float readback have rounding. No tolerance waiver or correction approval.")
    (root/"summary.json").write_text(a.canon(result),encoding="utf-8");print("VAN001_P05_STAGE "+a.canon(result),flush=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root",type=Path);run(p.parse_args().root)
