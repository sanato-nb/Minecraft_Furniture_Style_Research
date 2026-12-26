"""Collect one unmodified native F2 PNG from an already-running authorized X11 client.

This is an evidence collector, not a game launcher or a world-state verifier.
Use only a dedicated test game directory and display.
"""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import time

from PIL import Image


def inspect_png(data, expected_size):
    with Image.open(io.BytesIO(data)) as im:
        if im.format != "PNG" or im.size != expected_size:
            raise ValueError(f"Unexpected screenshot: {im.format} {im.size}")
        im.verify()
    with Image.open(io.BytesIO(data)) as im:
        im.load()
    return hashlib.sha256(data).hexdigest()


def xdo(*args):
    return subprocess.check_output(["xdotool", *map(str, args)], text=True, timeout=10).strip()


def collect(game, output, case, window, client_pid, width=1024, height=684,
            timeout=70, control=xdo):
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", case):
        raise ValueError("Invalid case ID")
    if client_pid <= 0 or not 0 < timeout <= 300 or width <= 0 or height <= 0:
        raise ValueError("Invalid capture arguments")
    if not os.environ.get("DISPLAY"):
        raise ValueError("An isolated X11 display is required")
    game, output = game.resolve(), output.resolve()
    shots = game / "screenshots"
    if not game.is_dir() or shots.is_symlink() or not shots.is_dir():
        raise ValueError("Use the running test client's existing screenshots directory")
    if output == game or output.is_relative_to(game) or game.is_relative_to(output):
        raise ValueError("Output must be separate from test game directory")
    if output.exists():
        raise FileExistsError("Choose an unused case output directory")
    if int(control("getwindowpid", window)) != client_pid:
        raise ValueError("Window does not belong to the requested client process")
    control("windowfocus", "--sync", window)
    if int(control("getwindowfocus")) != int(window):
        raise ValueError("Requested window did not receive focus")
    before = {p.name for p in shots.glob("*.png")}
    control("key", "--clearmodifiers", "F2")
    deadline = time.monotonic() + timeout
    last = None
    stable = 0
    while time.monotonic() < deadline:
        candidates = [p for p in shots.glob("*.png") if p.name not in before and p.is_file() and not p.is_symlink()]
        if len(candidates) > 1:
            raise ValueError("More than one new PNG; ambiguous native capture")
        if len(candidates) == 1:
            p = candidates[0]
            st = p.stat()
            marker = (p.name, st.st_size, st.st_mtime_ns)
            stable = stable + 1 if marker == last else 0
            last = marker
            if stable >= 2:
                data = p.read_bytes()
                try:
                    digest = inspect_png(data, (width, height))
                except (OSError, ValueError, SyntaxError):
                    time.sleep(.5)
                    continue
                if int(control("getwindowpid", window)) != client_pid:
                    raise ValueError("Client window changed during capture")
                output.mkdir(parents=True, exist_ok=False)
                dst = output / (case + ".png")
                with dst.open("xb") as stream:
                    stream.write(data)
                if hashlib.sha256(dst.read_bytes()).hexdigest() != digest:
                    raise IOError("Copied screenshot hash changed")
                report = {
                    "schema": "mcfr_native_f2_capture/1",
                    "case_id": case,
                    "capture_status": "F2_PNG_COLLECTED",
                    "source_png": p.name,
                    "file": dst.name,
                    "sha256": digest,
                    "width": width, "height": height,
                    "capture_method": "X11 focused client F2, unchanged PNG bytes",
                    "world_state_verified": False,
                    "visual_quality_approved": False
                }
                (output / "capture.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
                return report
        time.sleep(.5)
    raise TimeoutError("No single valid new native F2 PNG appeared; capture not passed")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--game-dir", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--case", required=True)
    p.add_argument("--window", type=int, required=True)
    p.add_argument("--client-pid", type=int, required=True)
    p.add_argument("--width", type=int, default=1024)
    p.add_argument("--height", type=int, default=684)
    p.add_argument("--timeout", type=float, default=70)
    a = p.parse_args()
    print(json.dumps(collect(a.game_dir, a.output, a.case, a.window,
                             a.client_pid, a.width, a.height, a.timeout), indent=2))


if __name__ == "__main__":
    main()
