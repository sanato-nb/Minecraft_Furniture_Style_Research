"""Render the procedural P05 assembly with a wide-tight-wide camera clip range."""

import argparse
import json
import platform
import struct
import sys
from pathlib import Path

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
from van001_p05_synthetic_render import box, sha, texture

SIZE = 384
OFFSETS = (-0.02, -0.002, -0.0005, 0, 0.0005, 0.002, 0.02)
RANGES = {"wide": (0.1, 1000.0), "tight": (3.0, 7.0), "wide_repeat": (0.1, 1000.0)}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def matrix(value):
    return [list(row) for row in value]


def setup(out):
    bpy.ops.object.select_all(action="SELECT")
    bpy.ops.object.delete(use_global=False)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE_NEXT" if bpy.app.version >= (4, 2, 0) else "BLENDER_EEVEE"
    scene.eevee.taa_render_samples = 1
    scene.render.resolution_x = scene.render.resolution_y = SIZE
    scene.render.resolution_percentage = 100
    scene.render.film_transparent = True
    scene.render.dither_intensity = 0
    for prop in scene.render.bl_rna.properties:
        if prop.type == "BOOLEAN" and prop.identifier.startswith("use_stamp") and not prop.is_readonly:
            setattr(scene.render, prop.identifier, False)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0
    scene.view_settings.gamma = 1

    material = bpy.data.materials.new("original_pattern")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    nodes.clear()
    tex = nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(str((out / "synthetic_texture.png").resolve()))
    tex.image.colorspace_settings.name = "sRGB"
    tex.interpolation = "Closest"
    tex.extension = "CLIP"
    emission = nodes.new("ShaderNodeEmission")
    shader_out = nodes.new("ShaderNodeOutputMaterial")
    links.new(emission.outputs["Emission"], shader_out.inputs["Surface"])

    objects = [
        box("base", (-.19, .03, -.27), (1.24, .68, .24), (0, 0, .17), material),
        box("upright", (-.43, .03, .14), (.22, .58, .92), (0, .18, -.11), material),
        box("angled", (.25, -.11, .15), (.78, .24, .31), (.27, -.37, .48), material),
    ]
    uv = nodes.new("ShaderNodeUVMap")
    uv.uv_map = objects[0].data.uv_layers.active.name
    links.new(uv.outputs["UV"], tex.inputs["Vector"])
    for object_index, obj in enumerate(objects):
        attr = obj.data.color_attributes.new(name="diagnostic_face_id", type="FLOAT_COLOR", domain="CORNER")
        for face in obj.data.polygons:
            for loop in face.loop_indices:
                attr.data[loop].color = ((1 + 6 * object_index + face.index) / 32, 0, 0, 1)

    split_uv = nodes.new("ShaderNodeSeparateXYZ")
    links.new(uv.outputs["UV"], split_uv.inputs[0])
    diagnostic = nodes.new("ShaderNodeCombineXYZ")
    for axis in ("X", "Y"):
        encode = nodes.new("ShaderNodeMath")
        encode.operation = "MULTIPLY_ADD"
        encode.inputs[1].default_value = .5
        encode.inputs[2].default_value = .25
        links.new(split_uv.outputs[axis], encode.inputs[0])
        links.new(encode.outputs[0], diagnostic.inputs[axis])
    vertex_color = nodes.new("ShaderNodeVertexColor")
    vertex_color.layer_name = "diagnostic_face_id"
    split_id = nodes.new("ShaderNodeSeparateColor")
    links.new(vertex_color.outputs["Color"], split_id.inputs[0])
    links.new(split_id.outputs["Red"], diagnostic.inputs["Z"])

    lens = bpy.data.cameras.new("ortho")
    lens.type = "ORTHO"
    lens.ortho_scale = 2.5
    camera = bpy.data.objects.new("ortho", lens)
    scene.collection.objects.link(camera)
    scene.camera = camera
    direction = Vector((1, -1, 1)).normalized()
    camera.location = direction * 5
    camera.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    bpy.context.view_layer.update()
    return scene, camera, objects, links, emission.inputs["Color"], (tex.outputs["Color"], diagnostic.outputs[0])


def render(scene, path, links, target, source, diagnostic):
    for link in list(target.links):
        links.remove(link)
    links.new(source, target)
    image = scene.render.image_settings
    image.file_format = "OPEN_EXR" if diagnostic else "PNG"
    image.color_mode = "RGBA"
    image.color_depth = "32" if diagnostic else "8"
    if diagnostic:
        image.exr_codec = "ZIP"
    scene.render.filepath = str(path.resolve())
    require("FINISHED" in bpy.ops.render.render(write_still=True), "Render failed")
    files = {path.name: sha(path.read_bytes())}
    if diagnostic:
        exr = bpy.data.images.load(str(path.resolve()), check_existing=False)
        require(tuple(exr.size) == (SIZE, SIZE) and exr.channels == 4 and exr.is_float, "Float EXR expected")
        values = list(exr.pixels)
        raw = struct.pack(f"<{len(values)}f", *values)
        bpy.data.images.remove(exr)
        buffer_path = path.with_suffix(".bin")
        buffer_path.write_bytes(raw)
        files[buffer_path.name] = sha(raw)
    return files


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    texture(out / "synthetic_texture.png")
    scene, camera, objects, links, target, sources = setup(out)
    origin = camera.location.copy()
    right = camera.matrix_world.to_quaternion() @ Vector((1, 0, 0))
    rows = []
    for index, offset in enumerate(OFFSETS):
        camera.location = origin + right * (offset * 2.5 / 128)
        bpy.context.view_layer.update()
        view = camera.matrix_world.inverted()
        depths = [-(view @ obj.matrix_world @ vertex.co).z for obj in objects for vertex in obj.data.vertices]
        require(3.0 < min(depths) <= max(depths) < 7.0, "Tight interval would clip geometry")
        for label, limits in RANGES.items():
            camera.data.clip_start, camera.data.clip_end = limits
            bpy.context.view_layer.update()
            projection = camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=SIZE, y=SIZE)
            files = render(scene, out / f"{index}_{label}.png", links, target, sources[0], False)
            files.update(render(scene, out / f"{index}_{label}.exr", links, target, sources[1], True))
            rows.append(dict(index=index, offset=offset, range=label, clip_start=camera.data.clip_start,
                             clip_end=camera.data.clip_end, matrix_world=matrix(camera.matrix_world),
                             projection=matrix(projection), mesh_depth_interval=[min(depths), max(depths)], files=files))
    import gpu
    device = {"vendor": gpu.platform.vendor_get(), "renderer": gpu.platform.renderer_get(),
              "api_version": gpu.platform.version_get()}
    result = dict(blender=bpy.app.version_string, engine=scene.render.engine, samples=scene.eevee.taa_render_samples,
                  resolution=[SIZE, SIZE], platform=platform.platform(), device=device, rows=rows,
                  texture_sha256=sha((out / "synthetic_texture.png").read_bytes()),
                  synthetic_renders=2 * len(rows), minecraft_renders=0)
    (out / "manifest.json").write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    run(parser.parse_args(sys.argv[sys.argv.index("--") + 1:]).out)
