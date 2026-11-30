"""Bounded synthetic stage diagnostic. CPU-side captures are not GPU vertex readback."""
import argparse,json,struct,sys,math
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_p05_uvdiag_render as diag
import van001_p05_synthetic_render as f
OFFSETS=(-.02,-.002,-.0005,0,.0005,.002,.02)
N=384
MODES=('analytic_euler','analytic_quaternion')
def matrix(m):return [list(row) for row in m]
def main(out):
    diag.main(out)
    s=bpy.context.scene;cam=s.camera;bpy.context.view_layer.update()
    origin=cam.location.copy();right=cam.matrix_world.to_quaternion()@Vector((1,0,0))
    n=bpy.data.materials["original_pattern"].node_tree
    em=next(x for x in n.nodes if x.type=="EMISSION")
    tex=next(x for x in n.nodes if x.type=="TEX_IMAGE")
    encoded=em.inputs["Color"].links[0].from_socket
    objects=[]
    for name in ("base","upright","angled"):
        obj=bpy.data.objects[name];m=obj.data
        objects.append(dict(name=name,world_matrix=matrix(obj.matrix_world),local_vertices=[list(v.co) for v in m.vertices],world_vertices=[list(obj.matrix_world@v.co) for v in m.vertices],faces=[dict(index=p.index,vertices=list(p.vertices),uv=[list(m.uv_layers.active.data[j].uv) for j in p.loop_indices]) for p in m.polygons]))
    baseline_basis=matrix(cam.matrix_world)
    rows=[]
    s.render.resolution_x=s.render.resolution_y=N
    theta=math.acos(1/math.sqrt(3));phi=math.pi/4
    # Rz(phi) Rx(theta), same mathematical orientation; no offset or UV adjustment.
    for mode in MODES:
        if mode=="analytic_euler":
            cam.rotation_mode="XYZ";cam.rotation_euler=(theta,0,phi)
        else:
            c=math.cos(theta/2);s1=math.sin(theta/2);a=math.cos(phi/2);b=math.sin(phi/2)
            cam.rotation_mode="QUATERNION";cam.rotation_quaternion=(a*c,a*s1,b*s1,b*c)
        for i,offset in enumerate(OFFSETS):
            cam.location=origin+right*(offset*2.5/128);bpy.context.view_layer.update()
            dep=bpy.context.evaluated_depsgraph_get()
            item=dict(mode=mode,index=i,offset=offset,camera_world=matrix(cam.matrix_world),projection=matrix(cam.calc_matrix_camera(dep,x=N,y=N,scale_x=1,scale_y=1)),files={})
            for pass_kind in ("CLIP","UV"):
                for link in list(em.inputs["Color"].links):n.links.remove(link)
                if pass_kind=="UV":
                    n.links.new(encoded,em.inputs["Color"])
                    s.render.image_settings.file_format="OPEN_EXR";s.render.image_settings.color_depth="32";s.render.image_settings.exr_codec="ZIP"
                    p=out/f"camera_{mode}_{i}_uv.exr"
                else:
                    n.links.new(tex.outputs["Color"],em.inputs["Color"]);tex.extension="CLIP"
                    s.render.image_settings.file_format="PNG";s.render.image_settings.color_depth="8"
                    p=out/f"camera_{mode}_{i}_clip.png"
                s.render.image_settings.color_mode="RGBA";s.render.filepath=str(p.resolve())
                bpy.ops.render.render(write_still=True);item["files"][p.name]=f.sha(p.read_bytes())
                if pass_kind=="UV":
                    im=bpy.data.images.load(str(p.resolve()),check_existing=False)
                    if tuple(im.size)!=(N,N) or im.channels!=4 or not im.is_float:raise ValueError("float shape")
                    vals=list(im.pixels);p=out/f"camera_{mode}_{i}_uv.bin";p.write_bytes(struct.pack("<"+"f"*len(vals),*vals));item["files"][p.name]=f.sha(p.read_bytes());bpy.data.images.remove(im)
            rows.append(item)
    (out/"camera.json").write_text(json.dumps(dict(objects=objects,rows=rows,offsets=OFFSETS,modes=MODES,baseline_camera_world=baseline_basis,scale=3,resolution=[N,N],synthetic_renders=34,minecraft_renders=0,raw_png_rewritten=False,engine=s.render.engine,samples=s.eevee.taa_render_samples),sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);main(p.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
