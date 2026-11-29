"""Actual full model Blender renders plus separately read official-reference faces."""
import argparse,json,hashlib,sys,math,itertools
from pathlib import Path
import bpy
from mathutils import Vector
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_combined_mesh as b
import van001_state_mesh as s
import van001_element_mesh as el
import van001_c2_mesh as independent
D=s.D
def camera_spec(points):
    lo=[min(-.5,min(v[j] for v in points)) for j in range(3)]
    hi=[max(.5,max(v[j] for v in points)) for j in range(3)]
    target=Vector([(a+b)/2 for a,b in zip(lo,hi)])
    n=Vector((1,1,1)).normalized();right=Vector((0,0,1)).cross(n).normalized();up=n.cross(right)
    corners=[Vector(q)-target for q in itertools.product(*zip(lo,hi))]
    scale=1.125*max(1,max(v.dot(right) for v in corners)-min(v.dot(right) for v in corners),max(v.dot(up) for v in corners)-min(v.dot(up) for v in corners))
    return target,n,scale
def main(out):
    frames=json.loads((out/"frames.json").read_bytes())
    ft,st=s.reference();et,_=el.load_reference(D/"PREFLIGHT_P04_B3_OFFICIAL.tsv")
    assert b.blob(D/"PREFLIGHT_P04_B3_OFFICIAL.tsv")=="61d4140642b5d0a9b9dc001636646adadf25f8c0"
    cases=json.loads((D/"PREFLIGHT_P04_C3_CASES.json").read_bytes());refs=[]
    for case in cases:
        ident=case["id"];state=s.ROOT/"assets/minecraft/blockstates"/(case["block"]+".json")
        o=s.read(state)["variants"][case["selector"]];model=o["model"];x,y,lock=s.group(o)
        pv,els=s.provider(model);assert pv and els
        ref=s.read(pv)["elements"]
        bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
        scene=bpy.context.scene;scene.render.engine="BLENDER_EEVEE";scene.eevee.taa_render_samples=1
        scene.render.resolution_x=256;scene.render.resolution_y=256;scene.render.resolution_percentage=100
        scene.render.film_transparent=True;scene.render.dither_intensity=0
        scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGBA";scene.render.image_settings.color_depth="8"
        scene.view_settings.view_transform="Standard";scene.view_settings.look="None";scene.view_settings.exposure=0;scene.view_settings.gamma=1
        vs=[];polys=[];uvs=[];mats=[];expected=[];cache={}
        for i,e in enumerate(els):
            for f,fd in sorted(e["faces"].items()):
                assert "tintindex" not in fd
                path,status=b.resolve_texture(model,fd["texture"]);assert (path,status)==independent.independent(model,i,f) and status=="DIRECT"
                k=str(path)+"#"+str(case["frame"] if path.stem=="sea_lantern" else 0);frame=frames[k]
                if k not in cache:
                    mat=bpy.data.materials.new(k);mat.use_nodes=True;mat.use_backface_culling=True
                    mat.blend_method="CLIP";mat.alpha_threshold=.5
                    nodes=mat.node_tree.nodes;nodes.clear()
                    tex=nodes.new("ShaderNodeTexImage");tex.image=bpy.data.images.load(frame["file"],check_existing=True);tex.image.colorspace_settings.name="sRGB";tex.interpolation="Closest";tex.extension="CLIP"
                    em=nodes.new("ShaderNodeEmission");em.inputs["Strength"].default_value=1
                    transparent=nodes.new("ShaderNodeBsdfTransparent");mix=nodes.new("ShaderNodeMixShader");output=nodes.new("ShaderNodeOutputMaterial")
                    links=mat.node_tree.links;links.new(tex.outputs["Color"],em.inputs["Color"]);links.new(tex.outputs["Alpha"],mix.inputs[0]);links.new(transparent.outputs[0],mix.inputs[1]);links.new(em.outputs[0],mix.inputs[2]);links.new(mix.outputs[0],output.inputs[0])
                    cache[k]=mat
                v,u=b.candidate_face(e,f,x,y,lock and not case.get("negative",False))
                ev,eu=b.expected_face(ref[i],f,x,y,lock,ft,st,et)
                off=len(vs);vs.extend(v);uvs.extend(u);polys.append(tuple(range(off,off+4)));mats.append(cache[k])
                expected.append(dict(element=i,face=f,vertices=ev,uv=eu,texture=str(path),ordinal=case["frame"] if path.stem=="sea_lantern" else 0,candidate_frame=frame))
        mesh=bpy.data.meshes.new(ident);mesh.from_pydata(vs,[],polys);mesh.update();obj=bpy.data.objects.new(ident,mesh);scene.collection.objects.link(obj)
        layer=mesh.uv_layers.new();indices={}
        for poly,mat in zip(mesh.polygons,mats):
            if mat.name not in indices:indices[mat.name]=len(mesh.materials);mesh.materials.append(mat)
            poly.material_index=indices[mat.name]
            for j in poly.loop_indices:layer.data[j].uv=uvs[j]
        target,n,scale=camera_spec(vs)
        cam=bpy.data.cameras.new("ortho");cam.type="ORTHO";cam.ortho_scale=scale;cam.clip_start=.01;cam.clip_end=16*scale+1
        camera=bpy.data.objects.new("camera",cam);scene.collection.objects.link(camera);scene.camera=camera;camera.location=target+n*(4*scale);camera.rotation_euler=(-n).to_track_quat("-Z","Y").to_euler()
        scene.render.filepath=str((out/(ident+".png")).resolve());bpy.ops.render.render(write_still=True)
        refs.append(dict(**case,model=model,source_state=str(state),provider=str(pv),x=x,y=y,uvlock=lock,faces=expected,actual_camera=dict(target=list(target),scale=scale),png_sha256=hashlib.sha256((out/(ident+".png")).read_bytes()).hexdigest()))
        print("VAN001_C3_RENDER "+json.dumps(dict(id=ident,faces=len(expected),model=model,sha256=refs[-1]["png_sha256"])),flush=True)
    (out/"reference.json").write_text(json.dumps(refs,sort_keys=True))
if __name__=="__main__":
    a=argparse.ArgumentParser();a.add_argument("--out",type=Path,required=True);main(a.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
