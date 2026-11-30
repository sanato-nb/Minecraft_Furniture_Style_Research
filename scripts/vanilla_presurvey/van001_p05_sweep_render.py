"""Synthetic-only shared-edge offset sweep, preserve all raw outputs."""
import argparse,json,struct,sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_p05_uvdiag_render as diag
import van001_p05_synthetic_render as f
OFFSETS=(-.02,-.002,-.0005,0,.0005,.002,.02)
def main(out):
    diag.main(out)
    s=bpy.context.scene;cam=s.camera;bpy.context.view_layer.update()
    origin=cam.location.copy();right=cam.matrix_world.to_quaternion()@Vector((1,0,0))
    n=bpy.data.materials["original_pattern"].node_tree
    em=next(x for x in n.nodes if x.type=="EMISSION")
    tex=next(x for x in n.nodes if x.type=="TEX_IMAGE")
    encoded=em.inputs["Color"].links[0].from_socket
    rows=[]
    for i,offset in enumerate(OFFSETS):
        cam.location=origin+right*(offset*2.5/128)
        bpy.context.view_layer.update()
        item=dict(index=i,offset_pixels=offset,camera=list(cam.location),files={})
        for mode in ("CLIP","EXTEND","UV"):
            for link in list(em.inputs["Color"].links):n.links.remove(link)
            if mode=="UV":
                n.links.new(encoded,em.inputs["Color"])
                s.render.image_settings.file_format="OPEN_EXR";s.render.image_settings.color_depth="32";s.render.image_settings.exr_codec="ZIP"
                p=out/f"sweep_{i}_uv.exr"
            else:
                n.links.new(tex.outputs["Color"],em.inputs["Color"]);tex.extension=mode
                s.render.image_settings.file_format="PNG";s.render.image_settings.color_depth="8"
                p=out/f"sweep_{i}_{mode.lower()}.png"
            s.render.image_settings.color_mode="RGBA";s.render.filepath=str(p.resolve())
            bpy.ops.render.render(write_still=True);item["files"][p.name]=f.sha(p.read_bytes())
            if mode=="UV":
                im=bpy.data.images.load(str(p.resolve()),check_existing=False)
                if tuple(im.size)!=(128,128) or im.channels!=4 or not im.is_float:raise ValueError("float shape")
                v=list(im.pixels);p=out/f"sweep_{i}_uv.bin";p.write_bytes(struct.pack("<"+"f"*len(v),*v));item["files"][p.name]=f.sha(p.read_bytes());bpy.data.images.remove(im)
        rows.append(item)
    (out/"sweep.json").write_text(json.dumps(dict(offsets=list(OFFSETS),rows=rows,origin=list(origin),right=list(right),synthetic_renders=27,minecraft_renders=0),sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);main(p.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
