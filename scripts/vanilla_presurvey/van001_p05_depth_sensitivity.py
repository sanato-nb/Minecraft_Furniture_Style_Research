"""Check two-sided face coverage and depth quantization in existing P05 captures."""

import argparse
from collections import Counter
from functools import partial
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np

from van001_p05_coverage_transfer import CAPTURES, OBJECTS, OFFSETS, case_key
from van001_p05_full_frame_color import clip_rgba, decode
from van001_p05_triangle_coverage import DIAGONALS, SIZE, coverage, edge, require, screen_vertices

DEPTH_MAX = (1 << 24) - 1


def fixed_depth(rounding, ndc):
    return rounding((ndc + 1) * (DEPTH_MAX / 2))


def projected_faces(fixture, entry, project):
    faces = {}
    for obj in fixture["objects"]:
        screen = project(obj["world_vertices"], entry["camera_world"], entry["projection"])
        for face in obj["faces"]:
            number = 1 + 6 * OBJECTS.index(obj["name"]) + face["index"]
            faces[number] = screen[face["vertices"]], np.asarray(face["uv"])
    require(set(faces) == set(range(1, 19)), "Face IDs")
    return faces


def project_float32(vertices, camera, projection, *, combined):
    # Change only screen x/y; keep the baseline depth plane endpoints.
    screen = screen_vertices(vertices, camera, projection)
    world = np.column_stack((vertices, np.ones(len(vertices)))).astype(np.float32)
    view = np.linalg.inv(camera).astype(np.float32)
    projection = np.asarray(projection, dtype=np.float32)
    clip = world @ (projection @ view).T if combined else (world @ view.T) @ projection.T
    screen[:, :2] = (clip[:, :2] + np.float32(1)) * np.float32(SIZE / 2)
    return screen


def two_sided(faces):
    reverse = [0, 3, 2, 1]
    return {
        key: (quad[reverse], uv[reverse]) if edge(quad[0], quad[1], *quad[2, :2]) < 0 else (quad, uv)
        for key, (quad, uv) in faces.items()
    }


def plane_depth(quad, x, y):
    a, b, c = quad[:3]
    area = edge(a, b, *c[:2])
    w_a = edge(b, c, x, y) / area
    w_b = edge(c, a, x, y) / area
    return c[2] + w_a * (a[2] - c[2]) + w_b * (b[2] - c[2])


