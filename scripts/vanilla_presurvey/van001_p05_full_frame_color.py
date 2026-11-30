"""Audit stored assembly colors against captured UV and CPU geometry, without rendering."""

import argparse
from collections import Counter
from contextlib import closing
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
from PIL import Image

from van001_p05_coverage_transfer import CAPTURES, METHOD_NAMES, OBJECTS, case_key
from van001_p05_synthetic_audit import color
from van001_p05_triangle_coverage import METHODS, SIZE, coverage, require, screen_vertices
from van001_retention_audit import audit as audit_retention

MINECRAFT_SHA = "20db335d3bc69f5b5bd06762d2f17ddb31ef5d7a96fd9255afd37735809421c4"
TEXTURE = np.array([list(color(x, y)) for y in range(8) for x in range(8)], dtype=np.uint8).reshape(8, 8, 4)


def clip_rgba(face, uv):
    """Apply the fixture's nearest 8×8 texture and CLIP bounds."""
    cols = np.clip(np.floor(uv[..., 0] * 8), 0, 7).astype(int)
    rows = np.clip(np.floor((1 - uv[..., 1]) * 8), 0, 7).astype(int)
    rgba = TEXTURE[rows, cols]
    rgba[np.any((uv < 0) | (uv >= 1), axis=-1)] = (0, 0, 0, 255)
    rgba[face == 0] = 0
    return rgba


def decode(raw):
    with Image.open(BytesIO(raw)) as png:
        require(png.format == "PNG" and png.mode == "RGBA", "RGBA PNG required")
        return np.asarray(png)


def audit_assembly(path, kind):
    source = CAPTURES[kind]
    require(sha256(path.read_bytes()).hexdigest() == source["sha256"], "ZIP SHA-256")
    y, x = np.mgrid[:SIZE, :SIZE]
    center = (x % 3 == 1) & (y % 3 == 1)
    regions = {"center": center, "other": ~center}
    totals = Counter()
    cases = []
    with ZipFile(path) as archive:
        inventory = archive.namelist()
        require(len(inventory) == len(set(inventory)) == source["members"], "ZIP inventory")
        require(archive.testzip() is None, "ZIP CRC")
        fixture = json.loads(archive.read(f"{kind}.json"))
        texture = decode(archive.read("synthetic_texture.png"))
        require(np.array_equal(texture, TEXTURE), "Fixture texture mismatch")
        for entry in fixture["rows"]:
            mode, index = case_key(entry)
            stem = f"stage_{index}" if kind == "stage" else f"camera_{mode}_{index}"
            png_name, uv_name = f"{stem}_clip.png", f"{stem}_uv.bin"
            png_raw, uv_raw = (archive.read(name) for name in (png_name, uv_name))
            require(sha256(png_raw).hexdigest() == entry["files"][png_name], "PNG hash")
            require(sha256(uv_raw).hexdigest() == entry["files"][uv_name], "UV hash")
            actual = decode(png_raw)
            require(actual.shape == (SIZE, SIZE, 4), "PNG dimensions")
            capture = np.frombuffer(uv_raw, dtype="<f4").reshape(SIZE, SIZE, 4)[::-1]
            require(np.isfinite(capture).all(), "Nonfinite UV capture")
            observed_id = np.where(capture[..., 3] > 0.5, np.rint(capture[..., 2] * 32), 0).astype(int)
            require(np.isin(observed_id, np.arange(19)).all(), "Unrecognized face ID")
            observed_uv = (capture[..., :2].astype(float) - 0.25) * 2
            captured_rgba = clip_rgba(observed_id, observed_uv)
            matches_uv = np.all(captured_rgba == actual, axis=-1)
            capture_differences = [
                {"xy": [int(px), int(py)], "face": int(observed_id[py, px]),
                 "uv": observed_uv[py, px].tolist(), "sampled_rgba": captured_rgba[py, px].tolist(),
                 "actual_rgba": actual[py, px].tolist()}
                for py, px in np.argwhere(~matches_uv)
            ]

            faces = {}
            for obj in fixture["objects"]:
                screen = screen_vertices(obj["world_vertices"], entry["camera_world"], entry["projection"])
                for face in obj["faces"]:
                    number = 1 + 6 * OBJECTS.index(obj["name"]) + face["index"]
                    faces[number] = screen[face["vertices"]], np.asarray(face["uv"])
            require(set(faces) == set(range(1, 19)), "Projected face IDs")

            counts = {
                "pixels": int(x.size),
                "opaque_black_png": int(np.count_nonzero(np.all(actual == (0, 0, 0, 255), axis=-1))),
                "captured_uv_rgba_mismatch": int(np.count_nonzero(~matches_uv)),
            }
            grid_differences = []
            for method in METHOD_NAMES:
                chosen, _, uv = coverage(faces, x + 0.5, SIZE - y - 0.5, *METHODS[method])
                expected = clip_rgba(chosen, uv)
                face_diff = chosen != observed_id
                rgba_diff = np.any(expected != actual, axis=-1)
                for region, mask in regions.items():
                    tests = {
                        "face_mismatch": face_diff,
                        "face_mismatch_rgba_equal": face_diff & ~rgba_diff,
                        "rgba_mismatch": rgba_diff,
                        "rgba_mismatch_face_equal": rgba_diff & ~face_diff,
                    }
                    for metric, condition in tests.items():
                        counts[f"{method}.{region}.{metric}"] = int(np.count_nonzero(mask & condition))
                if method == "nearest_1_over_256":
                    grid_differences = [
                        {"xy": [int(px), int(py)], "model_face": int(chosen[py, px]),
                         "observed_face": int(observed_id[py, px]), "model_uv": uv[py, px].tolist(),
                         "observed_uv": observed_uv[py, px].tolist(), "model_rgba": expected[py, px].tolist(),
                         "actual_rgba": actual[py, px].tolist()}
                        for py, px in np.argwhere(face_diff | rgba_diff)
                    ]
            totals.update(counts)
            cases.append({"mode": mode, "index": index, "offset": entry["offset"],
                          "counts": counts, "grid_differences": grid_differences,
                          "captured_uv_color_differences": capture_differences})
    return {"source": source, "totals": dict(totals), "cases": cases}


