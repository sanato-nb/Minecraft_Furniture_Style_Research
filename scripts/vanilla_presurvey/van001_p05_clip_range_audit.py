"""Compare paired P05 clip-range captures and an optional historical stage ZIP."""

import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image

from van001_p05_coverage_transfer import CAPTURES, OFFSETS
from van001_p05_triangle_coverage import SIZE, require


def rgba(source):
    with Image.open(BytesIO(source)) as image:
        require(image.format == "PNG" and image.mode == "RGBA" and image.size == (SIZE, SIZE), "RGBA PNG")
        return np.asarray(image)


def diagnostic(raw):
    values = np.frombuffer(raw, dtype="<f4").reshape(SIZE, SIZE, 4)[::-1]
    require(np.isfinite(values).all(), "Nonfinite diagnostic values")
    face = np.where(values[..., 3] > .5, np.rint(values[..., 2] * 32), 0).astype(np.uint8)
    require(np.all(face <= 18), "Unexpected face ID")
    return face, values


def compare(first, second):
    f_png, f_id, f_raw = first
    s_png, s_id, s_raw = second
    return {
        "rgba_pixels": int(np.count_nonzero(np.any(f_png != s_png, axis=-1))),
        "face_pixels": int(np.count_nonzero(f_id != s_id)),
        "silhouette_pixels": int(np.count_nonzero((f_id != 0) != (s_id != 0))),
        "diagnostic_float_pixels": int(np.count_nonzero(np.any(f_raw != s_raw, axis=-1))),
    }


def value(stack, xy):
    x, y = xy
    png, ids, raw = stack
    return {"face": int(ids[y, x]), "rgba": png[y, x].tolist(),
            "uv": ((raw[y, x, :2].astype(float) - .25) * 2).tolist()}


def audit(output, reference, targets_path):
    source = None
    historical = {}
    if reference:
        source = CAPTURES["stage"]
        require(sha256(reference.read_bytes()).hexdigest() == source["sha256"], "Stage ZIP SHA-256")
        with ZipFile(reference) as archive:
            require(archive.testzip() is None, "Stage ZIP CRC")
            for index in range(len(OFFSETS)):
                hist_rgba = rgba(archive.read(f"stage_{index}_clip.png"))
                historical[index] = (hist_rgba, *diagnostic(archive.read(f"stage_{index}_uv.bin")))

    manifest = json.loads((output / "manifest.json").read_bytes())
    texture = (output / "synthetic_texture.png").read_bytes()
    require(sha256(texture).hexdigest() == manifest["texture_sha256"], "Texture SHA-256")
    require(manifest["resolution"] == [SIZE, SIZE] and manifest["samples"] == 1, "Render setup")
    require(manifest["synthetic_renders"] == 42 and manifest["minecraft_renders"] == 0, "Render count")
    rows = {(r["index"], r["range"]): r for r in manifest["rows"]}
    labels = ("wide", "tight", "wide_repeat")
    require(len(manifest["rows"]) == 21 and set(rows) == {(i, s) for i in range(7) for s in labels}, "Trial set")
    targets = json.loads(targets_path.read_bytes())["stage"]["rows"]
    require([r["index"] for r in targets] == list(range(7)), "Known cases")
    totals = {"clip_change": Counter(), "wide_repeat": Counter()}
    if reference:
        totals["historical_wide"] = Counter()
    cases = []
    for index, offset in enumerate(OFFSETS):
        groups = {}
        for label in labels:
            row = rows[index, label]
            require(row["offset"] == offset, "Position changed")
            require(row["matrix_world"] == rows[index, "wide"]["matrix_world"], "Camera pose changed")
            require(row["mesh_depth_interval"] == rows[index, "wide"]["mesh_depth_interval"], "Geometry changed")
            require(row["clip_start"] < row["mesh_depth_interval"][0]
                    <= row["mesh_depth_interval"][1] < row["clip_end"], "Geometry clipping")
            expected = (3, 7) if label == "tight" else (.1, 1000)
            require(abs(row["clip_start"] - expected[0]) < 1e-7 and row["clip_end"] == expected[1], "Clip range")
            expected_projection = rows[index, "wide"]["projection"]
            projection = row["projection"]
            require(projection[:2] == expected_projection[:2] and projection[3] == expected_projection[3], "XY projection changed")
            require((projection[2] != expected_projection[2]) == (label == "tight"), "Depth projection control")
            stem = f"{index}_{label}"
            require(set(row["files"]) == {f"{stem}.png", f"{stem}.exr", f"{stem}.bin"}, "File set")
            files = {name: (output / name).read_bytes() for name in row["files"]}
            require(all(sha256(data).hexdigest() == row["files"][name] for name, data in files.items()), "Capture SHA-256")
            groups[label] = (rgba(files[stem + ".png"]), *diagnostic(files[stem + ".bin"]))

        wide, tight, repeat = (groups[k] for k in labels)
        comparisons = {"clip_change": compare(wide, tight), "wide_repeat": compare(wide, repeat)}
        if reference:
            comparisons["historical_wide"] = compare(historical[index], wide)
        for name, data in comparisons.items():
            totals[name].update(data)
        observed = []
        require(targets[index]["offset"] == offset, "Known offset")
        for point in targets[index]["baseline_face_mismatch_details"]:
            xy = point["xy"]
            row = {label: value(groups[label], xy) for label in labels}
            observed.append(dict(xy=xy, model_face=point["baseline_face"], historical_face=point["observed_face"],
                                 observations=row))
        changed = (wide[1] != tight[1]) | np.any(wide[0] != tight[0], axis=-1)
        examples = [{"xy": [int(x), int(y)], "wide": value(wide, (x, y)), "tight": value(tight, (x, y))}
                    for y, x in np.argwhere(changed)[:8]]
        cases.append(dict(index=index, offset=offset, comparisons=comparisons, historical_targets=observed,
                          clip_change_examples=examples))
    report = {
        "environment": {k: manifest[k] for k in ("blender", "engine", "samples", "resolution", "platform", "device")},
        "baseline_reference": source,
        "pixels_per_comparison": len(OFFSETS) * SIZE * SIZE,
        "synthetic_renders": manifest["synthetic_renders"],
        "minecraft_renders": manifest["minecraft_renders"],
        "totals": {name: dict(counters) for name, counters in totals.items()},
        "cases": cases,
        "limitations": ["EXR face/UV values are a shader diagnostic, not a hardware depth-buffer readback.",
                        "The experiment applies only to the rendered procedural assembly and the recorded environment."],
    }
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("captures", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--reference-stage", type=Path)
    parser.add_argument("--targets", type=Path, default=Path(
        "project/research_scope/vanilla/VAN001/PREFLIGHT_P05_DEPTH_SENSITIVITY_AUDIT.json"
    ))
    args = parser.parse_args()
    result = audit(args.captures, args.reference_stage, args.targets)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")
