"""Inspect synthetic UV/face diagnostic; observations only, no correction waiver."""
import argparse,json,math,struct
from collections import Counter
from pathlib import Path
import van001_p05_assembly_oracle as o
import van001_p05_synthetic_audit as a
def req(v,m):o.req(v,m)
def run(root):
    req(o.git(o.RENDER.read_bytes())=="ed5996955a9fd71fe4c861cec08ae0927db96bad","fixture pin")
    req(o.git(o.PRIOR.read_bytes())=="90f0509bfe7c159adc1e65be73f4421476b8ab2e","prior pin")
    r=json.loads((root/"render.json").read_bytes());prior=json.loads(o.PRIOR.read_bytes())["local_direct_readback"]
    req(r["minecraft_renders"]==0 and r["synthetic_renders"]==6 and r["raw_png_rewritten"] is False and not any(r["stamp_flags"].values()),"provenance")
    req(r["texture_sha256"]==prior["source_texture_sha256"],"texture pin")
    for name,pin in r["cases"].items():
        raw,w,h,data=a.decode(root/name);hsh=prior["hashes"][name.split("_")[0]]
        req(a.sha(raw)==pin==hsh["png"] and a.sha(data)==hsh["rgba"],"baseline pin "+name)
    req(set(r["cases"])=={"plane_0.png","plane_1.png","assembly_0.png","assembly_1.png"},"case set")
    raw,w,h,explicit=a.decode(root/"explicit.png");req((w,h)==(128,128) and a.sha(raw)==r["explicit_png_sha256"],"explicit pin")
    _,_,_,baseline=a.decode(root/"assembly_0.png")
    req(a.sha((root/"uv_face.exr").read_bytes())==r["exr_sha256"],"EXR hash")
    raw=(root/"uv_face_f32le.bin").read_bytes();req(len(raw)==128*128*16 and a.sha(raw)==r["float_sha256"] and r["float_layout"]=="RGBA float32 little endian, bottom-up rows","float pin")
    values=struct.unpack("<"+"f"*(len(raw)//4),raw);req(all(math.isfinite(v) for v in values),"nonfinite sample")
    ids={int(k):v for k,v in r["face_ids"].items()}
    req(len(ids)==18 and set(ids)==set(range(1,19)),"face IDs")
    counts=Counter();max_delta=0;bad=[];region=[];changes=[]
    for x,y,hits in o.rays(o.triangles()):
        k=4*(128*y+x);base=baseline[k:k+4];exp=explicit[k:k+4]
        k2=4*(128*(127-y)+x);R,G,B,A=values[k2:k2+4]
        U=(R-.25)*2;V=(G-.25)*2;face_code=round(B*32)
        expected=hits[0] if hits else None
        counts["pixels"]+=1;counts["coverage_mismatch"]+=abs(A-(1 if expected else 0))>1e-6
        if expected:
            counts["opaque"]+=1;_,name,face,u,v=expected
            delta=max(abs(U-u),abs(V-v));max_delta=max(delta,max_delta)
            face_ok=ids.get(face_code)==[name,face] and abs(B*32-face_code)<1e-4
            counts["face_match"]+=face_ok;counts["uv_within_0_002"]+=delta<=.002
            if not face_ok or delta>.002:
                counts["face_or_uv_anomalies"]+=1
                if len(bad)<50:bad.append(dict(x=x,y=y,expected_face=[name,face],observed_face=ids.get(face_code),expected_uv=[u,v],observed_uv=[U,V],alpha=A,uv_max_delta=delta))
        if base!=exp:changes.append(dict(x=x,y=y,implicit=list(base),explicit=list(exp)))
        if abs(x-58)<=2 and abs(y-33)<=2:
            region.append(dict(x=x,y=y,expected_face=list(expected[1:3]) if expected else None,expected_uv=list(expected[3:5]) if expected else None,observed_face=ids.get(face_code),face_code_float=B*32,observed_uv=[U,V],alpha=A,implicit=list(base),explicit=list(exp)))
    suspect=next(v for v in region if (v["x"],v["y"])==(58,33))
    # Control: a wrongly flipped row interpretation or color transform should not silently pass.
    diagnostic_valid=counts["coverage_mismatch"]<=16 and counts["face_match"]>=2800 and counts["uv_within_0_002"]>=2800
    result=dict(status="OBSERVED_UV_DIAGNOSTIC" if diagnostic_valid else "HOLD_DIAGNOSTIC_ENCODING",gate="PARTIAL_READ_ONLY",counts=dict(counts),max_uv_delta=max_delta,suspect=suspect,neighborhood=region,first_anomalies=bad,explicit_change_count=len(changes),explicit_changes_first50=changes[:50],exr_sha256=r["exr_sha256"],float_sha256=r["float_sha256"],exr_colorspace=r["exr_colorspace"],exr_alpha_mode=r["exr_alpha_mode"],device=r["device"],synthetic_renders=6,minecraft_renders=0,limits="Separate diagnostic shader changes material and uses explicit UV; float readback via Blender EXR decoder, not internal sampling instruction trace. Diagnostic thresholds only validate encoding, not pixel accuracy acceptance. Original HOLD unchanged.")
    (root/"summary.json").write_text(a.canon(result),encoding="utf-8");print("VAN001_P05_UV_DIAGNOSTIC "+a.canon(result),flush=True)
    req(diagnostic_valid,"diagnostic encoding not validated")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root",type=Path);run(p.parse_args().root)
