"""Synthetic state plates rendered through candidate state rotation math."""
import argparse,json,sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_math_compare as mc
import van001_p05_synthetic_render as f
MODELS={"base":([2,6,3],[10,6,9],(210,43,31)),"left":([5,14,5],[13,14,11],(37,191,69)),"right":([4,14,2],[12,14,6],(51,92,224))}
def lin(v):
    c=v/255
    return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def main(out):
    plan=json.loads((out/"plan.json").read_bytes())
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    s=bpy.context.scene;s.render.engine="BLENDER_EEVEE";s.eevee.taa_render_samples=1
    s.render.resolution_x=s.render.resolution_y=64;s.render.resolution_percentage=100;s.render.film_transparent=True;s.render.dither_intensity=0
    s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGBA";s.render.image_settings.color_depth="8"
    s.view_settings.view_transform="Standard";s.view_settings.look="None";s.view_settings.exposure=0;s.view_settings.gamma=1
    flags=sorted(p.identifier for p in s.render.bl_rna.properties if p.type=="BOOLEAN" and not p.is_readonly and (p.identifier=="use_stamp" or p.identifier.startswith("use_stamp_")))
    for k in flags:setattr(s.render,k,False)
    mats={}
    for name,(_,__,rgb) in MODELS.items():
        m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree;n.nodes.clear()
        e=n.nodes.new("ShaderNodeEmission");e.inputs["Color"].default_value=(*map(lin,rgb),1);e.inputs["Strength"].default_value=1
        o=n.nodes.new("ShaderNodeOutputMaterial");n.links.new(e.outputs[0],o.inputs["Surface"]);mats[name]=m
    cd=bpy.data.cameras.new("ortho");cd.type="ORTHO";cd.ortho_scale=2;cam=bpy.data.objects.new("ortho",cd);s.collection.objects.link(cam);cam.location=(0,0,4);cam.rotation_euler=(0,0,0);s.camera=cam
    cases={}
    for row in plan["rows"]:
        for obj in list(s.objects):
            if obj.type=="MESH":bpy.data.objects.remove(obj,do_unlink=True)
        for item in row["selected"]:
            q=item["decl"];name=q["model"];lo,hi,_=MODELS[name];matrix=mc.state_matrix(q.get("x",0),q.get("y",0))
            verts=[]
            for p in mc.corners("up",lo,hi):
                x,y,z=mc.mv(matrix,[v-8 for v in p]);verts.append((x/16,-z/16,y/16))
            f.mesh(name,verts,[(0,1,2,3)],mats[name])
        p=out/(row["id"]+".png");s.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True);cases[p.name]=f.sha(p.read_bytes())
    (out/"render.json").write_text(json.dumps(dict(plan_sha256=f.sha((out/"plan.json").read_bytes()),cases=cases,stamp_flags={k:getattr(s.render,k) for k in flags},synthetic_renders=len(cases),minecraft_renders=0),sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);main(p.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
