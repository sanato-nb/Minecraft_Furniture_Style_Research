"""Original procedural fixtures only. Does not read game assets."""
import argparse,hashlib,json,struct,sys,zlib
from pathlib import Path
import bpy
from mathutils import Vector
def sha(b):return hashlib.sha256(b).hexdigest()
def color(x,y):return (19+x*29,17+y*31,23+((x*3+y*5)%8)*27,255)
def chunk(t,b):return struct.pack(">I",len(b))+t+b+struct.pack(">I",zlib.crc32(t+b)&0xffffffff)
def texture(p):
    raw=b"".join(b"\0"+bytes(c for x in range(8) for c in color(x,y)) for y in range(8))
    p.write_bytes(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",8,8,8,6,0,0,0))+chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b""))
def mesh(name,verts,faces,mat):
    m=bpy.data.meshes.new(name);m.from_pydata(verts,[],faces);m.update()
    o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o);m.materials.append(mat)
    u=m.uv_layers.new()
    for poly in m.polygons:
        for i,j in enumerate(poly.loop_indices):u.data[j].uv=((0,0),(1,0),(1,1),(0,1))[i]
    return o
def box(name,loc,dim,rot,mat):
    x,y,z=[v/2 for v in dim]
    vs=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    o=mesh(name,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat)
    o.location=loc;o.rotation_euler=rot
    return o
def main(out):
    out.mkdir(parents=True,exist_ok=False);texture(out/"synthetic_texture.png")
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    s=bpy.context.scene;s.render.engine="BLENDER_EEVEE";s.eevee.taa_render_samples=1
    s.render.resolution_x=s.render.resolution_y=128;s.render.resolution_percentage=100
    s.render.film_transparent=True;s.render.dither_intensity=0
    s.render.image_settings.file_format="PNG";s.render.image_settings.color_mode="RGBA";s.render.image_settings.color_depth="8"
    s.view_settings.view_transform="Standard";s.view_settings.look="None";s.view_settings.exposure=0;s.view_settings.gamma=1
    mat=bpy.data.materials.new("original_pattern");mat.use_nodes=True;nt=mat.node_tree;nt.nodes.clear()
    t=nt.nodes.new("ShaderNodeTexImage");t.image=bpy.data.images.load(str((out/"synthetic_texture.png").resolve()));t.image.colorspace_settings.name="sRGB";t.interpolation="Closest";t.extension="CLIP"
    e=nt.nodes.new("ShaderNodeEmission");e.inputs["Strength"].default_value=1
    o=nt.nodes.new("ShaderNodeOutputMaterial");nt.links.new(t.outputs["Color"],e.inputs["Color"]);nt.links.new(e.outputs["Emission"],o.inputs["Surface"])
    cd=bpy.data.cameras.new("ortho");cd.type="ORTHO";cam=bpy.data.objects.new("ortho",cd);s.collection.objects.link(cam);s.camera=cam
    cases={}
    for name in ("plane","assembly"):
        for obj in list(s.objects):
            if obj.type=="MESH":bpy.data.objects.remove(obj,do_unlink=True)
        if name=="plane":
            mesh("plane",[(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],[(0,1,2,3)],mat)
            cam.location=(0,0,4);cam.rotation_euler=(0,0,0);cd.ortho_scale=2
        else:
            box("base",(-.19,.03,-.27),(1.24,.68,.24),(0,0,.17),mat)
            box("upright",(-.43,.03,.14),(.22,.58,.92),(0,.18,-.11),mat)
            box("angled",(.25,-.11,.15),(.78,.24,.31),(.27,-.37,.48),mat)
            v=Vector((1,-1,1)).normalized();cam.location=v*5;cam.rotation_euler=(-v).to_track_quat("-Z","Y").to_euler();cd.ortho_scale=2.5
        for repeat in range(2):
            p=out/(name+"_"+str(repeat)+".png");s.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True)
            if not p.is_file():raise ValueError("missing output")
            cases[p.name]=sha(p.read_bytes())
    device={}
    try:
        import gpu
        for k in ("vendor_get","renderer_get","version_get","backend_type_get","device_type_get"):
            try:device[k]=getattr(gpu.platform,k)()
            except Exception as exc:device[k]={"unavailable":type(exc).__name__}
    except Exception as exc:device={"unavailable":type(exc).__name__}
    result=dict(cases=cases,device=device,engine=s.render.engine,blender=bpy.app.version_string,threads=s.render.threads,texture_sha256=sha((out/"synthetic_texture.png").read_bytes()),resolution=[128,128],synthetic_renders=4,minecraft_renders=0)
    (out/"render.json").write_text(json.dumps(result,sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);main(a.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
