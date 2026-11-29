#!/usr/bin/env python3
"""Bounded actual render fixture: original acacia plank top face, unlit nearest."""
import argparse,json,sys,hashlib
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_combined_mesh as b
import van001_state_mesh as s
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    model="minecraft:block/acacia_planks";p,els=s.provider(model)
    assert len(els)==1 and els[0]["from"]==[0,0,0] and els[0]["to"]==[16,16,16]
    e=els[0];tex,status=b.resolve_texture(model,e["faces"]["up"]["texture"])
    assert status=="DIRECT" and str(tex)=="1.21.11/assets/minecraft/textures/block/acacia_planks.png"
    raw=tex.read_bytes();assert (hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),len(raw))==s.TREE[str(tex)]
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene;scene.render.engine="BLENDER_EEVEE"
    scene.eevee.taa_render_samples=1
    scene.render.resolution_x=128;scene.render.resolution_y=128;scene.render.resolution_percentage=100
    scene.render.film_transparent=True;scene.render.dither_intensity=0
    scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGBA";scene.render.image_settings.color_depth="8"
    scene.view_settings.view_transform="Standard";scene.view_settings.look="None";scene.view_settings.exposure=0;scene.view_settings.gamma=1
    cam=bpy.data.cameras.new("orthographic");cam.type="ORTHO";cam.ortho_scale=2
    camera=bpy.data.objects.new("camera",cam);scene.collection.objects.link(camera);scene.camera=camera;camera.location=(0,0,3)
    v,u=b.candidate_face(e,"up",0,0,False)
    mesh=bpy.data.meshes.new("source_face");mesh.from_pydata(v,[],[(0,1,2,3)]);mesh.update()
    ob=bpy.data.objects.new("source_face",mesh);scene.collection.objects.link(ob);uv=mesh.uv_layers.new()
    mat=bpy.data.materials.new("unlit");mat.use_nodes=True;nodes=mat.node_tree.nodes;nodes.clear()
    im=bpy.data.images.load(str(tex.resolve()));im.colorspace_settings.name="sRGB"
    t=nodes.new("ShaderNodeTexImage");t.image=im;t.interpolation="Closest";t.extension="CLIP"
    em=nodes.new("ShaderNodeEmission");em.inputs["Strength"].default_value=1
    output=nodes.new("ShaderNodeOutputMaterial");mat.node_tree.links.new(t.outputs["Color"],em.inputs["Color"]);mat.node_tree.links.new(em.outputs["Emission"],output.inputs["Surface"]);mesh.materials.append(mat)
    for name,flip in [("normal",False),("flip",True)]:
        for j,(x,y) in enumerate(u):uv.data[j].uv=(x,1-y if flip else y)
        scene.render.filepath=str((out/(name+".png")).resolve());bpy.ops.render.render(write_still=True)
    print("VAN001_RENDER_FIXTURE "+json.dumps(dict(blender=bpy.app.version_string,source=str(tex),source_sha256=hashlib.sha256(raw).hexdigest(),resolution=128,ortho_scale=2,face="up",views=2)),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);main(a.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
