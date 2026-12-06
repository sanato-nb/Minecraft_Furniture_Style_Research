"""Author two fixed display models and a nearest-neighbor pixel atlas for each."""
from collections import Counter
from itertools import combinations, product
from pathlib import Path
import json

from PIL import Image

OUT = Path(__file__).resolve().parent
SIZE = 64
FACES = {"north": (0, 1), "south": (0, 1), "west": (2, 1),
         "east": (2, 1), "up": (0, 2), "down": (0, 2)}

table = [
    ("plank top", "plank", (1, 11, 1), (15, 13, 15)),
    ("front apron", "apron", (2, 9, 2), (14, 11, 4)),
    ("rear apron", "apron", (2, 9, 12), (14, 11, 14)),
    ("left apron", "apron", (2, 9, 4), (4, 11, 12)),
    ("right apron", "apron", (12, 9, 4), (14, 11, 12)),
]
table += [
    (f"leg {x},{z}", "leg", (x, 0, z), (x + 2, 9, z + 2))
    for x, z in product((2, 12), repeat=2)
]
washer = [
    ("gray plinth", "base", (2, 0, 2), (14, 1, 14)),
    ("pale case", "case", (2, 1, 2), (14, 12, 14)),
    ("top loading lid", "lid", (2, 12, 2), (14, 13, 12)),
    ("rear control panel", "controls", (2, 12, 12), (14, 15, 14)),
]


def tint(rgb, amount):
    return tuple(max(0, min(255, c + amount)) for c in rgb) + (255,)


def texture_pixel(material, side, u, v, width, height):
    if material == "plank":
        if side == "up":
            stripe = [2, 2, -13, -1, -1, -12, 6][v % 7]
            return tint((117, 83, 48), stripe + int((u + 3 * v) % 11 == 0) * 5)
        if side == "down":
            return tint((86, 60, 37), 0)
        return tint((111, 77, 43), 7 if v == 0 else -7)
    if material == "apron":
        return tint((80, 53, 30), 5 if v == 0 else -5)
    if material == "leg":
        return tint((102, 71, 40), 5 if u == 0 else -3)
    if material == "base":
        return tint((86, 87, 84), 4 if side == "up" else 0)
    if material == "case":
        return tint((195, 194, 182), -6 if v == height - 1 else 3 if u == 0 else 0)
    if material == "lid":
        if side == "up":
            seam = (u in (1, width - 2) and 1 <= v < height - 1
                    or v in (1, height - 2) and 1 <= u < width - 1)
            return tint((221, 220, 208), -32 if seam else 4)
        return tint((198, 196, 185), 4)
    if side in ("north", "up") and v == 0 and u in (2, 3, 8, 9):
        return tint((82, 143, 156) if u < 5 else (176, 92, 47), 0)
    return tint((57, 56, 54), 9 if v == 0 else 0)


def encode(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def build(model_id, boxes):
    atlas = Image.new("RGBA", (SIZE, SIZE))
    u, v, shelf = 0, 0, 0
    elements, evidence = [], []
    for name, material, low, high in boxes:
        faces = {}
        for side, (axis_u, axis_v) in FACES.items():
            width, height = high[axis_u] - low[axis_u], high[axis_v] - low[axis_v]
            if u + width + 2 > SIZE:
                u, v, shelf = 0, v + shelf, 0
            assert v + height + 2 <= SIZE, (model_id, name, side)
            for x, y in product(range(-1, width + 1), range(-1, height + 1)):
                color = texture_pixel(material, side, min(max(x, 0), width - 1),
                                      min(max(y, 0), height - 1), width, height)
                atlas.putpixel((u + x + 1, v + y + 1), color)
            rectangle = [u + 1, v + 1, u + 1 + width, v + 1 + height]
            uv = [coord * 16 / SIZE for coord in rectangle]
            faces[side] = {"uv": uv, "texture": "#all"}
            assert ((uv[2] - uv[0]) * SIZE / 16, (uv[3] - uv[1]) * SIZE / 16) == (width, height)
            assert atlas.crop(rectangle).getchannel("A").getextrema() == (255, 255)
            evidence.append(dict(part=name, face=side, atlas_px=rectangle, face_units=[width, height],
                                 density=[1, 1], uv16=uv, rotation=0))
            u += width + 2
            shelf = max(shelf, height + 2)
        elements.append({"name": name, "from": list(low), "to": list(high), "faces": faces})
    assert all(0 <= a < b <= 16 for _, _, low, high in boxes for a, b in zip(low, high))
    for (_, _, low, high), (_, _, other_low, other_high) in combinations(boxes, 2):
        assert not all(max(a, c) < min(b, d) for a, b, c, d in zip(low, high, other_low, other_high))
    atlas.save(OUT / "textures" / f"{model_id}.png")
    encode(OUT / "models" / f"{model_id}.json",
           {"ambientocclusion": True, "textures": {"all": f"worktrial:block/{model_id}", "particle": "#all"},
            "elements": elements})
    encode(OUT / "uv" / f"{model_id}.json",
           {"atlas_size": [SIZE, SIZE], "face_count": len(evidence), "faces": evidence})
    print(json.dumps({"model": model_id, "boxes": len(boxes), "validated_faces": len(evidence),
                      "material_counts": dict(Counter(b[1] for b in boxes)),
                      "non_overlapping_volumes": True, "within_single_block": True}))


build("medium_table", table)
build("washing_machine", washer)