def audit_minecraft(path):
    retention = audit_retention(path, MINECRAFT_SHA)
    with ZipFile(path) as archive, TemporaryDirectory() as temp:
        db_file = Path(temp) / "fixture.sqlite"
        db_file.write_bytes(archive.read("fixture.sqlite"))
        with closing(sqlite3.connect(db_file.as_uri() + "?mode=ro", uri=True)) as conn:
            result = conn.execute("""
                SELECT c.planned_object_kind, c.camera_json, o.generation_status, o.reason,
                       v.status, v.actual_json, e.locator
                FROM render_case c
                JOIN render_output o ON o.scope_id = c.scope_id AND o.case_id = c.case_id
                JOIN validation_result v ON v.scope_id = c.scope_id AND v.result_id = c.unit_id
                     AND v.attempt_id = o.attempt_id
                LEFT JOIN evidence_item e ON e.evidence_id = o.png_evidence_id
                ORDER BY c.unit_id
            """).fetchall()
        require(len(result) == 128 and retention["verdicts"] == {"HOLD": 128}, "Slot denominator")
        counts = Counter()
        groups = Counter()
        source_paths = set()
        images = []
        for kind, camera_raw, status, reason, verdict, payload_raw, png_loc in result:
            slot = json.loads(payload_raw)["render_inputs"]["slot"]
            require(json.loads(camera_raw)["view"] == slot["view"] and verdict == "HOLD", "Slot identity")
            counts[reason] += 1
            groups[(kind, reason)] += 1
            source_paths.add(slot["path"])
            require((png_loc is not None) == (status == "GENERATED"), "PNG linkage")
            if png_loc:
                raw = archive.read(png_loc)
                rgba = decode(raw)
                require(rgba.shape == (256, 256, 4), "Historical PNG size")
                images.append({"path": slot["path"], "view": slot["view"], "sha256": sha256(raw).hexdigest(),
                               "opaque_pixels": int(np.count_nonzero(rgba[..., 3] == 255))})
        require(len(images) == 2, "Historical PNG denominator")
    return {"artifact": 15347491158, "zip_sha256": MINECRAFT_SHA, "slots": len(result),
            "source_paths": len(source_paths), "reasons": dict(counts), "groups": [
                {"kind": kind, "reason": reason, "slots": count} for (kind, reason), count in sorted(groups.items())
            ], "images": images, "accuracy_verdicts": retention["verdicts"]}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("stage_zip", "camera_zip", "minecraft_zip", "output"):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()

    test_uv = np.array([[0.01, 0.01], [0.14, 0.01], [1.01, 0.01], [0.01, 0.01]])
    require(clip_rgba(np.array([1, 1, 1, 0]), test_uv).tolist() == [
        list(color(0, 7)), list(color(1, 7)), [0, 0, 0, 255], [0, 0, 0, 0]
    ], "Sampler regression")

    report = {"stage": audit_assembly(args.stage_zip, "stage"),
              "camera": audit_assembly(args.camera_zip, "camera"),
              "minecraft": audit_minecraft(args.minecraft_zip), "new_renders": 0,
              "p05": "PARTIAL_READ_ONLY", "11b": "BLOCKED",
              "limits": ["Fixed assembly scene and existing 384x384 captures only.",
                         "UV capture uses a separate diagnostic material. Color reproduction is not an independent geometry oracle.",
                         "Original 128 historical verdicts are read only."]}
    args.output.write_text(json.dumps(report, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