def audit(path, kind):
    source = CAPTURES[kind]
    require(sha256(path.read_bytes()).hexdigest() == source["sha256"], "ZIP SHA-256")
    py, px = np.mgrid[:SIZE, :SIZE]
    x, y = px + 0.5, SIZE - py - 0.5
    original_centers = (px % 3 == 1) & (py % 3 == 1)
    totals = {}
    rows = []
    with ZipFile(path) as archive:
        members = archive.namelist()
        require(len(members) == len(set(members)) == source["members"] and archive.testzip() is None, "ZIP inventory or CRC")
        fixture = json.loads(archive.read(kind + ".json"))
        keys = [case_key(r) for r in fixture["rows"]]
        require(len(keys) == len(set(keys)) == len(OFFSETS) * len(source["modes"]), "Fixture count")
        require(fixture["resolution"] == [SIZE, SIZE] and tuple(fixture["offsets"]) == OFFSETS, "Fixture")
        for entry in fixture["rows"]:
            mode, index = case_key(entry)
            stem = f"stage_{index}" if kind == "stage" else f"camera_{mode}_{index}"
            png_name, uv_name = f"{stem}_clip.png", f"{stem}_uv.bin"
            raw_png, raw_uv = (archive.read(k) for k in (png_name, uv_name))
            require(sha256(raw_png).hexdigest() == entry["files"][png_name], "PNG hash")
            require(sha256(raw_uv).hexdigest() == entry["files"][uv_name], "UV hash")
            actual = decode(raw_png)
            require(actual.shape == (SIZE, SIZE, 4), "PNG size")
            raw = np.frombuffer(raw_uv, dtype="<f4").reshape(SIZE, SIZE, 4)[::-1]
            require(np.isfinite(raw).all(), "UV buffer")
            observed = np.where(raw[..., 3] > 0.5, np.rint(raw[..., 2] * 32), 0).astype(int)
            require(np.isin(observed, np.arange(19)).all(), "Unknown observed face ID")

            front = projected_faces(fixture, entry, screen_vertices)
            both = two_sided(front)
            stage32 = projected_faces(fixture, entry, partial(project_float32, combined=False))
            combined32 = projected_faces(fixture, entry, partial(project_float32, combined=True))
            nearest = partial(fixed_depth, np.rint)
            trunc = partial(fixed_depth, np.floor)
            configs = (
                ("baseline", front, 0, None, False),
                ("diagonal_13", front, 1, None, False),
                ("float32_separate", stage32, 0, None, False),
                ("float32_combined", combined32, 0, None, False),
                ("two_sided_continuous", both, 0, None, False),
                ("depth24_round_first", both, 0, nearest, False),
                ("depth24_round_last", both, 0, nearest, True),
                ("depth24_floor_first", both, 0, trunc, False),
                ("depth24_floor_last", both, 0, trunc, True),
            )
            counts = {}
            mismatches = []
            baseline_ids = None
            baseline_diff = None
            baseline_rgba_diff = None
            for name, geometry, diagonal, depth, later in configs:
                prediction, margins, uv = coverage(
                    geometry, x, y, DIAGONALS[diagonal], 256, depth_key=depth, prefer_later=later
                )
                face_diff = prediction != observed
                pixel_diff = np.any(clip_rgba(prediction, uv) != actual, axis=-1)
                if name == "baseline":
                    baseline_ids = prediction
                    baseline_diff = face_diff
                    baseline_rgba_diff = pixel_diff
                counts[name] = {
                    "face_mismatches": int(np.count_nonzero(face_diff)),
                    "rgba_mismatches": int(np.count_nonzero(pixel_diff)),
                    "center_face_mismatches": int(np.count_nonzero(face_diff & original_centers)),
                    "center_rgba_mismatches": int(np.count_nonzero(pixel_diff & original_centers)),
                    "baseline_face_resolved": int(np.count_nonzero(baseline_diff & ~face_diff)),
                    "new_face_mismatches": int(np.count_nonzero(~baseline_diff & face_diff)),
                    "baseline_rgba_resolved": int(np.count_nonzero(baseline_rgba_diff & ~pixel_diff)),
                    "new_rgba_mismatches": int(np.count_nonzero(~baseline_rgba_diff & pixel_diff)),
                }
                totals.setdefault(name, Counter()).update(counts[name])
                if name == "two_sided_continuous":
                    for row, col in np.argwhere(baseline_ids != observed):
                        modeled, seen = int(baseline_ids[row, col]), int(observed[row, col])
                        require(modeled != 0 and seen != 0, "Unexpected silhouette mismatch")
                        a = plane_depth(front[modeled][0], x[row, col], y[row, col])
                        b = plane_depth(front[seen][0], x[row, col], y[row, col])
                        quad = front[seen][0]
                        mismatches.append({
                            "xy": [int(col), int(row)], "baseline_face": modeled, "observed_face": seen,
                            "observed_is_back_facing": bool(edge(quad[0], quad[1], *quad[2, :2]) < 0),
                            "observed_twosided_coverage_margin_px": float(margins[seen][row, col]),
                            "depth_gap_in_24bit_steps": float((b - a) * DEPTH_MAX / 2),
                            "nearest_depth_codes": [int(nearest(z)) for z in (a, b)],
                            "floor_depth_codes": [int(trunc(z)) for z in (a, b)],
                        })
            rows.append({"mode": mode, "index": index, "offset": entry["offset"],
                         "counts": counts, "baseline_face_mismatch_details": mismatches})
    return {"source": source, "frames": len(rows), "pixels_per_method": len(rows) * SIZE * SIZE,
            "totals": {k: dict(v) for k, v in totals.items()}, "rows": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("stage_zip", "camera_zip", "output"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    use_half_bin = np.array([10.4, 10.6]) / DEPTH_MAX * 2 - 1
    require(fixed_depth(np.rint, use_half_bin).tolist() == [10, 11], "Round control")
    require(fixed_depth(np.floor, use_half_bin).tolist() == [10, 10], "Floor control")
    result = {
        "stage": audit(args.stage_zip, "stage"), "camera": audit(args.camera_zip, "camera"),
        "new_renders": 0, "p05": "PARTIAL_READ_ONLY", "11b": "BLOCKED",
        "limits": [
            "The 24-bit fixed-depth encoding and traversal-order tie rules are CPU sensitivity models.",
            "The rendered depth buffer, fragment order, and GPU projection precision were not captured.",
            "Two-sided projected margins are diagnostic, with depth planes evaluated at pixel centers.",
        ],
    }
    args.output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
