"""Check the saved model, atlas and rendered PNGs independently of their generator."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from PIL import Image

root = Path(__file__).resolve().parents[1]
directions = {"north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1),
              "up": (0, 2), "down": (0, 2)}
views = "north south east west up iso front_quarter_initial front_quarter".split()


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


report = []
for name in ("medium_table", "washing_machine"):
    model_file = root / "models" / f"{name}.json"
    atlas_file = root / "textures" / f"{name}.png"
    layout_file = root / "uv" / f"{name}.json"
    model = json.loads(model_file.read_bytes())
    layout = json.loads(layout_file.read_bytes())
    atlas = Image.open(atlas_file)
    assert atlas.mode == "RGBA" and list(atlas.size) == layout["atlas_size"] == [64, 64]
    assert model["textures"]["all"] == f"worktrial:block/{name}"
    actual = {}
    contacts = []
    for element in model["elements"]:
        lo, hi = element["from"], element["to"]
        assert all(0 <= a < b <= 16 for a, b in zip(lo, hi))
        assert set(element["faces"]) == set(directions)
        for side, face in element["faces"].items():
            assert face["texture"] == "#all" and face.get("rotation", 0) == 0
            assert all(0 <= u <= 16 for u in face["uv"])
            u, v, right, bottom = [int(value * 4) for value in face["uv"]]
            assert [u / 4, v / 4, right / 4, bottom / 4] == face["uv"]
            axis_u, axis_v = directions[side]
            assert right - u == hi[axis_u] - lo[axis_u]
            assert bottom - v == hi[axis_v] - lo[axis_v]
            assert atlas.crop((u, v, right, bottom)).getchannel("A").getextrema() == (255, 255)
            actual[(element["name"], side)] = [u, v, right, bottom]
    assert {(row["part"], row["face"]): row["atlas_px"] for row in layout["faces"]} == actual
    assert len(actual) == layout["face_count"]
    for a, b in combinations(model["elements"], 2):
        overlap = [min(hi_a, hi_b) - max(lo_a, lo_b)
                   for lo_a, hi_a, lo_b, hi_b in zip(a["from"], a["to"], b["from"], b["to"])]
        assert not all(x > 0 for x in overlap)
        if min(overlap) == 0 and overlap.count(0) == 1:
            contacts.append([a["name"], b["name"]])
    receipts = {}
    for view in views:
        path = root / "renders" / name / f"{view}.png"
        with Image.open(path) as image:
            assert image.size == (256, 256) and image.mode == "RGBA"
            alpha = image.getchannel("A")
            assert alpha.getextrema() == (0, 255)
            bounds = alpha.getbbox()
            assert all(0 < n < 256 for n in bounds)
            receipts[view] = {"alpha_bounds": bounds, "sha256": digest(path)}
    report.append(dict(model=name, model_sha256=digest(model_file), atlas_sha256=digest(atlas_file),
                       layout_sha256=digest(layout_file), faces_checked=len(actual), contacts=contacts,
                       rendered_png=receipts))
print(json.dumps(report, indent=2))
