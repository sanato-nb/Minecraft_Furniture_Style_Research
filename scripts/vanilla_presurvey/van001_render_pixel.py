#!/usr/bin/env python3
"""Independent pixel reference from pinned raw PNG; analytic orthographic projection."""
import argparse,hashlib,json
from pathlib import Path
import png
def decode(p):
    w,h,rows,_=png.Reader(filename=str(p)).asRGBA8();return w,h,[bytes(r) for r in rows]
def main(out):
    src=Path("1.21.11/assets/minecraft/textures/block/acacia_planks.png")
    w,h,rows=decode(src);assert (w,h)==(16,16) and all(r[i]==255 for r in rows for i in range(3,len(r),4))
    results={}
    for name in ("normal","flip"):
        p=out/(name+".png");W,H,actual=decode(p);assert (W,H)==(128,128)
        interior=outside=excluded=diff=outside_diff=0
        for y in range(H):
            for x in range(W):
                # Square spans [32,96) in each axis. 4 pixels per texel.
                # Pixel-center distance <=1 from face/texel edge excluded.
                rgba=actual[y][4*x:4*x+4]
                if x<31 or x>=97 or y<31 or y>=97:
                    outside+=1;outside_diff+=int(rgba[3]!=0)
                elif 32<=x<96 and 32<=y<96 and x%4 in (1,2) and y%4 in (1,2):
                    interior+=1;ix,iy=(x-32)//4,(y-32)//4
                    expect=rows[iy][4*ix:4*ix+4]
                    diff+=int(rgba!=expect)
                else:excluded+=1
        assert interior+outside+excluded==128*128 and interior==1024
        results[name]=dict(interior=interior,interior_mismatch=diff,outside=outside,outside_alpha_mismatch=outside_diff,excluded=excluded,png_sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    summary=dict(status="PASS_BOUNDED_RENDER" if results["normal"]["interior_mismatch"]==0 and results["normal"]["outside_alpha_mismatch"]==0 and results["flip"]["interior_mismatch"]>0 else "FAIL",cases=results,limits="One original opaque top face, orthographic unlit nearest, no atlas/animation/tint/occlusion/general camera. Excludes one pixel from texel and geometry edges.")
    (out/"summary.json").write_text(json.dumps(summary,sort_keys=True)+"\n");print("VAN001_RENDER_PIXEL "+json.dumps(summary,sort_keys=True),flush=True)
    assert summary["status"]=="PASS_BOUNDED_RENDER"
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);main(a.parse_args().out)
