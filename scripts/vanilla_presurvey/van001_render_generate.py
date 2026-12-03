"""Two fixed MODEL slots for P02 persistence only, not a general renderer."""
import argparse,hashlib,itertools,json,os,sys
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_combined_mesh as b
import van001_state_mesh as s
from van001_texture_slots import resolve_slot
MODEL="assets/minecraft/models/block/acacia_planks.json"
def canon(v):return json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()
def sha(v):return hashlib.sha256(v).hexdigest()
def req(v,msg):
    if not v:raise ValueError(msg)
def pin(p):
    raw=Path(p).read_bytes();h=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest()
    req((h,len(raw))==s.TREE[str(p)],"source drift "+str(p))
    return dict(path=str(p).removeprefix("1.21.11/"),git_blob=h,sha256=sha(raw),bytes=len(raw))
def main(out):
    out.mkdir(parents=True,exist_ok=False)
    nodes=[];p=Path("1.21.11")/MODEL;seen=set()
    while str(p) in s.TREE:
        req(str(p) not in seen,"cycle");seen.add(str(p));j=s.read(p);nodes.append((str(p),j))
        if "parent" not in j:break
        p=s.path_for(j["parent"])
    pv,els=next((p,j["elements"]) for p,j in nodes if "elements" in j)
    req(len(els)==1 and els[0]["from"]==[0,0,0] and els[0]["to"]==[16,16,16] and not els[0].get("rotation") and len(els[0]["faces"])==6,"opaque cube fixture")
    e=els[0];pins={v["path"]:v for v in (pin(p) for p,j in nodes)}
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    scene=bpy.context.scene;scene.render.engine="BLENDER_EEVEE"
    scene.eevee.taa_render_samples=1
    scene.render.resolution_x=scene.render.resolution_y=256;scene.render.resolution_percentage=100
    scene.render.film_transparent=True;scene.render.dither_intensity=0
    scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGBA";scene.render.image_settings.color_depth="8"
    scene.view_settings.view_transform="Standard";scene.view_settings.look="None";scene.view_settings.exposure=0;scene.view_settings.gamma=1
    verts=[];polys=[];uvs=[];textures=[]
    for f,fd in sorted(e["faces"].items()):
        tex=resolve_slot(nodes,fd["texture"]);req(tex=="minecraft:block/acacia_planks" and "tintindex" not in fd,"static opaque texture fixture")
        tp="1.21.11/assets/minecraft/textures/block/acacia_planks.png";req(tp+".mcmeta" not in s.TREE,"animation unexpected")
        v=pin(tp);pins[v["path"]]=v
        vs,uv=b.candidate_face(e,f,0,0,False);k=len(verts);verts.extend(vs);uvs.extend(uv);polys.append(tuple(range(k,k+4)))
    mesh=bpy.data.meshes.new("source_cube");mesh.from_pydata(verts,[],polys);mesh.update()
    obj=bpy.data.objects.new("source_cube",mesh);scene.collection.objects.link(obj);layer=mesh.uv_layers.new()
    for poly in mesh.polygons:
        for j in poly.loop_indices:layer.data[j].uv=uvs[j]
    mat=bpy.data.materials.new("neutral_emission");mat.use_nodes=True;nodes_=mat.node_tree.nodes;nodes_.clear()
    im=bpy.data.images.load(str(Path(tp).resolve()));im.colorspace_settings.name="sRGB"
    req(all(abs(im.pixels[i]-1)<1e-6 for i in range(3,len(im.pixels),4)),"opaque source alpha")
    t=nodes_.new("ShaderNodeTexImage");t.image=im;t.interpolation="Closest";t.extension="CLIP"
    em=nodes_.new("ShaderNodeEmission");em.inputs["Strength"].default_value=1
    output=nodes_.new("ShaderNodeOutputMaterial");mat.node_tree.links.new(t.outputs["Color"],em.inputs["Color"]);mat.node_tree.links.new(em.outputs["Emission"],output.inputs["Surface"]);mesh.materials.append(mat)
    cd=bpy.data.cameras.new("locked_ortho");cd.type="ORTHO";cam=bpy.data.objects.new("locked_ortho",cd);scene.collection.objects.link(cam);scene.camera=cam
    result={}
    for view,direction in (("ISO_NE",[1,1,-1]),("ISO_SW",[-1,1,1])):
        v=Vector((direction[0],-direction[2],direction[1])).normalized();rot=(-v).to_track_quat("-Z","Y")
        right=rot@Vector((1,0,0));up=rot@Vector((0,1,0))
        corners=[Vector(x) for x in itertools.product((-.5,.5),repeat=3)]
        span=max(max(a.dot(axis) for a in corners)-min(a.dot(axis) for a in corners) for axis in (right,up))
        scale=max(1.125,1.125*span);cam.rotation_euler=rot.to_euler();cam.location=v*4*scale;cd.ortho_scale=scale;cd.clip_start=.01;cd.clip_end=16*scale+1
        cid=sha(canon(["MODEL",MODEL,"canonical",view]));tmp=out/(cid+".tmp.png");dest=out/(cid+".png")
        scene.render.filepath=str(tmp.resolve());bpy.ops.render.render(write_still=True);req(tmp.is_file(),"PNG absent");os.replace(tmp,dest);raw=dest.read_bytes()
        result[cid]=dict(case_id=cid,path=MODEL,group="MODEL",key="canonical",view=view,source_pins=pins,provider=pv.removeprefix("1.21.11/"),camera=dict(direction_mc=direction,center_blender=[0,0,0],scale=float(cd.ortho_scale),distance=float(cam.location.length),near=float(cd.clip_start),far=float(cd.clip_end)),environment=dict(blender=bpy.app.version_string,build_hash=bpy.app.build_hash.decode(),engine=scene.render.engine,taa_samples=scene.eevee.taa_render_samples),png_sha256=sha(raw),bytes=len(raw),resolution=[256,256],settings=dict(transparent=True,nearest=True,emission=1,srgb="Standard",exposure=0,gamma=1,dither=0))
    (out/"manifest.json").write_bytes(canon(result));print("VAN001_P02_GENERATED "+canon(result).decode(),flush=True)
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",required=True,type=Path);main(a.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
