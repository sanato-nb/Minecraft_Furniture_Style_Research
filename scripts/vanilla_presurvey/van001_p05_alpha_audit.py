"""Predeclared alpha oracle; no Blender code imported.
Exact alpha and visible RGB within 1 code value (8-bit quantization) required.
RGB at alpha=0 is not a visible-color requirement, but is counted separately.
"""
import argparse,json,math
from collections import Counter
from pathlib import Path
import van001_p05_synthetic_audit as a
def req(v,m):a.req(v,m)
def linear(v):
    v=v/255
    return v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
def srgb(v):
    return round(255*(12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055))
def source(x,y):return (37+53*x,31+59*y,29+31*((x+2*y)%4),(0,64,128,255)[x])
def expect(x,y,kind):
    if not (32<=x<96 and 32<=y<96):return (0,0,0,0)
    r,g,b,alpha=source((x-32)//16,(y-32)//16)
    if kind=="binary":alpha=255 if alpha/255>.5 else 0
    if kind=="over_opaque":
        k=alpha/255
        return (*[srgb(linear(c)*k+linear(d)*(1-k)) for c,d in zip((r,g,b),(48,96,192))],255)
    return (r,g,b,alpha)
def run(root):
    r=json.loads((root/"render.json").read_bytes())
    req(r["synthetic_renders"]==6 and r["minecraft_renders"]==0 and not r["raw_png_rewritten"] and not any(r["stamp_flags"].values()),"provenance")
    req(r["alpha_mode"]=="STRAIGHT" and r["blend_method"]=="BLEND" and r["threshold"]==.5 and r["background_rgb"]==[48,96,192],"settings")
    raw,w,h,tex=a.decode(root/"alpha_texture.png")
    req((w,h)==(4,4) and a.sha(raw)==r["source_sha256"] and tex==bytes(v for y in range(4) for x in range(4) for v in source(x,y)),"source")
    cases={};repeats={}
    for kind in ("blend","binary","over_opaque"):
        for i in range(2):
            name=kind+"_"+str(i)+".png";raw,w,h,data=a.decode(root/name)
            req((w,h)==(128,128) and a.sha(raw)==r["cases"][name],"image pin")
            counts=Counter();actual_alpha=Counter();expected_alpha=Counter();by_source={};examples=[];maxerr=0
            for y in range(128):
                for x in range(128):
                    ex=expect(x,y,kind);actual=tuple(data[4*(y*128+x):4*(y*128+x)+4]);expected_alpha[ex[3]]+=1;actual_alpha[actual[3]]+=1
                    counts["pixels"]+=1;counts["alpha_mismatch"]+=actual[3]!=ex[3]
                    if ex[3]:
                        err=max(abs(c-d) for c,d in zip(ex[:3],actual[:3]));maxerr=max(maxerr,err)
                        counts["visible"]+=1;counts["visible_rgb_exact"]+=err==0;counts["visible_rgb_gt1"]+=err>1
                        if err>1 and len(examples)<12:examples.append(dict(x=x,y=y,expected=ex,actual=actual))
                    else:counts["transparent_rgb_nonzero"]+=any(actual[:3])
                    if 32<=x<96 and 32<=y<96:
                        key=str(source((x-32)//16,(y-32)//16)[3]);c=by_source.setdefault(key,Counter());c["pixels"]+=1;c["alpha_mismatch"]+=actual[3]!=ex[3];c["visible_rgb_gt1"]+=bool(ex[3]) and max(abs(c-d) for c,d in zip(ex[:3],actual[:3]))>1
            cases[name]=dict(counts=dict(counts),expected_alpha=dict(expected_alpha),actual_alpha=dict(actual_alpha),source_alpha_groups={k:dict(v) for k,v in by_source.items()},max_visible_rgb_error=maxerr,examples=examples,png_sha256=a.sha(raw),rgba_sha256=a.sha(data))
        m=a.diff(root/(kind+"_0.png"),root/(kind+"_1.png"));repeats[kind]={k:m[k] for k in ("png","rgba","pixel_mismatches")}
    req(set(cases)==set(r["cases"]),"case set")
    passed=all(v["counts"]["alpha_mismatch"]==v["counts"]["visible_rgb_gt1"]==0 for v in cases.values()) and all(v["png"] and v["rgba"] for v in repeats.values())
    report=dict(status="PASS_BOUNDED_SYNTHETIC_ALPHA" if passed else "HOLD_ALPHA_OR_RGB_DRIFT",gate="PARTIAL_READ_ONLY",cases=cases,repeats=repeats,device=r["device"],synthetic_renders=6,minecraft_renders=0,acceptance="Exact alpha; RGB <=1 code value for expected alpha>0; raw repeat exact. Alpha=0 RGB diagnostic only.",limits="One planar 4x4 texture; explicit shader threshold, not native Minecraft alpha test; one layer over opaque background; no overlapping translucent sorting.")
    (root/"summary.json").write_text(a.canon(report),encoding="utf-8");print("VAN001_P05_ALPHA "+a.canon(report),flush=True)
    req(passed,"alpha or color mismatch")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("root",type=Path);run(p.parse_args().root)
