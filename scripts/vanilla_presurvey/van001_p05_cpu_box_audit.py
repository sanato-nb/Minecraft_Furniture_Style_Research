"""Compare the box candidate to pinned independent ideal hashes and Blender captures."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
import platform
from pathlib import Path
from time import perf_counter
from zipfile import ZipFile

import numpy as np

from van001_p05_cpu_boxes import regression_checks, render

STAGE = "43c580108b071ec2f74634d9fc270cde428bdd5e04406a39458049c6b35b7f5d"
TIGHT = "274e70516907304359b72295f7353dbbc6c654867df9ecbff48bffbc1ab2e542"
OFFSETS = (-.02, -.002, -.0005, 0, .0005, .002, .02)
SIZE = 384


def digest(raw):
    return sha256(raw).hexdigest()


def check(ok, message):
    if not ok:
        raise ValueError(message)


def texture():
    y, x = np.mgrid[:8, :8]
    return np.stack((19 + 29*x, 17 + 31*y, 23 + 27*((3*x + 5*y) % 8), np.full_like(x, 255)), axis=-1).astype(np.uint8)


def frames(reference):
    tex = texture()
    objects = (
        ((-.19, .03, -.27), (1.24, .68, .24), (0, 0, .17), tex),
        ((-.43, .03, .14), (.22, .58, .92), (0, .18, -.11), tex),
        ((.25, -.11, .15), (.78, .24, .31), (.27, -.37, .48), tex),
    )
    back = np.array((1., -1., 1.)) / np.sqrt(3.)
    right = np.array((1., 1., 0.)) / np.sqrt(2.)
    up = np.cross(back, right)
    y, x = np.mgrid[:SIZE, :SIZE]
    start = 5*back + ((x + .5 - SIZE/2)*2.5/SIZE)[..., None]*right + ((SIZE/2 - y - .5)*2.5/SIZE)[..., None]*up
    frames = []
    for offset, expected in zip(OFFSETS, reference):
        rgba, face = render(start + right*(offset*2.5/128), -back, objects)
        center = rgba[1::3, 1::3]
        center_hash = digest(center.tobytes())
        frames.append((rgba, face, center_hash, center_hash == expected))
    return frames


def audit(reference_path, blender_path=None, *, cost=True):
    raw = reference_path.read_bytes()
    if reference_path.suffix == ".json":
        check(digest(raw) == "7da34624151ce59903eac733ae677691dc57270fd5a71e763b64982468da79b6",
              "Ideal JSON digest")
        rows = json.loads(raw)
    else:
        check(digest(raw) == STAGE, "Stage ZIP digest")
        with ZipFile(reference_path) as source:
            check(source.testzip() is None, "Stage ZIP CRC")
            rows = json.loads(source.read("summary.json"))["rows"]
    check(tuple(row["offset"] for row in rows) == OFFSETS, "Historical offsets")
    reference = [p["expected_sha256"] for p in rows]
    begin = perf_counter()
    first = frames(reference)
    wall = perf_counter() - begin
    second = frames(reference)
    check(all(np.array_equal(f[0], s[0]) and np.array_equal(f[1], s[1]) for f, s in zip(first, second)),
          "Nondeterministic candidate")
    output = {
        "center_pixels": 7*128*128, "full_frame_pixels": 7*SIZE*SIZE,
        "repeat_byte_exact_frames": 7, "regressions": regression_checks(),
        "independent_center_hashes_matched": sum(f[3] for f in first),
        "frames": [{"offset": offset, "rgba": digest(f[0].tobytes()), "face": digest(f[1].tobytes()),
                    "center_rgba": f[2], "independent_center_rgba_match": f[3]}
                   for offset, f in zip(OFFSETS, first)],
    }
    if blender_path:
        from PIL import Image

        check(digest(blender_path.read_bytes()) == TIGHT, "Blender ZIP digest")
        with ZipFile(blender_path) as capture:
            check(capture.testzip() is None, "Blender ZIP CRC")
            for index, (entry, (pixels, face, _, _)) in enumerate(zip(output["frames"], first)):
                with Image.open(BytesIO(capture.read(f"{index}_tight.png"))) as image:
                    check(image.mode == "RGBA" and image.size == (SIZE, SIZE), "Blender PNG")
                    rendered = np.asarray(image)
                buf = np.frombuffer(capture.read(f"{index}_tight.bin"), dtype="<f4").reshape(SIZE, SIZE, 4)[::-1]
                observed_face = np.where(buf[..., 3] > .5, np.rint(buf[..., 2]*32), 0)
                entry["blender_full_rgba_differences"] = int(np.count_nonzero(np.any(rendered != pixels, axis=-1)))
                entry["blender_full_face_differences"] = int(np.count_nonzero(observed_face != face))
                entry["blender_silhouette_differences"] = int(np.count_nonzero((observed_face != 0) != (face != 0)))
    if cost:
        output["execution"] = {"platform": platform.platform(), "python": platform.python_version(),
                               "numpy": np.__version__, "first_render_seconds": wall}
    return output


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("reference", type=Path)
    p.add_argument("output", type=Path)
    p.add_argument("--blender", type=Path)
    p.add_argument("--no-timing", action="store_true")
    a = p.parse_args()
    a.output.write_text(json.dumps(audit(a.reference, a.blender, cost=not a.no_timing), indent=2) + "\n")
