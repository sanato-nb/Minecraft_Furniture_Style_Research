"""P05-F bounded odd-resolution diagnostic, synthetic only. No production change."""
import argparse,json,sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_p05_stamp_render as stamp
import van001_p05_synthetic_render as f
OFFSETS=(-.02,-.002,-.0005,0,.0005,.002,.02)
SCALES=(1,3,9)
def main(out):
    stamp.main(out)
    s=bpy.context.scene;cam=s.camera;bpy.context.view_layer.update()
    origin=cam.location.copy();right=cam.matrix_world.to_quaternion()@Vector((1,0,0))
    tex=next(n for n in bpy.data.materials["original_pattern"].node_tree.nodes if n.type=="TEX_IMAGE")
    if tex.extension!="CLIP" or tex.interpolation!="Closest":raise ValueError("sampling")
    rows=[]
    for i,offset in enumerate(OFFSETS):
        cam.location=origin+right*(offset*2.5/128)
        for k in SCALES:
            s.render.resolution_x=s.render.resolution_y=128*k
            bpy.context.view_layer.update()
            p=out/f"center_{i}_{k}.png"
            s.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True)
            rows.append(dict(index=i,offset=offset,scale=k,camera=list(cam.location),resolution=[128*k]*2,file=p.name,sha256=f.sha(p.read_bytes())))
    (out/"center.json").write_text(json.dumps(dict(rows=rows,offsets=OFFSETS,scales=SCALES,minecraft_renders=0,synthetic_renders=25,filter="Closest",extension="CLIP",samples=s.eevee.taa_render_samples,projection=cam.data.type,ortho_scale=cam.data.ortho_scale,raw_png_rewritten=False),sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);main(p.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
