"""Read-only screen-space coverage audit of the pinned P05 synthetic output."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from PIL import Image

ARTIFACT = 15395842035
ZIP_SHA = "15be968fd73ebf70e17848f2f2496155a24efacfed0ba29e60187f7b9b6dacf4"
SIZE = 384
DIAGONALS = (((0, 1, 2), (0, 2, 3)), ((0, 1, 3), (1, 2, 3)))
TARGETS = {0: (59, 78), 1: (87, 73), 4: (58, 33)}
MODES = ("analytic_euler", "analytic_quaternion")
METHODS = {
    "continuous_02": (DIAGONALS[0], None),
    "continuous_13": (DIAGONALS[1], None),
    "nearest_1_over_256": (DIAGONALS[0], 256),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def screen_vertices(vertices, camera, projection):
    world = np.column_stack((vertices, np.ones(len(vertices))))
    clip = world @ np.linalg.inv(camera).T @ np.asarray(projection).T
    require(np.all(clip[:, 3] == 1), "Expected orthographic homogeneous coordinates")
    screen = clip[:, :3].copy()
    screen[:, :2] = (screen[:, :2] + 1) * (SIZE / 2)
    require(np.all(np.abs(clip[:, :3]) < 1), "Fixture requires clipping")
    return screen


def edge(start, end, x, y):
    dx, dy = end[:2] - start[:2]
    return dx * (y - start[1]) - dy * (x - start[0])


def coverage(faces, x, y, diagonal, grid, *, depth_key=None, prefer_later=False):
    nearest = np.full(x.shape, np.inf)
    winners = np.zeros(x.shape, dtype=np.int16)
    margins = {}
    winner_uv = np.zeros((*x.shape, 2))
    for face_id, (vertices, uv) in faces.items():
        face_margin = np.full(x.shape, -np.inf)
        for indices in diagonal:
            original = vertices[list(indices)]
            a, b, c = original
            area = edge(a, b, c[0], c[1])
            if area <= 0:
                continue

            projected = original[:, :2]
            if grid is not None:
                projected = np.rint(projected * grid) / grid
            pa, pb, pc = projected
            require(edge(pa, pb, pc[0], pc[1]) > 0, "Triangle winding changed")
            includes = np.ones(x.shape, dtype=bool)
            signed_distances = []
            for start, end in ((pa, pb), (pb, pc), (pc, pa)):
                dx, dy = end - start
                value = edge(start, end, x, y)
                top_or_left = dy < 0 or (dy == 0 and dx < 0)
                includes &= (value > 0) | ((value == 0) & top_or_left)
                signed_distances.append(value / np.hypot(dx, dy))
            face_margin = np.maximum(face_margin, np.minimum.reduce(signed_distances))

            # Keep the original depth plane even when the coverage grid is snapped.
            w_a = edge(b, c, x, y) / area
            w_b = edge(c, a, x, y) / area
            depth = c[2] + w_a * (a[2] - c[2]) + w_b * (b[2] - c[2])
            rank = depth if depth_key is None else depth_key(depth)
            closer = rank <= nearest if prefer_later else rank < nearest
            update = includes & closer
            nearest[update] = rank[update]
            winners[update] = face_id
            ua, ub, uc = uv[list(indices)]
            winner_uv[update] = uc + w_a[update, None] * (ua - uc) + w_b[update, None] * (ub - uc)
        margins[face_id] = face_margin
    return winners, margins, winner_uv


def audit(archive):
    require(sha256(archive.read_bytes()).hexdigest() == ZIP_SHA, "ZIP SHA-256")
    with ZipFile(archive) as inputs:
        members = inputs.namelist()
        require(len(members) == len(set(members)) == 54 and inputs.testzip() is None, "ZIP inventory/CRC")
        fixture = json.loads(inputs.read("camera.json"))
        render = json.loads(inputs.read("render.json"))
        prior = json.loads(inputs.read("summary.json"))
        ids = {tuple(face): int(code) for code, face in render["face_ids"].items()}
        names = {code: list(face) for face, code in ids.items()}
        names[0] = None
        require(len(ids) == 18 and set(ids.values()) == set(range(1, 19)), "Face IDs")
        require(fixture["resolution"] == [SIZE, SIZE] and fixture["scale"] == 3, "Resolution")
        expected_rows = {(mode, i) for mode in MODES for i in range(7)}
        for data in (fixture, prior):
            require(len(data["rows"]) == 14 and {(r["mode"], r["index"]) for r in data["rows"]} == expected_rows,
                    "Case identities")
        prior_rows = {(r["mode"], r["index"]): r for r in prior["rows"]}
        rows = []
        py, px = np.mgrid[1:SIZE:3, 1:SIZE:3]
        x, y = px + 0.5, SIZE - py - 0.5
        for row in fixture["rows"]:
            mode, index = row["mode"], row["index"]
            recorded = prior_rows[mode, index]
            require(row["offset"] == recorded["offset"] == fixture["offsets"][index], "Case offset")
            stem = f"camera_{mode}_{index}"
            require(set(row["files"]) == {f"{stem}_clip.png", f"{stem}_uv.exr", f"{stem}_uv.bin"}, "File set")
            files = {name: inputs.read(name) for name in row["files"]}
            require(all(sha256(data).hexdigest() == row["files"][name] for name, data in files.items()), "File hash")
            floats = np.frombuffer(files[f"{stem}_uv.bin"], dtype="<f4").reshape(SIZE, SIZE, 4)[::-1]
            require(np.isfinite(floats).all(), "Nonfinite capture")
            sample = floats[py, px]
            observed = np.where(sample[:, :, 3] > 0.5, np.rint(sample[:, :, 2] * 32), 0).astype(int)
            require(np.isin(observed, list(names)).all(), "Unexpected face ID")
            with Image.open(BytesIO(files[f"{stem}_clip.png"])) as png:
                require(png.format == "PNG" and png.mode == "RGBA" and png.size == (SIZE, SIZE), "PNG format")
                rgba = np.asarray(png)[py, px]
            require(sha256(rgba.tobytes()).hexdigest() == recorded["center_rgba_sha256"], "Center RGBA hash")
            projected = {}
            for obj in fixture["objects"]:
                points = screen_vertices(obj["world_vertices"], row["camera_world"], row["projection"])
                for face in obj["faces"]:
                    code = 1 + 6 * ("base", "upright", "angled").index(obj["name"]) + face["index"]
                    projected[code] = (points[face["vertices"]], np.asarray(face["uv"]))
            require(set(projected) == set(ids.values()), "Projected face IDs")
            results = {name: coverage(projected, x, y, diagonal, grid)
                       for name, (diagonal, grid) in METHODS.items()}
            counts = {name: int(np.count_nonzero(image != observed)) for name, (image, _, _) in results.items()}
            point = None
            if index in TARGETS:
                tx, ty = TARGETS[index]
                point = {
                    "xy": [tx, ty],
                    "observed_face": names[observed[ty, tx]],
                    "observed_uv": ((sample[ty, tx, :2].astype(float) - 0.25) * 2).tolist(),
                    "rgba": rgba[ty, tx].tolist(),
                    "predictions": {},
                }
                for name, (image, margins, uv) in results.items():
                    winner = int(image[ty, tx])
                    other = int(observed[ty, tx])
                    predicted_uv = uv[ty, tx]
                    point["predictions"][name] = {
                        "face": names[winner],
                        "uv_from_original_plane": predicted_uv.tolist() if winner else None,
                        "max_abs_uv_delta": float(np.max(np.abs(predicted_uv - point["observed_uv"])))
                        if winner == other and other else None,
                        "winner_margin_px": float(margins[winner][ty, tx]) if winner else None,
                        "observed_face_margin_px": float(margins[other][ty, tx]) if other else None,
                    }
            rows.append({"mode": mode, "index": index, "offset": row["offset"], "face_mismatches": counts,
                         "continuous_diagonal_differences": int(np.count_nonzero(
                             results["continuous_02"][0] != results["continuous_13"][0])), "target": point})
    targets = [row["target"] for row in rows if row["target"] is not None]
    remaining = [point for point in targets if point["predictions"]["continuous_02"]["face"]
                 != point["observed_face"]]
    return {
        "status": "HOLD_UV_EDGE",
        "P05_F": "PARTIAL_5_OF_6_UV_EDGE_HOLD",
        "P05": "PARTIAL_READ_ONLY",
        "research_11B": "BLOCKED",
        "source_commit": "d6bae40b685e4df432631d373cc92a5b53858859",
        "source_actions_run": 46454524243,
        "source_artifact": ARTIFACT,
        "source_zip_sha256": ZIP_SHA,
        "zip_members": len(members),
        "candidate_member_hashes_checked": 3 * len(rows),
        "centers_per_method": len(rows) * 128 * 128,
        "method_totals": {name: sum(row["face_mismatches"][name] for row in rows) for name in METHODS},
        "continuous_diagonal_differences": sum(row["continuous_diagonal_differences"] for row in rows),
        "remaining_face_observations": len(remaining),
        "quantized_max_abs_uv_delta_on_remaining": max(
            (point["predictions"]["nearest_1_over_256"]["max_abs_uv_delta"] for point in remaining
             if point["predictions"]["nearest_1_over_256"]["max_abs_uv_delta"] is not None), default=None),
        "new_renders": 0,
        "limitations": [
            "Projection uses captured CPU world vertices and camera matrices, not GPU clip-space capture.",
            "The 1/256-pixel grid uses nearest-even rounding as a sensitivity model, not a measured GPU rule.",
            "Coverage grid rounding does not change the interpolation plane for UV or depth.",
            "Observed face and UV come from the separate diagnostic shader buffer. PNG remains the color evidence.",
        ],
        "rows": rows,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(json.dumps(audit(args.archive), indent=2, allow_nan=False) + "\n", encoding="utf-8")
