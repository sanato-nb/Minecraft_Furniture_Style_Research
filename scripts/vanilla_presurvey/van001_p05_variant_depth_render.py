"""Render the two previously recorded camera bases with one clipping candidate."""

import argparse
import json
import math
import platform
import sys
from pathlib import Path

from mathutils import Vector
sys.path.insert(0, str(Path(__file__).resolve().parent))

from van001_p05_clip_range_render import OFFSETS, RANGES, SIZE, matrix, render, require, setup, texture


def run(out):
    out.mkdir(parents=True, exist_ok=False)
    texture(out / "synthetic_texture.png")
    scene, camera, objects, links, target, sources = setup(out)
    import bpy
    import gpu

    origin = camera.location.copy()
    right = camera.matrix_world.to_quaternion() @ Vector((1, 0, 0))
    theta, phi = math.acos(1 / math.sqrt(3)), math.pi / 4
    a, b = math.cos(phi / 2), math.sin(phi / 2)
    c, s = math.cos(theta / 2), math.sin(theta / 2)
    rows = []
    for mode in ("analytic_euler", "analytic_quaternion"):
        if mode == "analytic_euler":
            camera.rotation_mode = "XYZ"
            camera.rotation_euler = (theta, 0, phi)
        else:
            camera.rotation_mode = "QUATERNION"
            camera.rotation_quaternion = (a * c, a * s, b * s, b * c)
        for index, offset in enumerate(OFFSETS):
            camera.location = origin + right * (offset * 2.5 / 128)
            bpy.context.view_layer.update()
            view = camera.matrix_world.inverted()
            depths = [-(view @ obj.matrix_world @ v.co).z for obj in objects for v in obj.data.vertices]
            interval = [min(depths), max(depths)]
            require(3 < interval[0] <= interval[1] < 7, "Clipped geometry")
            for label, limits in RANGES.items():
                camera.data.clip_start, camera.data.clip_end = limits
                bpy.context.view_layer.update()
                projection = camera.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(), x=SIZE, y=SIZE)
                stem = f"{mode}_{index}_{label}"
                files = render(scene, out / (stem + ".png"), links, target, sources[0], False)
                files.update(render(scene, out / (stem + ".exr"), links, target, sources[1], True))
                rows.append(dict(mode=mode, index=index, offset=offset, range=label,
                                 clip_start=camera.data.clip_start, clip_end=camera.data.clip_end,
                                 camera_world=matrix(camera.matrix_world), projection=matrix(projection),
                                 mesh_depth_interval=interval, files=files))
    try:
        device_renderer = gpu.platform.renderer_get()
    except SystemError as error:
        device_renderer = f"unavailable: {error}"
    (out / "manifest.json").write_text(json.dumps(dict(
        blender=bpy.app.version_string, engine=scene.render.engine, platform=platform.platform(),
        renderer=device_renderer, samples=scene.eevee.taa_render_samples,
        resolution=[SIZE, SIZE], synthetic_renders=2 * len(rows), minecraft_renders=0, rows=rows,
    ), indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    run(parser.parse_args(sys.argv[sys.argv.index("--") + 1:]).out)
