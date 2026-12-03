"""Synthetic diagnostic only: explicit UV sampling and linear float UV/face emission."""
import argparse,json,struct,sys
from pathlib import Path
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parent))
import van001_p05_stamp_render as stamp
import van001_p05_synthetic_render as f
def main(out):
    stamp.main(out)
    s=bpy.context.scene
    mat=bpy.data.materials["original_pattern"];n=mat.node_tree
    tex=next(k for k in n.nodes if k.type=="TEX_IMAGE")
    em=next(k for k in n.nodes if k.type=="EMISSION")
    if tex.extension!="CLIP" or tex.interpolation!="Closest":raise ValueError("baseline sampling")
    # Preserve all original outputs. Test explicit UV input separately.
    coord=n.nodes.new("ShaderNodeUVMap")
    coord.uv_map=bpy.data.objects["upright"].data.uv_layers.active.name
    for name in ("base","upright","angled"):
        if bpy.data.objects[name].data.uv_layers.active.name!=coord.uv_map:raise ValueError("UV layer mismatch")
    n.links.new(coord.outputs["UV"],tex.inputs["Vector"])
    p=out/"explicit.png";s.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True)
    explicit_hash=f.sha(p.read_bytes())
    # Encode a stable per-face ID at every corner. No texture sampling in diagnostic.
    ids={}
    for oi,name in enumerate(("base","upright","angled")):
        m=bpy.data.objects[name].data
        attr=m.color_attributes.new(name="diagnostic_face_id",type="FLOAT_COLOR",domain="CORNER")
        for poly in m.polygons:
            code=1+oi*6+poly.index
            ids[str(code)]=[name,("bottom","top","front","right","back","left")[poly.index]]
            for j in poly.loop_indices:attr.data[j].color=(code/32,0,0,1)
    sep=n.nodes.new("ShaderNodeSeparateXYZ");n.links.new(coord.outputs["UV"],sep.inputs[0])
    comb=n.nodes.new("ShaderNodeCombineXYZ")
    for axis in ("X","Y"):
        v=n.nodes.new("ShaderNodeMath");v.operation="MULTIPLY_ADD";v.inputs[1].default_value=.5;v.inputs[2].default_value=.25
        n.links.new(sep.outputs[axis],v.inputs[0]);n.links.new(v.outputs[0],comb.inputs[axis])
    vc=n.nodes.new("ShaderNodeVertexColor");vc.layer_name="diagnostic_face_id"
    cs=n.nodes.new("ShaderNodeSeparateColor");cs.mode="RGB";n.links.new(vc.outputs["Color"],cs.inputs[0]);n.links.new(cs.outputs["Red"],comb.inputs["Z"])
    for l in list(em.inputs["Color"].links):n.links.remove(l)
    n.links.new(comb.outputs[0],em.inputs["Color"])
    s.render.image_settings.file_format="OPEN_EXR";s.render.image_settings.color_mode="RGBA";s.render.image_settings.color_depth="32";s.render.image_settings.exr_codec="ZIP"
    p=out/"uv_face.exr";s.render.filepath=str(p.resolve());bpy.ops.render.render(write_still=True)
    img=bpy.data.images.load(str(p.resolve()),check_existing=False)
    if tuple(img.size)!=(128,128) or img.channels!=4 or not img.is_float:raise ValueError("EXR decode shape")
    # Blender image API stores rows bottom-up; float bytes are the observed decoder output.
    values=list(img.pixels);raw=struct.pack("<"+"f"*len(values),*values)
    (out/"uv_face_f32le.bin").write_bytes(raw)
    meta=json.loads((out/"render.json").read_bytes());meta.update(explicit_png_sha256=explicit_hash,exr_sha256=f.sha(p.read_bytes()),float_sha256=f.sha(raw),float_layout="RGBA float32 little endian, bottom-up rows",exr_colorspace=img.colorspace_settings.name,exr_alpha_mode=img.alpha_mode,face_ids=ids,encoding="R=.25+.5*U,G=.25+.5*V,B=face_id/32,A=coverage",synthetic_renders=6)
    (out/"render.json").write_text(json.dumps(meta,sort_keys=True),encoding="utf-8")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--out",required=True,type=Path);main(p.parse_args(sys.argv[sys.argv.index("--")+1:]).out)
