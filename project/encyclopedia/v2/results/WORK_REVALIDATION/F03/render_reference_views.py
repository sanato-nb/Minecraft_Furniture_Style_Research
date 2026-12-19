"""Use TV001 unchanged for a front-quarter comparison camera and neutral fill."""
import argparse
from hashlib import sha1
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys

import bpy

parser = argparse.ArgumentParser()
parser.add_argument("renderer", type=Path)
args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
raw = args.renderer.read_bytes()
assert sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest() == "81c243c092b41e8a540cf0f70fe3634a9c1b3b0b"
spec = spec_from_file_location("tv001_renderer", args.renderer)
renderer = module_from_spec(spec)
spec.loader.exec_module(renderer)
out = Path(__file__).resolve().parent
camera = renderer.setup()
renderer.DIRECTIONS["front_quarter"] = (-2.2, 2.7, 2.0)
renderer.camera_at(camera, "front_quarter")
fill_data = bpy.data.lights.new("comparison fill", "AREA")
fill_data.energy = 210
fill_data.size = 4
fill = bpy.data.objects.new("comparison fill", fill_data)
bpy.context.collection.objects.link(fill)
fill.location = (-2, 3, 4)
fill.rotation_euler = (-fill.location).to_track_quat("-Z", "Y").to_euler()
for name in ("medium_table", "washing_machine"):
    renderer.reset_scene()
    model = json.loads((out / "models" / f"{name}.json").read_bytes())
    texture = out / "textures" / f"{name}.png"
    for index, element in enumerate(model["elements"]):
        element["faces"] = {side: {**face, "png": str(texture)} for side, face in element["faces"].items()}
        renderer.make_element(element, {"x": 0, "y": 0, "uvlock": False}, index)
    bpy.context.scene.render.filepath = str(out / "renders" / name / "front_quarter.png")
    bpy.ops.render.render(write_still=True)
