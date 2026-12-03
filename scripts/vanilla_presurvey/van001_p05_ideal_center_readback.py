"""Reconstruct the pinned independent 128×128 center oracle without rerendering."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from van001_p05_clip_range_audit import diagnostic, rgba
from van001_p05_coverage_transfer import CAPTURES, case_key
from van001_p05_triangle_coverage import SIZE, require
from van001_p05_variant_depth_audit import LABELS


def check(captures, source, kind):
    pin = CAPTURES[kind]
    case_count = 14 if kind == "camera" else 7
    require(sha256(source.read_bytes()).hexdigest() == pin["sha256"], "Reference ZIP hash")
    totals = {label: Counter() for label in LABELS}
    result = []
    with ZipFile(source) as original:
        require(original.testzip() is None, "Reference ZIP CRC")
        records = json.loads(original.read("summary.json"))["rows"]
        require(len(records) == len({case_key(r) for r in records}) == case_count, "Reference case count")
        ids = {tuple(v): int(k) for k, v in json.loads(original.read("render.json"))["face_ids"].items()}
        for row in records:
            mode, index = case_key(row)
            stem = f"camera_{mode}_{index}" if kind == "camera" else f"stage_{index}"
            capture_stem = f"{mode}_{index}" if kind == "camera" else str(index)
            expected = rgba(original.read(stem + "_clip.png"))[1:SIZE:3, 1:SIZE:3].copy()
            require(sha256(expected.tobytes()).hexdigest() == row["center_rgba_sha256"], "Historical RGBA hash")
            faces, _ = diagnostic(original.read(stem + "_uv.bin"))
            expected_face = faces[1:SIZE:3, 1:SIZE:3].copy()
            for detail in row["details"]:
                x, y = detail["x"], detail["y"]
                require(expected[y, x].tolist() == detail["actual"], "Historical center pixel")
                ideal = detail["ideal"]
                expected[y, x] = ideal["rgba"] if ideal else [0, 0, 0, 0]
                expected_face[y, x] = ids[tuple(ideal["face"])] if ideal else 0
            require(sha256(expected.tobytes()).hexdigest() == row["expected_sha256"], "Independent ideal RGBA hash")
            case = {}
            for label in LABELS:
                base = captures / f"{capture_stem}_{label}"
                frame = rgba(base.with_suffix(".png").read_bytes())[1:SIZE:3, 1:SIZE:3]
                face, raw = diagnostic(base.with_suffix(".bin").read_bytes())
                face = face[1:SIZE:3, 1:SIZE:3]
                uv = (raw[1:SIZE:3, 1:SIZE:3, :2].astype(float) - .25) * 2
                color_diff = np.any(frame != expected, axis=-1)
                face_diff = face != expected_face
                outside = np.any((uv < 0) | (uv > 1), axis=-1) & (face != 0)
                counts = {"rgba": int(color_diff.sum()), "face": int(face_diff.sum()),
                          "diagnostic_uv_outside": int(outside.sum())}
                totals[label].update(counts)
                case[label] = {"counts": counts, "residuals": [
                    {"xy": [int(x), int(y)], "predicted_face": int(expected_face[y, x]), "observed_face": int(face[y, x]),
                     "expected_rgba": expected[y, x].tolist(), "observed_rgba": frame[y, x].tolist(),
                     "diagnostic_uv": uv[y, x].tolist()}
                    for y, x in np.argwhere(color_diff | face_diff | outside)[:16]
                ]}
            result.append({"mode": mode, "index": index, "offset": row["offset"], "conditions": case})
    return {"pixels_per_condition": case_count * 128 * 128, "verified_independent_ideal_rgba_hashes": case_count,
            "totals": totals, "cases": result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("captures", "reference", "output"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--kind", choices=("stage", "camera"), default="camera")
    args = parser.parse_args()
    result = check(args.captures, args.reference, args.kind)
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
