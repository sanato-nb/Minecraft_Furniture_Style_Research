"""Compare both camera variants with their pinned stage records and CPU oracle."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image

from van001_p05_clip_range_audit import compare, diagnostic, rgba, value
from van001_p05_coverage_transfer import CAPTURES, MODES, OFFSETS, case_key
from van001_p05_depth_sensitivity import projected_faces
from van001_p05_full_frame_color import TEXTURE, clip_rgba
from van001_p05_triangle_coverage import DIAGONALS, SIZE, coverage, require, screen_vertices

LABELS = ("wide", "tight", "wide_repeat")


def inputs(directory, row, label):
    stem = f"{row['mode']}_{row['index']}_{label}"
    names = {f"{stem}.{suffix}" for suffix in ("png", "exr", "bin")}
    require(set(row["files"]) == names, "Trial file inventory")
    data = {name: (directory / name).read_bytes() for name in names}
    for name, raw in data.items():
        require(sha256(raw).hexdigest() == row["files"][name], f"Trial hash {name}")
    return rgba(data[stem + ".png"]), *diagnostic(data[stem + ".bin"])


def lock_trials(trial, baseline, label):
    require(trial["camera_world"] == baseline["camera_world"], "Camera pose drift")
    require(trial["mesh_depth_interval"] == baseline["mesh_depth_interval"], "Geometry drift")
    projection = trial["projection"]
    fixed = baseline["projection"]
    require(projection[:2] == fixed[:2] and projection[3] == fixed[3], "XY projection drift")
    require((projection[2] != fixed[2]) == (label == "tight"), "Depth projection control")
    near, far = (3, 7) if label == "tight" else (.1, 1000)
    require(abs(trial["clip_start"] - near) < 1e-7 and trial["clip_end"] == far, "Clip range")
    low, high = trial["mesh_depth_interval"]
    require(near < low <= high < far, "Geometry outside clip")


def deviations(capture, expected_face, expected_uv, centers):
    pixels, face, raw = capture
    expected_rgba = clip_rgba(expected_face, expected_uv)
    face_diff = face != expected_face
    color_diff = np.any(expected_rgba != pixels, axis=-1)
    observed_uv = (raw[..., :2].astype(float) - .25) * 2
    sampler_diff = np.any(clip_rgba(face, observed_uv) != pixels, axis=-1)
    counts = {
        "face": int(np.count_nonzero(face_diff)),
        "rgba": int(np.count_nonzero(color_diff)),
        "center_face": int(np.count_nonzero(face_diff & centers)),
        "center_rgba": int(np.count_nonzero(color_diff & centers)),
        "diagnostic_sampler_rgba": int(np.count_nonzero(sampler_diff)),
    }
    examples = [
        {"xy": [int(x), int(y)], "expected_model": {
            "face": int(expected_face[y, x]), "uv": expected_uv[y, x].tolist(),
            "rgba": expected_rgba[y, x].tolist(),
        }, "observed": value(capture, (x, y)), "diagnostic_sampler_match": bool(not sampler_diff[y, x])}
        for y, x in np.argwhere(face_diff | color_diff | sampler_diff)[:16]
    ]
    return counts, examples


def audit(captures, archive_path):
    pin = CAPTURES["camera"]
    require(sha256(archive_path.read_bytes()).hexdigest() == pin["sha256"], "Reference ZIP hash")
    manifest = json.loads((captures / "manifest.json").read_bytes())
    require(manifest["samples"] == 1 and manifest["resolution"] == [SIZE, SIZE], "Renderer settings")
    require(manifest["synthetic_renders"] == 84 and manifest["minecraft_renders"] == 0, "Render counts")
    with Image.open(captures / "synthetic_texture.png") as image:
        require(image.mode == "RGBA" and np.array_equal(np.asarray(image), TEXTURE), "Texture differs")

    expected_cases = {(mode, i) for mode in MODES for i in range(len(OFFSETS))}
    rows = {(case_key(row), row["range"]): row for row in manifest["rows"]}
    require(len(manifest["rows"]) == len(rows) == 42
            and set(rows) == {(key, label) for key in expected_cases for label in LABELS}, "Trial cases")
    py, px = np.mgrid[:SIZE, :SIZE]
    x, y = px + .5, SIZE - py - .5
    centers = (px % 3 == 1) & (py % 3 == 1)
    totals = {}
    cases = []
    with ZipFile(archive_path) as archive:
        require(len(archive.namelist()) == len(set(archive.namelist())) == pin["members"]
                and archive.testzip() is None, "Historical ZIP CRC")
        fixture = json.loads(archive.read("camera.json"))
        require(set(map(case_key, fixture["rows"])) == expected_cases, "Reference cases")
        for row in fixture["rows"]:
            mode, index = key = case_key(row)
            baseline = rows[key, "wide"]
            require(baseline["offset"] == row["offset"] == OFFSETS[index], "Camera offset")
            require(np.max(np.abs(np.asarray(row["camera_world"]) - baseline["camera_world"])) < 1e-6,
                    "Historical camera pose differs")
            old_stem = f"camera_{mode}_{index}"
            old_png, old_uv = (archive.read(n) for n in (old_stem + "_clip.png", old_stem + "_uv.bin"))
            historical = rgba(old_png), *diagnostic(old_uv)
            stacks = {}
            for label in LABELS:
                trial = rows[key, label]
                require(trial["offset"] == baseline["offset"], "Offset drift")
                lock_trials(trial, baseline, label)
                stacks[label] = inputs(captures, trial, label)
            wide, tight, repeat = (stacks[label] for label in LABELS)
            comparisons = {
                "wide_historical": compare(historical, wide), "clip_change": compare(wide, tight),
                "wide_repeat": compare(wide, repeat),
            }
            faces = projected_faces(fixture, row, screen_vertices)
            predicted, _, uv = coverage(faces, x, y, DIAGONALS[0], 256)
            oracle = {}
            samples = {}
            for label in LABELS:
                oracle[label], samples[label] = deviations(stacks[label], predicted, uv, centers)
            for field, counts in comparisons.items():
                totals.setdefault(field, Counter()).update(counts)
            for label, counts in oracle.items():
                totals.setdefault("oracle_" + label, Counter()).update(counts)
            cases.append({"mode": mode, "index": index, "offset": row["offset"],
                          "comparisons": comparisons, "oracle": oracle, "examples": samples})
    return {
        "environment": {k: manifest[k] for k in ("blender", "engine", "platform", "renderer", "samples")},
        "frames_per_condition": 14, "pixels_per_condition": 14 * SIZE * SIZE,
        "reference": pin, "totals": totals, "cases": cases,
        "synthetic_renders": 84, "minecraft_renders": 0,
        "limits": "Separate UV/face shader. Archived CPU world geometry. No hardware depth-buffer readback.",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("captures", "reference", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    report = audit(args.captures, args.reference)
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n")
