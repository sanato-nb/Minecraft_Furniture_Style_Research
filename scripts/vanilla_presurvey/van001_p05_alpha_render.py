"""Original alpha fixtures, no game assets. Raw PNG outputs preserved."""
import argparse,json,sys,zlib,struct
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_p05_synthetic_render as f
ALPHAS=(0,64,128,255)
BACK=(48,96,192)
def rgba(x,y):return (37+53*x,31+59*y,29+31*((x+2*y)%4),ALPHAS[x])
def main(out):
    out.mkdir(parents=True,exist_ok=False)
    raw=b"".join(b"\0"+bytes(c for x in range(4) for c in rgba(x,y)) for y in range(4))
    source=out/"alpha_texture.png"
    source.write_bytes(b"\x89PNG\r\n\x1a\n"+f.chunk(b"IHDR",struct.pack(">IIBBBBB",4,4,8,6,0,0,0))+f.chunk(b"IDAT",zlib.compress(raw,9))+f.chunk(b"IEND",b""))
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    s=bpy.context.scene;s.render.engine="BLENDER_EEVEE";s.eevee.taa_render_samples=1
    s.render.resolution_x=s.render.resolution_y=128;s.render.resolution_percentage=100
    s.render.film_transparent=True;s.render.dither_intensity=0
    s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGBA";s.render.image_settings.color_depth="8"
    s.view_settings.view_transform="Standard";s.view_settings.look="None";s.view_settings.exposure=0;s.view_settings.gamma=1
    flags=sorted(p.identifier for p in s.render.bl_rna.properties if p.type=="BOOLEAN" and not p.is_readonly and (p.identifier=="use_stamp" or p.identifier.startswith("use_stamp_")))
    for k in flags:setattr(s.render,k,False)
    image=bpy.data.images.load(str(source.resolve()));image.colorspace_settings.name="sRGB";image.alpha_mode="STRAIGHT"
    def mat(binary=False):
        m=bpy.data.materials.new("binary" if binary else "blend");m.use_nodes=True;m.blend_method="BLEND";m.show_transparent_back=False
        n=m.node_tree;n.nodes.clear()
        tex=n.nodes.new("ShaderNodeTexImage");tex.image=image;tex.interpolation="Closest";tex.extension="EXTEND"
        em=n.nodes.new("ShaderNodeEmission");em.inputs["Strength"].default_value=1
        tr=n.nodes.new("ShaderNodeBsdfTransparent");mix=n.nodes.new("ShaderNodeMixShader");outnode=n.nodes.new("ShaderNodeOutputMaterial")
        n.links.new(tex.outputs["Color"],em.inputs["Color"])
        fac=tex.outputs["Alpha"]
        if binary:
            threshold=n.nodes.new("ShaderNodeMath");threshold.operation="GREATER_THAN";threshold.inputs[1].default_value=.5;n.links.new(fac,threshold.inputs[0]);fac=threshold.outputs[0]
        n.links.new(fac,mix.inputs[0]);n.links.new(tr.outputs[0],mix.inputs[1]);n.links.new(em.outputs[0],mix.inputs[2]);n.links.new(mix.outputs[0],outnode.inputs["Surface"])
        return m
    def lin(v):
        c=v/255
        return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
    m=bpy.data.materials.new("opaque_back");m.use_nodes=True;m.blend_method="OPAQUE";n=m.node_tree;n.nodes.clear()
    em=n.nodes.new("ShaderNodeEmission");em.inputs["Color"].default_value=(*map(lin,BACK),1);em.inputs["Strength"].default_value=1
    o=n.nodes.new("ShaderNodeOutputMaterial");n.links.new(em.outputs[0],o.inputs["Surface"])
    blend=mat();binary=mat(True)
    cd=bpy.data.cameras.new("ortho");cd.type="ORTHO";cd.ortho_scale=2;cam=bpy.data.objects.new("ortho",cd);s.collection.objects.link(cam);cam.location=(0,0,4);cam.rotation_euler=(0,0,0);s.camera=cam
    def plane(name,z,material):return f.mesh(name,[(-.5,-.5,z),(.5,-.5,z),(.5,.5,z),(-.5,.5,z)],[(0,1,2,3)],material)
    cases={}
    for name in ("blend","binary","over_opaque"):
        for obj in list(s.objects):
            if obj.type=="MESH":bpy.data.objects.remove(obj,do_unlink=True)
        if name=="over_opaque":plane("back",-.25,m)
        plane("front",0,binary if name=="binary" else blend)
        for i in range(2):
            p=out/(name+"_"+str(i)+".png");s.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True);cases[p.name]=f.sha(p.read_bytes())
    import gpu
    device={k:getattr(gpu.platform,k)() for k in ("vendor_get","renderer_get","version_get","backend_type_get","device_type_get")}
    (out/"render.json").write_text(json.dumps(dict(cases=cases,device=device,stamp_flags={k:getattr(s.render,k) for k in flags},source_sha256=f.sha(source.read_bytes()),synthetic_renders=6,minecraft_renders=0,raw_png_rewritten=False,alpha_mode=image.alpha_mode,blend_method=blend.blend_method,threshold=.5,background_rgb=BACK),sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",type=Path,required=True);main(p.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
