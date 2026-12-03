"""Render prepared VAN-001 cases in Blender 4.0.2. No asset discovery or fixture selection."""
import hashlib,json,os,re,time
from pathlib import Path
import bpy
from mathutils import Vector

def sha(raw):return hashlib.sha256(raw).hexdigest()
def req(ok,msg):
    if not ok:raise ValueError(msg)
def render_batch(records,textures,out,*,input_bytes,diagnostics=None):
    diagnostics={} if diagnostics is None else diagnostics
    req(records and set(diagnostics)<=set(records),"empty batch or unknown diagnostic")
    req(bpy.app.version_string=="4.0.2","locked Blender version")
    for name,source in records.items():
        req(re.fullmatch(r"[A-Za-z0-9_-]+",name) is not None,"output name")
        req(source["status"]=="READY_BOUNDED_INPUT_ONLY" and source["faces"],"unprepared case")
        req(source["camera"]["resolution"]==[256,256] and source["camera"]["view"] in ("ISO_NE","ISO_SW"),"camera")
    out.mkdir()
    scene=bpy.context.scene
    bpy.ops.object.select_all(action="SELECT");bpy.ops.object.delete(use_global=False)
    scene.render.engine="BLENDER_EEVEE";scene.eevee.taa_render_samples=1
    scene.render.resolution_x=scene.render.resolution_y=256;scene.render.resolution_percentage=100
    scene.render.film_transparent=True;scene.render.dither_intensity=0
    scene.render.image_settings.file_format="PNG";scene.render.image_settings.color_mode="RGBA";scene.render.image_settings.color_depth="8"
    scene.view_settings.view_transform="Standard";scene.view_settings.look="None";scene.view_settings.exposure=0;scene.view_settings.gamma=1
    flags=[v.identifier for v in scene.render.bl_rna.properties if v.type=="BOOLEAN" and not v.is_readonly and (v.identifier=="use_stamp" or v.identifier.startswith("use_stamp_"))]
    req("use_stamp" in flags,"stamp flags")
    for k in flags:setattr(scene.render,k,False)
    mats={}
    for rec in records.values():
        for path,m in rec["materials"].items():
            key=(path,m["sha256"],m.get("alpha_class","OPAQUE"))
            if key in mats:continue
            q=textures/path
            req(q.resolve().is_relative_to(textures.resolve()) and not q.is_symlink() and sha(q.read_bytes())==m["sha256"],"texture pin")
            mat=bpy.data.materials.new(path);mat.use_nodes=True;mat.use_backface_culling=True
            nt=mat.node_tree;nt.nodes.clear();t=nt.nodes.new("ShaderNodeTexImage");t.image=bpy.data.images.load(str(q.resolve()),check_existing=True);t.image.colorspace_settings.name="sRGB";t.interpolation="Closest";t.extension="CLIP"
            e=nt.nodes.new("ShaderNodeEmission");e.inputs["Strength"].default_value=1
            o=nt.nodes.new("ShaderNodeOutputMaterial");nt.links.new(t.outputs["Color"],e.inputs["Color"])
            mode=m.get("alpha_class","OPAQUE")
            req(mode in ("OPAQUE","BINARY"),"material alpha support")
            if mode=="BINARY":
                mat.blend_method="CLIP";mat.alpha_threshold=.5;t.image.alpha_mode="STRAIGHT"
                tr=nt.nodes.new("ShaderNodeBsdfTransparent");mix=nt.nodes.new("ShaderNodeMixShader")
                nt.links.new(t.outputs["Alpha"],mix.inputs[0]);nt.links.new(tr.outputs[0],mix.inputs[1]);nt.links.new(e.outputs[0],mix.inputs[2]);nt.links.new(mix.outputs[0],o.inputs["Surface"])
            else:nt.links.new(e.outputs["Emission"],o.inputs["Surface"])
            mats[key]=mat
    cd=bpy.data.cameras.new("locked_ortho");cd.type="ORTHO";cam=bpy.data.objects.new("locked_ortho",cd);scene.collection.objects.link(cam);scene.camera=cam
    report={}
    for name,source in sorted(records.items()):
        started=time.monotonic()
        for obj in list(scene.objects):
            if obj.type=="MESH":
                mesh=obj.data;bpy.data.objects.remove(obj,do_unlink=True);bpy.data.meshes.remove(mesh)
        faces=source["faces"];vertices=[];polys=[];uv=[]
        for f in faces:
            off=len(vertices);vertices.extend(f["vertices"]);uv.extend(f["uv"]);polys.append(tuple(range(off,off+4)))
        mesh=bpy.data.meshes.new(name);mesh.from_pydata(vertices,[],polys);mesh.update()
        obj=bpy.data.objects.new(name,mesh);scene.collection.objects.link(obj);layer=mesh.uv_layers.new()
        paths=sorted(source["materials"])
        def material(path):
            row=source["materials"][path]
            return mats[(path,row["sha256"],row.get("alpha_class","OPAQUE"))]
        for path in paths:mesh.materials.append(material(path))
        req(len(mesh.polygons)==len(faces),"polygon count")
        max_pos=max_uv=0.
        for i,(poly,f) in enumerate(zip(mesh.polygons,faces)):
            path=f["texture"]
            remapped=diagnostics.get(name,{}).get(path,path)
            index=paths.index(remapped)
            poly.material_index=index
            for j,k in enumerate(poly.loop_indices):
                layer.data[k].uv=f["uv"][j]
                max_pos=max(max_pos,max(abs(a-b) for a,b in zip(mesh.vertices[mesh.loops[k].vertex_index].co,f["vertices"][j])))
                max_uv=max(max_uv,max(abs(a-b) for a,b in zip(layer.data[k].uv,f["uv"][j])))
            req(mesh.materials[poly.material_index]==material(paths[index]),"material binding")
        req(max_pos<=1e-6 and max_uv<=1e-6,"mesh loop roundtrip")
        c=source["camera"];v=Vector(c["direction"]);cd.ortho_scale=c["scale"];cd.clip_start=c["near"];cd.clip_end=c["far"]
        cam.rotation_euler=(-v).to_track_quat("-Z","Y").to_euler();cam.location=Vector(c["center"])+v*c["distance"]
        bpy.context.view_layer.update()
        matrix=[list(v) for v in cam.matrix_world]
        dest=out/(name+".png");tmp=out/(name+".tmp.png");scene.render.filepath=str(tmp.resolve());bpy.ops.render.render(write_still=True);os.replace(tmp,dest)
        raw=dest.read_bytes();report[name]=dict(case_id=source["case_id"],faces=len(faces),loops=len(uv),materials=len(paths),max_position_error=max_pos,max_uv_error=max_uv,camera_world=matrix,scale=float(cd.ortho_scale),near=float(cd.clip_start),far=float(cd.clip_end),resolution=[256,256],png_sha256=sha(raw),bytes=len(raw),negative=name in diagnostics,seconds=time.monotonic()-started)
    import gpu
    device={k:getattr(gpu.platform,k)() for k in ("vendor_get","renderer_get","version_get","backend_type_get","device_type_get")}
    req(not any(getattr(scene.render,k) for k in flags),"stamp drift")
    (out/"render.json").write_text(json.dumps(dict(frames=report,engine=scene.render.engine,blender=bpy.app.version_string,threads=scene.render.threads,samples=scene.eevee.taa_render_samples,device=device,stamp_flags={k:False for k in flags},input_sha256=sha(input_bytes),raw_png_rewritten=False),sort_keys=True))

if __name__=="__main__":
    import sys

    inp,textures,out=map(Path,sys.argv[sys.argv.index("--")+1:])
    raw=inp.read_bytes()
    render_batch(json.loads(raw),textures,out,input_bytes=raw)
