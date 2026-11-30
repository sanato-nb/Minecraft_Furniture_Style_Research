"""Compare the fixed P05 coverage model with original and full-frame captures."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image

from van001_p05_triangle_coverage import (
    ARTIFACT as CAMERA_ARTIFACT,
    METHODS,
    MODES,
    SIZE,
    ZIP_SHA as CAMERA_SHA,
    coverage,
    require,
    screen_vertices,
)

CAPTURES = {
    "stage": {
        "artifact": 15393669556,
        "sha256": "43c580108b071ec2f74634d9fc270cde428bdd5e04406a39458049c6b35b7f5d",
        "members": 33,
        "modes": ("baseline",),
        "actions": 46452511727,
    },
    "camera": {
        "artifact": CAMERA_ARTIFACT,
        "sha256": CAMERA_SHA,
        "members": 54,
        "modes": MODES,
        "actions": 46454524243,
    },
}
OFFSETS = (-0.02, -0.002, -0.0005, 0, 0.0005, 0.002, 0.02)
METHOD_NAMES = ("continuous_02", "nearest_1_over_256")
OBJECTS = ("base", "upright", "angled")


def outside(uv):
    return np.any((uv < 0) | (uv > 1), axis=2)


def compare_region(region, predicted, observed, predicted_uv, observed_uv):
    face_diff = region & (predicted != observed)
    same_face = region & (predicted == observed) & (observed != 0)
    observed_outside = outside(observed_uv)
    predicted_outside = outside(predicted_uv)
    uv_delta = np.abs(predicted_uv[same_face] - observed_uv[same_face])
    yx = np.argwhere(face_diff)
    return {
        "samples": int(np.count_nonzero(region)),
        "face_mismatches": len(yx),
        "silhouette_mismatches": int(np.count_nonzero(face_diff & ((predicted == 0) | (observed == 0)))),
        "same_visible_face": int(np.count_nonzero(same_face)),
        "observed_outside_uv": int(np.count_nonzero(region & (observed != 0) & observed_outside)),
        "outside_uv_agree_on_same_face": int(np.count_nonzero(same_face & observed_outside & predicted_outside)),
        "outside_uv_only_observed_on_same_face": int(
            np.count_nonzero(same_face & observed_outside & ~predicted_outside)
        ),
        "outside_uv_only_predicted_on_same_face": int(
            np.count_nonzero(same_face & predicted_outside & ~observed_outside)
        ),
        "max_abs_uv_delta_on_same_face": float(np.max(uv_delta)) if uv_delta.size else None,
        "first_face_mismatches": [
            {"xy": [int(x), int(y)], "predicted_id": int(predicted[y, x]), "observed_id": int(observed[y, x])}
            for y, x in yx[:8]
        ],
    }


def case_key(row):
    return row.get("mode", "baseline"), row["index"]


def audit_capture(archive, kind):
    source = CAPTURES[kind]
    digest = sha256(archive.read_bytes()).hexdigest()
    require(digest == source["sha256"], f"{kind} ZIP SHA-256")
    py, px = np.mgrid[:SIZE, :SIZE]
    x, y = px + 0.5, SIZE - py - 0.5
    center = (px % 3 == 1) & (py % 3 == 1)
    regions = {"center": center, "other_pixels": ~center}
    expected_cases = {(mode, i) for mode in source["modes"] for i in range(len(OFFSETS))}
    rows = []
    with ZipFile(archive) as inputs:
        members = inputs.namelist()
        require(len(members) == len(set(members)) == source["members"], f"{kind} ZIP member count")
        require(inputs.testzip() is None, f"{kind} ZIP CRC")
        fixture = json.loads(inputs.read(f"{kind}.json"))
        summary = json.loads(inputs.read("summary.json"))
        render = json.loads(inputs.read("render.json"))
        require(fixture["resolution"] == [SIZE, SIZE] and fixture["scale"] == 3, "Resolution")
        require(fixture["samples"] == 1 and tuple(fixture["offsets"]) == OFFSETS, "Offset or sample count")
        for data in (fixture, summary):
            keys = [case_key(row) for row in data["rows"]]
            require(len(keys) == len(expected_cases) and set(keys) == expected_cases, "Fixture case identities")
        prior = {case_key(row): row for row in summary["rows"]}
        names = {int(code): face for code, face in render["face_ids"].items()}
        require(set(names) == set(range(1, 19)), "Face IDs")
        require([obj["name"] for obj in fixture["objects"]] == list(OBJECTS), "Fixture objects")

        for case in fixture["rows"]:
            mode, index = case_key(case)
            recorded = prior[mode, index]
            require(case["offset"] == recorded["offset"] == OFFSETS[index], "Case offset")
            stem = f"stage_{index}" if kind == "stage" else f"camera_{mode}_{index}"
            expected_files = {f"{stem}_clip.png", f"{stem}_uv.exr", f"{stem}_uv.bin"}
            require(set(case["files"]) == expected_files, "Case member names")
            files = {name: inputs.read(name) for name in expected_files}
            require(
                all(sha256(data).hexdigest() == case["files"][name] for name, data in files.items()),
                "Case member SHA-256",
            )
            floats = np.frombuffer(files[f"{stem}_uv.bin"], dtype="<f4").reshape(SIZE, SIZE, 4)[::-1]
            require(np.isfinite(floats).all(), "Diagnostic buffer contains nonfinite values")
            observed = np.where(floats[:, :, 3] > 0.5, np.rint(floats[:, :, 2] * 32), 0).astype(int)
            require(np.isin(observed, [0, *names]).all(), "Unknown observed face ID")
            observed_uv = (floats[:, :, :2].astype(float) - 0.25) * 2
            with Image.open(BytesIO(files[f"{stem}_clip.png"])) as png:
                require(png.format == "PNG" and png.mode == "RGBA" and png.size == (SIZE, SIZE), "PNG format")
                rgba = np.asarray(png)
            require(sha256(rgba[center].tobytes()).hexdigest() == recorded["center_rgba_sha256"], "Center RGBA hash")

            faces = {}
            for obj in fixture["objects"]:
                points = screen_vertices(obj["world_vertices"], case["camera_world"], case["projection"])
                for face in obj["faces"]:
                    code = 1 + 6 * OBJECTS.index(obj["name"]) + face["index"]
                    require(code not in faces and names[code][0] == obj["name"], "Face mapping")
                    faces[code] = points[face["vertices"]], np.asarray(face["uv"])
            require(set(faces) == set(names), "Projected face IDs")

            results = {}
            for method in METHOD_NAMES:
                prediction, _, uv = coverage(faces, x, y, *METHODS[method])
                results[method] = {
                    name: compare_region(region, prediction, observed, uv, observed_uv)
                    for name, region in regions.items()
                }
            rows.append({"mode": mode, "offset": case["offset"], "index": index, "methods": results})

    totals = {}
    for method in METHOD_NAMES:
        totals[method] = {}
        for name in regions:
            values = [row["methods"][method][name] for row in rows]
            totals[method][name] = {
                key: sum(value[key] for value in values)
                for key in values[0]
                if isinstance(values[0][key], int)
            }
            totals[method][name]["max_abs_uv_delta_on_same_face"] = max(
                value["max_abs_uv_delta_on_same_face"] for value in values
            )
    return {
        "source": source,
        "hashed_members": 3 * len(rows),
        "face_ids": names,
        "totals": totals,
        "rows": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage_zip", type=Path)
    parser.add_argument("camera_zip", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    report = {
        "status": "HOLD_UV_EDGE",
        "P05": "PARTIAL_READ_ONLY",
        "research_11B": "BLOCKED",
        "new_renders": 0,
        "limits": [
            "Reuses the 1/256-pixel nearest-even model from ccab39ad without parameter fitting.",
            "The stage cases use the same scene and offsets with the original camera.",
            "Coordinates are zero-based from the top left of the full 384x384 frame.",
            "Face and UV observations come from a separate diagnostic shader's float buffer.",
            "EXR member hashes are checked. This script compares buffer values and does not decode EXR.",
            "UV threshold comparisons use exact endpoints 0 and 1, with no tolerance.",
        ],
        "stage": audit_capture(args.stage_zip, "stage"),
        "camera": audit_capture(args.camera_zip, "camera"),
    }
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
