"""Two procedural unit-cube views at the locked VAN001 camera, no game assets."""
import argparse, itertools, json, sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import van001_p05_synthetic_render as f

def main(out):
    out.mkdir()
    f.texture(out/"texture.png")
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    s=bpy.context.scene;s.render.engine="BLENDER_EEVEE";s.eevee.taa_render_samples=1
    s.render.resolution_x=s.render.resolution_y=256;s.render.resolution_percentage=100
    s.render.film_transparent=True;s.render.dither_intensity=0
    s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGBA";s.render.image_settings.color_depth="8"
    s.view_settings.view_transform="Standard";s.view_settings.look="None";s.view_settings.exposure=0;s.view_settings.gamma=1
    flags=sorted(v.identifier for v in s.render.bl_rna.properties if v.type=="BOOLEAN" and not v.is_readonly and (v.identifier=="use_stamp" or v.identifier.startswith("use_stamp_")))
    if "use_stamp" not in flags:raise ValueError("stamp flags")
    for flag in flags:setattr(s.render,flag,False)
    mat=bpy.data.materials.new("synthetic_only");mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear()
    t=nt.nodes.new("ShaderNodeTexImage");t.image=bpy.data.images.load(str((out/"texture.png").resolve()));t.image.colorspace_settings.name="sRGB";t.interpolation="Closest";t.extension="CLIP"
    e=nt.nodes.new("ShaderNodeEmission");e.inputs["Strength"].default_value=1
    o=nt.nodes.new("ShaderNodeOutputMaterial");nt.links.new(t.outputs["Color"],e.inputs["Color"]);nt.links.new(e.outputs["Emission"],o.inputs["Surface"])
    f.box("synthetic_unit_cube",(0,0,0),(1,1,1),(0,0,0),mat)
    cd=bpy.data.cameras.new("locked_ortho");cd.type="ORTHO";cam=bpy.data.objects.new("locked_ortho",cd);s.collection.objects.link(cam);s.camera=cam
    rows=[]
    for view,direction in (("ISO_NE",[1,1,-1]),("ISO_SW",[-1,1,1])):
        v=Vector((direction[0],-direction[2],direction[1])).normalized();rot=(-v).to_track_quat("-Z","Y")
        right=rot@Vector((1,0,0));up=rot@Vector((0,1,0))
        corners=[Vector(x) for x in itertools.product((-.5,.5),repeat=3)]
        span=max(max(a.dot(axis) for a in corners)-min(a.dot(axis) for a in corners) for axis in (right,up))
        scale=max(1.125,1.125*span);cam.rotation_euler=rot.to_euler();cam.location=v*4*scale;cd.ortho_scale=scale;cd.clip_start=.01;cd.clip_end=16*scale+1
        bpy.context.view_layer.update()
        p=out/(view+".png");s.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True);raw=p.read_bytes()
        rows.append(dict(view=view,direction_mc=direction,scale=float(cd.ortho_scale),distance=float(cam.location.length),near=float(cd.clip_start),far=float(cd.clip_end),camera_world=[list(v) for v in cam.matrix_world],png_sha256=f.sha(raw),bytes=len(raw),resolution=[256,256]))
    import gpu
    device={k:getattr(gpu.platform,k)() for k in ("vendor_get","renderer_get","version_get","backend_type_get","device_type_get")}
    if any(getattr(s.render,k) for k in flags):raise ValueError("stamp drift")
    result=dict(rows=rows,texture_sha256=f.sha((out/"texture.png").read_bytes()),engine=s.render.engine,blender=bpy.app.version_string,threads=s.render.threads,samples=s.eevee.taa_render_samples,device=device,stamp_flags={k:False for k in flags},synthetic_renders=2,minecraft_renders=0,raw_png_rewritten=False)
    (out/"render.json").write_text(json.dumps(result,sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);main(a.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
