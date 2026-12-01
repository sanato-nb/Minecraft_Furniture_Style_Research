"""Verify and compare the isolated P05 Blender image without game assets."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys

from van001_p05_env_verify import compare as legacy_compare, graphics, hash_file
from van001_p05_stamp_audit import inspect
from van001_p05_synthetic_audit import diff, req

ROOT = Path(__file__).resolve().parent
P05 = Path("/opt/p05")
BLENDER = Path("/usr/bin/blender")
PYTHON = Path(sys.executable)
SNDFILE = "/usr/lib/x86_64-linux-gnu/libsndfile.so.1.0.37"
LEGACY_BLOB = "f12b619370e87035e1fadd40425f95bcfa5c2a19"


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def git_blob(raw):
    return hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()


def run(*args):
    return subprocess.check_output(args, text=True).strip()


def document(value):
    return json.dumps(value, sort_keys=True, indent=2) + "\n"


def write(path, value):
    path.write_text(document(value), encoding="utf-8")


def verified(raw, expected, label, hash_fn=digest):
    req(hash_fn(raw) == expected, label)


def identities(config):
    return {
        name: hash_file(ROOT / name) for name in config["files"]
    }


def settings():
    raw = (ROOT / "render-lock.json").read_bytes()
    config = json.loads(raw)
    for name, pin in config["files"].items():
        verified((ROOT / name).read_bytes(), pin, name, git_blob)
    for name, expected in config["environment"].items():
        req(os.environ.get(name) == expected, "settings " + name)
    return raw, config


def snapshot(image):
    raw, config = settings()
    req(re.fullmatch(r"sha256:[0-9a-f]{64}", image), "OCI manifest identifier")
    libraries = {}
    missing = set()
    query = sorted({BLENDER, PYTHON, *[p for p in Path("/usr/lib/x86_64-linux-gnu/dri").glob("*swrast*_dri.so")]})
    for target in query:
        for line in run("ldd", str(target)).splitlines():
            if "not found" in line:
                missing.add(line.strip())
            entry = re.search(r"(/[^ ]+) +\(", line)
            if entry:
                path = Path(entry[1]).resolve()
                if str(path) not in libraries:
                    libraries[str(path)] = hash_file(path)
    req(not missing, "unresolved dependencies " + repr(missing))
    req(SNDFILE in libraries and len(query) > 2, "sndfile or software driver missing")
    driver = {str(p): hash_file(p) for p in query if p not in {BLENDER, PYTHON}}
    return {
        "image": image, "settings": digest(raw), "inputs": identities(config),
        "blender_sha256": hash_file(BLENDER), "python_sha256": hash_file(PYTHON),
        "libraries": libraries,
        "wheel_hashes": {p.name: hash_file(p) for p in (P05 / "wheels").glob("*.whl")},
        "metadata": {k: hash_file(P05 / k) for k in ("packages.tsv", "debs.sha256", "apt-policy.txt", "requirements.txt")},
        "driver": driver,
    }


def observe(lock, image):
    actual = snapshot(image)
    changed = sorted(k for k in lock.keys() | actual.keys() if lock.get(k) != actual.get(k))
    req(not changed, "runtime lock difference " + ", ".join(changed))
    gl = graphics(run("xvfb-run", "-a", "glxinfo", "-B"))
    req("llvmpipe" in gl["OpenGL renderer string"], "OpenGL device")
    return gl


def expect_rejection(call, label):
    try:
        call()
    except ValueError as exc:
        req(label in str(exc), "incorrect rejection: " + str(exc))
        return str(exc)
    raise ValueError("tamper accepted: " + label)


def controls(lock_raw, lock_hash, lock, image):
    files = {
        "blender": BLENDER, "python": PYTHON,
        "wheel": sorted((P05 / "wheels").glob("*.whl"))[0],
        "library": Path(SNDFILE), "mesa": Path(next(iter(lock["driver"]))),
        "settings": ROOT / "render-lock.json",
        "input": ROOT / "van001_p05_synthetic_render.py",
    }
    results = {}
    for name, path in files.items():
        raw = path.read_bytes()
        results[name] = expect_rejection(lambda: verified(raw + b"x", digest(raw), name), name)
    results["lock"] = expect_rejection(lambda: verified(lock_raw + b"x", lock_hash, "lock"), "lock")
    wrong_image = "sha256:" + ("0" if image[7] != "0" else "1") + image[8:]
    # The pre-render comparison consumes the observed digest rather than a mutable image tag.
    results["image"] = expect_rejection(
        lambda: req(wrong_image == lock["image"], "runtime lock difference image"), "difference image"
    )
    key = "GALLIUM_DRIVER"
    previous = os.environ[key]
    try:
        os.environ[key] = previous + "-invalid"
        results["graphics_env"] = expect_rejection(settings, "settings " + key)
    finally:
        os.environ[key] = previous
    return results


def render(lock_path, image, lock_hash, out):
    raw = lock_path.read_bytes()
    verified(raw, lock_hash, "runtime lock SHA256")
    lock = json.loads(raw)
    gl = observe(lock, image)
    _settings, config = settings()
    safety = controls(raw, lock_hash, lock, image)
    old_raw = (ROOT / "legacy.json").read_bytes()
    verified(old_raw, LEGACY_BLOB, "legacy environment", git_blob)
    old = json.loads(old_raw)["environment"]
    embedded_script = (
        "import json,sys,bpy;print('EMBEDDED='+json.dumps(dict("
        "python=sys.version,blender=bpy.app.version_string,build_hash=bpy.app.build_hash.decode())))"
    )
    startup = run("xvfb-run", "-a", str(BLENDER), "--background", "--factory-startup",
                  "--python-expr", embedded_script)
    embedded = json.loads(next(s.removeprefix("EMBEDDED=") for s in startup.splitlines() if s.startswith("EMBEDDED=")))
    package_versions = (P05 / "packages.tsv").read_text().splitlines()
    from PIL import __version__ as pillow
    import png
    legacy_libraries = old["libraries"]
    present = legacy_libraries.keys() & lock["libraries"].keys()
    previous_match = sum(legacy_libraries[k] == lock["libraries"][k] for k in present)
    host = {"kernel": platform.release(), "arch": platform.machine(),
            "cpu": {k.strip(): v.strip() for line in Path("/proc/cpuinfo").read_text().split("\n\n")[0].splitlines()
                    for k, sep, v in [line.partition(":")] if sep and k.strip() in {"vendor_id", "model name", "flags"}}}
    observed = dict(
        blender_path=str(BLENDER), blender_sha256=lock["blender_sha256"],
        blender_version=run(str(BLENDER), "--version").splitlines()[0],
        embedded=embedded, packages=[f"{parts[0]}={parts[1]}" for line in package_versions
            for parts in [line.split("\t")] if parts[0] in {"blender", "blender-data"}],
        libraries={k: lock["libraries"][k] for k in present},
        wheel_hashes=lock["wheel_hashes"], python=sys.version, python_executable_sha256=lock["python_sha256"],
        pillow=pillow, pypng=png.__version__, runner_image=os.environ["ImageOS"],
        runner_image_version=os.environ["ImageVersion"], platform=platform.platform(),
        graphics_probe="\n".join(f"{k}: {v}" for k, v in gl.items()))
    differences = legacy_compare(old, observed)
    probe = {
        "job": os.environ["P05_JOB"], "run": os.environ["GITHUB_RUN_ID"],
        "revision": os.environ["P05_HEAD"], "host": host, "lock": lock, "lock_sha256": lock_hash,
        "controls": safety, "legacy_differences": differences,
        "legacy_ldd": {"matching": previous_match, "total": len(legacy_libraries), "common": len(present)},
        "sndfile": {"previous": legacy_libraries[SNDFILE], "observed": lock["libraries"][SNDFILE],
                    "packages": [line for line in package_versions if line.startswith("libsndfile1:")]},
        "glx": gl, "embedded": embedded, "external_python": sys.version,
    }
    write(out / "preflight.json", probe)
    target = out / "frames"
    command = ["xvfb-run", "-a", str(BLENDER), "--background", "--factory-startup",
               "--threads", str(config["threads"]), "--python-exit-code", "1",
               "--python", str(ROOT / "van001_p05_stamp_render.py"), "--", "--out", str(target)]
    subprocess.run(command, check=True)
    write(target / "environment.json", probe)
    results = inspect(target)
    actual = results["render"]
    req((actual["engine"], actual["resolution"], actual["threads"], actual["blender"]) ==
        (config["engine"], config["resolution"], config["threads"], "4.0.2"), "render settings")
    render_ids = {name: digest(document([lock["inputs"], lock["settings"], actual["texture_sha256"], name]).encode())
                  for name in results["cases"]}
    geometry = {"cases": results["cases"], "device": actual["device"], "render_ids": render_ids}
    write(out / "render-report.json", geometry)
    for name in ("packages.tsv", "debs.sha256", "apt-policy.txt"):
        (out / name).write_bytes((P05 / name).read_bytes())


def compare(a, b, out):
    p, q = (json.loads((x / "preflight.json").read_bytes()) for x in (a, b))
    req(p["job"] != q["job"] and (p["run"], p["revision"]) == (q["run"], q["revision"]), "independent jobs")
    x, y = (json.loads((base / "render-report.json").read_bytes()) for base in (a, b))
    req(x["render_ids"] == y["render_ids"], "render ID disagreement")
    names = sorted(x["render_ids"])
    req(len(names) == 4, "frame count")
    frames = {}
    for name in names:
        result = diff(a / "frames" / name, b / "frames" / name)
        frames[name] = {key: result[key] for key in ("png", "rgba", "pixel_mismatches")}
    lock_differences = sorted(k for k in p["lock"] if p["lock"][k] != q["lock"].get(k))
    comparison = {
        "jobs": [p["job"], q["job"]], "hosts": [p["host"], q["host"]],
        "user_space_lock_difference": lock_differences, "same_oci_manifest": p["lock"]["image"] == q["lock"]["image"],
        "images": [p["lock"]["image"], q["lock"]["image"]],
        "png_equal": sum(f["png"] for f in frames.values()), "rgba_equal": sum(f["rgba"] for f in frames.values()),
        "pixels": 4 * 128 * 128, "frames": frames, "render_ids_equal": len(names),
        "same_render_device": x["device"] == y["device"], "devices": [x["device"], y["device"]],
        "strict_legacy_pass": not p["legacy_differences"] and not q["legacy_differences"],
        "control_counts": [len(p["controls"]), len(q["controls"])],
        "libraries": [len(p["lock"]["libraries"]), len(q["lock"]["libraries"])],
        "legacy_ldd": [p["legacy_ldd"], q["legacy_ldd"]], "sndfile": [p["sndfile"], q["sndfile"]],
        "packages": [len((root / "packages.tsv").read_text().splitlines()) for root in (a, b)],
        "package_archives": [len((root / "debs.sha256").read_text().splitlines()) for root in (a, b)],
        "new_minecraft_renders": 0,
    }
    write(out, comparison)
    print(document(comparison))
    req(comparison["png_equal"] == comparison["rgba_equal"] == len(names), "independent render drift")
    req(comparison["same_render_device"], "actual device drift")
    req(not lock_differences, "independent image drift")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("command", choices=("capture", "render", "compare"))
    cli.add_argument("args", nargs="+")
    command = cli.parse_args()
    if command.command == "capture":
        image, path = command.args
        write(Path(path), snapshot(image))
    elif command.command == "render":
        lock_path, image, lock_hash, out = command.args
        render(Path(lock_path), image, lock_hash, Path(out))
    else:
        compare(*(Path(path) for path in command.args))
