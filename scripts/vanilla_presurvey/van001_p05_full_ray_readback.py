"""Extend the independent world-triangle oracle to the existing 384px synthetic frames."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np

import van001_p05_assembly_oracle as oracle
from van001_p05_cpu_box_audit import SIZE, STAGE, TIGHT, frames
from van001_p05_clip_range_audit import diagnostic, rgba, require
from van001_p05_full_frame_color import clip_rgba
from van001_p05_stage_audit import ray


def dot(a, b):
    return (a[0] * b[0] + a[1] * b[1]) + a[2] * b[2]


def cross(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2], a[0]*b[1] - a[1]*b[0])


def nearest_texel(u, v):
    return np.stack((np.clip(np.floor(u*8), 0, 7), np.clip(np.floor((1-v)*8), 0, 7)), axis=-1).astype(int)


def project(offset):
    # Same camera and intersection rule as the historical scalar triangle oracle.
    y, x = np.mgrid[:SIZE, :SIZE]
    dx = (x + .5 - SIZE/2) * 2.5/SIZE
    dy = (SIZE/2 - y - .5) * 2.5/SIZE
    origin = [origin + shift * offset * 2.5/128 + (r*dx + u*dy)
              for origin, shift, r, u in zip(oracle.mul(oracle.CAM, 5), oracle.RIGHT, oracle.RIGHT, oracle.UP)]
    depth = np.full(x.shape, np.inf)
    face = np.zeros(x.shape, dtype=np.uint8)
    u = np.zeros(x.shape)
    v = np.zeros(x.shape)
    # Equal depths retain the lexicographically first face from the scalar oracle.
    triangles = sorted(oracle.triangles(), key=lambda tri: tri[:2])
    names = [o[0] for o in oracle.OBJECTS]
    face_names = [f[0] for f in oracle.FACES]
    for name, label, a, e1, e2, h, inverse, tex in triangles:
        s = [p - q for p, q in zip(origin, a)]
        b = dot(s, h)*inverse
        q = cross(s, e1)
        c = dot(oracle.D, q)*inverse
        t = dot(e2, q)*inverse
        choose = (b >= -1e-10) & (b <= 1 + 1e-10) & (c >= -1e-10) & (b+c <= 1 + 1e-10)
        choose &= (t >= 0) & (t < depth)
        n = 1 - b[choose] - c[choose]
        u[choose] = (n*tex[0][0] + b[choose]*tex[1][0]) + c[choose]*tex[2][0]
        v[choose] = (n*tex[0][1] + b[choose]*tex[1][1]) + c[choose]*tex[2][1]
        depth[choose] = t[choose]
        face[choose] = 1 + 6*names.index(name) + face_names.index(label)
    xy = nearest_texel(u, v)
    tex = np.array([list(oracle.color(a, b)) for b in range(8) for a in range(8)]).reshape(8, 8, 4)
    color = tex[xy[..., 1], xy[..., 0]].astype(np.uint8)
    color[face == 0] = 0
    return color, face, np.stack((u, v), axis=-1), xy


def bands(face, texel):
    """Mark both sides of edge crossings along one-pixel grid segments."""
    shape = face.shape
    geometry, texture = np.zeros(shape, bool), np.zeros(shape, bool)
    for a, b in ((np.s_[:, :-1], np.s_[:, 1:]), (np.s_[:-1, :], np.s_[1:, :])):
        edge = face[a] != face[b]
        uv_edge = (face[a] == face[b]) & (face[a] != 0) & np.any(texel[a] != texel[b], axis=-1)
        geometry[a] |= edge
        geometry[b] |= edge
        texture[a] |= uv_edge
        texture[b] |= uv_edge
    return geometry, texture & ~geometry


def summarize(predicted, actual, expected_face, observed_face, geo, tex):
    categories = {"geometry_boundary": geo, "texel_boundary_only": tex, "interior": ~(geo | tex)}
    color_diff = np.any(predicted != actual, axis=-1)
    face_diff = expected_face != observed_face
    silhouette = (expected_face != 0) != (observed_face != 0)
    return {k: {"pixels": int(mask.sum()), "rgba": int((color_diff & mask).sum()),
                "face": int((face_diff & mask).sum()), "silhouette": int((silhouette & mask).sum())}
            for k, mask in categories.items()}


def audit(stage, blender):
    require(sha256(stage.read_bytes()).hexdigest() == STAGE, "Stage ZIP hash")
    require(sha256(blender.read_bytes()).hexdigest() == TIGHT, "Blender ZIP hash")
    totals = {}
    rows = []
    with ZipFile(stage) as expected, ZipFile(blender) as actual:
        require(expected.testzip() is None and actual.testzip() is None, "ZIP CRC")
        refs = json.loads(expected.read("summary.json"))["rows"]
        require(len(refs) == 7, "Frame count")
        face_ids = {tuple(v): int(k) for k, v in json.loads(expected.read("render.json"))["face_ids"].items()}
        cpu = frames([row["expected_sha256"] for row in refs])
        require(all(row[3] for row in cpu), "CPU independent center regression")
        for index, (ref, (cpu_img, cpu_face, _, _)) in enumerate(zip(refs, cpu)):
            raw_img = rgba(actual.read(f"{index}_tight.png"))
            raw_face, raw_diag = diagnostic(actual.read(f"{index}_tight.bin"))
            raw_uv = (raw_diag[..., :2].astype(float)-.25)*2
            image, face, uv, xy = project(ref["offset"])
            require(sha256(image[1::3, 1::3].tobytes()).hexdigest() == ref["expected_sha256"],
                    "Full oracle center drift")
            historical_face, _ = diagnostic(expected.read(f"stage_{index}_uv.bin"))
            independent_face = historical_face[1::3, 1::3].copy()
            for point in ref["details"]:
                hit = point["ideal"]
                independent_face[point["y"],point["x"]] = face_ids[tuple(hit["face"])] if hit else 0
            require(np.array_equal(face[1::3, 1::3], independent_face), "Full oracle center face drift")
            geo, tex = bands(face, xy)
            candidates = {"cpu": (cpu_img, cpu_face), "blender": (raw_img, raw_face)}
            checks = {k: summarize(image, pixels, face, ids, geo, tex) for k, (pixels, ids) in candidates.items()}
            for key, check in checks.items():
                for band, counts in check.items():
                    totals.setdefault(key, {}).setdefault(band, Counter()).update(counts)

            differing = np.any(cpu_img != raw_img, axis=-1)
            details = []
            for y, x in np.argwhere(differing):
                offset = ref["offset"]
                dx = (int(x) + .5 - SIZE/2)*2.5/SIZE
                dy = (SIZE/2 - int(y) - .5)*2.5/SIZE
                origin = oracle.add(oracle.add(oracle.mul(oracle.CAM, 5), oracle.mul(oracle.RIGHT, offset*2.5/128)),
                                    oracle.add(oracle.mul(oracle.RIGHT, dx), oracle.mul(oracle.UP, dy)))
                hit = ray(oracle.triangles(), origin, oracle.D)
                scalar_face = face_ids[hit[1:3]] if hit else 0
                require(scalar_face == face[y,x] and list(oracle.sample(hit)) == image[y,x].tolist(),
                        "Scalar oracle disagreement")
                cause = ("silhouette" if not raw_face[y,x] else "face_selection") if face[y,x] != raw_face[y,x] else (
                    "clip_uv_outside" if np.any((raw_uv[y,x] < 0) | (raw_uv[y,x] >= 1)) else "nearest_texel")
                details.append({
                    "xy": [int(x), int(y)], "cause_class": cause,
                    "band": "geometry_boundary" if geo[y,x] else "texel_boundary_only" if tex[y,x] else "interior",
                    "oracle_face": int(face[y,x]), "oracle_uv": uv[y,x].tolist(),
                    "oracle_texel": xy[y,x].tolist() if face[y,x] else None,
                    "oracle_rgba": image[y,x].tolist(),
                    "cpu_face": int(cpu_face[y,x]), "cpu_rgba": cpu_img[y,x].tolist(),
                    "blender_face": int(raw_face[y,x]), "blender_rgba": raw_img[y,x].tolist(),
                    "blender_diagnostic_uv": raw_uv[y,x].tolist() if raw_face[y,x] else None,
                    "blender_diagnostic_clip_rgba": clip_rgba(raw_face[y,x], raw_uv[y,x]).tolist(),
                })
            rows.append({"index": index, "offset": ref["offset"], "checks": checks, "cpu_blender_rgba_differences": details})
    require(sum(len(x["cpu_blender_rgba_differences"]) for x in rows) == 14, "Historical disagreement set")
    causes = Counter(p["cause_class"] for row in rows for p in row["cpu_blender_rgba_differences"])
    return {
        "independent_scalar_disagreement_pixels_verified": 14,
        "blender_cause_classes": causes,
        "input_digests": {"stage": STAGE, "blender": TIGHT},
        "frames": len(rows), "pixels_per_candidate": 7*SIZE*SIZE,
        "historical_center_rgba_and_face_frames_verified": 7,
        "bands": "One-pixel horizontal/vertical crossings of independent nearest face or in-face texel labels. "
                 "Texel-only band is separate and its differences are retained in the geometry-only scoring.",
        "totals": totals, "cases": rows, "scope": "Procedural assembly only.",
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for name in ("stage_zip", "blender_zip", "report"):
        cli.add_argument(name, type=Path)
    args = cli.parse_args()
    args.report.write_text(json.dumps(audit(args.stage_zip, args.blender_zip), indent=2, allow_nan=False) + "\n")
