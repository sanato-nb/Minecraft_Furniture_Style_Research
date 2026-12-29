"""Install the released Starfield Pastoral slide in a disposable world and capture native F2."""

import argparse
import csv
import io
import hashlib
import os
from pathlib import Path
import runpy
import subprocess
import time
from zipfile import ZipFile

import nbtlib as nbt
from PIL import ImageGrab

import capture_furniture as existing
from capture_f2 import collect, xdo


VERSION = "1.21.1"
DATA_VERSION = 3955
BLOCK = "stardewcraft:playground_slide"
MODS = [
    ("i54Drdq8/versions/uhaxHPSa/stardewcraft-fabric-0.7.1.jar", "7cd1767cbbf0806f31fd423fb93f512550c44d25"),
    ("ohNO6lps/versions/N5qzq0XV/ForgeConfigAPIPort-v21.1.6-1.21.1-Fabric.jar", "18bf1f21cd2db6dcd4e42db85eae54e2a49a48ee"),
    ("P7dR8mSH/versions/xAFIszFy/fabric-api-0.116.19%2B1.21.1.jar", "4f99f687dd94ef664b6c43f7ad038f1cf861e8cf"),
]
ANGLES = {
    "southwest": "-6.4 83.0 6.0 -133 15",
    "southeast": "6.4 83.0 6.0 133 15",
    "northwest": "-6.4 83.0 -7.0 -46 15",
    "northeast": "6.4 83.0 -7.0 46 15",
}


def level(game):
    existing.VERSION, existing.DATA_VERSION = VERSION, DATA_VERSION
    existing.WORLD_NAME = "Starfield Playground Slide Capture"
    existing.pack_metadata = lambda path, _: existing.write_json(
        path / "pack.mcmeta", {"pack": {"pack_format": 48, "description": "F2 slide test world"}}
    )
    existing.stage_world(game, facings={})
    world = game / "saves" / existing.WORLD_NAME
    path = world / "level.dat"
    save = nbt.load(path)
    data = save["Data"]
    data["GameRules"] = nbt.Compound({rule: nbt.String("false") for rule in (
        "doDaylightCycle", "doWeatherCycle", "doMobSpawning",
    )})
    for axis, value in zip("XYZ", (0, 81, -3)):
        data[f"Spawn{axis}"] = nbt.Int(value)
    save.save()
    (game / "options.txt").write_text(
        "version:3955\nonboardAccessibility:false\ntutorialStep:none\nrenderDistance:6\n"
        "simulationDistance:5\nmaxFps:30\nguiScale:2\nfov:0.0\nfullscreen:false\n"
        'pauseOnLostFocus:false\nsoundCategory_music:0.0\nsoundCategory_master:0.0\nresourcePacks:["vanilla"]\n',
        encoding="utf-8",
    )
    functions = world / "datapacks/mcfr_capture/data/mcfr_capture/function"
    (functions / "stage.mcfunction").write_text(
        "gamemode creative @s\ntime set 6000\nweather clear\n"
        "fill -15 79 -15 15 79 15 minecraft:smooth_stone\n"
        "tp @s 0.5 80 -5.0 0 19.8\n"
        f"item replace entity @s weapon.mainhand with {BLOCK}\n"
        "say STARFIELD_SLIDE_READY\n",
        encoding="utf-8",
    )
    (functions / "check.mcfunction").write_text(
        f"execute if block 0 80 -1 {BLOCK} run say STARFIELD_SLIDE_INSTALLED\n",
        encoding="utf-8",
    )
    for name, angle in ANGLES.items():
        (functions / f"{name}.mcfunction").write_text(
            f"gamemode spectator @s\ntp @s {angle}\nsay STARFIELD_SLIDE_{name}\n", encoding="utf-8",
        )


def launch_args(probe, work, game, output):
    prepare = runpy.run_path(str(probe.resolve()))["prepare"]
    helpers = prepare.__globals__
    download = helpers["download"]

    def fetch(url, path, expected=None):
        url = url.replace("/0.18.4/profile/json", "/0.19.5/profile/json")
        return download(url, path, expected)

    helpers["download"] = fetch
    helpers["MODS"] = {VERSION: []}
    _, client, assets, index, libraries = prepare(VERSION, work, None)
    for ref, sha in MODS:
        path = game / "mods" / Path(ref.replace("%2B", "+")).name
        subprocess.run(["curl", "-fLsS", "--retry", "2", "--max-time", "240",
                        "https://cdn.modrinth.com/data/" + ref, "-o", str(path)], check=True)
        with path.open("rb") as handle:
            if hashlib.file_digest(handle, "sha1").hexdigest() != sha:
                raise ValueError(f"Unexpected official JAR digest: {path.name}")
    with ZipFile(game / "mods/stardewcraft-fabric-0.7.1.jar") as mod:
        states = [name for name in mod.namelist() if name.startswith("assets/stardewcraft/blockstates/")
                  and "slide" in name]
        for name in states:
            print(name, mod.read(name).decode("utf-8"), flush=True)
        existing.write_json(output / "mod_facts.json", {"minecraft": VERSION, "mod": MODS[0][0],
                            "jar_sha1": MODS[0][1], "slide_blockstates": states})
    return [
        "java", "-Xmx4G", "-XX:ActiveProcessorCount=4", "-cp", os.pathsep.join(map(str, [client, *libraries])),
        "net.fabricmc.loader.impl.launch.knot.KnotClient", "--username", existing.USERNAME,
        "--version", VERSION, "--gameDir", str(game), "--assetsDir", str(assets), "--assetIndex", index,
        "--accessToken", "0", "--width", "1024", "--height", "684",
        "--quickPlaySingleplayer", existing.WORLD_NAME,
    ]


def await_join(process, log, output):
    deadline = time.monotonic() + 400
    checked = False
    while process.poll() is None and time.monotonic() < deadline:
        contents = log.read_text(encoding="utf-8", errors="replace")
        if f"{existing.USERNAME} joined the game" in contents:
            return
        if not checked and "[Professions] Applied snapshot" in contents:
            time.sleep(12)
            diagnostic = output / "launch-screen.png"
            ImageGrab.grab(xdisplay=os.environ["DISPLAY"]).save(diagnostic)
            tsv = subprocess.run(["tesseract", str(diagnostic), "stdout", "--psm", "11", "tsv"],
                                 capture_output=True, text=True, check=True).stdout
            lines = {}
            for row in csv.DictReader(io.StringIO(tsv), delimiter="\t"):
                if row.get("text", "").strip():
                    key = tuple(row[column] for column in ("block_num", "par_num", "line_num"))
                    lines.setdefault(key, []).append(row)
            for line in lines.values():
                label = " ".join(word["text"] for word in line)
                print("Minecraft screen:", label, flush=True)
                if "i know what" in label.lower() or "backup and load" in label.lower():
                    first = line[0]
                    xdo("mousemove", int(first["left"]) + 10, int(first["top"]) + 5)
                    xdo("click", 1)
                    break
            checked = True
        time.sleep(1)
    ImageGrab.grab(xdisplay=os.environ["DISPLAY"]).save(output / "join-failure.png")
    raise TimeoutError("Minecraft did not join slide test world")


def shoot(command, game, output):
    log = output / "client.log"
    with log.open("wb") as stream, subprocess.Popen(
        command, cwd=game, stdout=stream, stderr=subprocess.STDOUT,
    ) as process:
        try:
            await_join(process, log, output)
            window = existing.wait_for(process, lambda: existing.visible_window(process), "client window", 30)
            xdo("windowfocus", "--sync", window)
            time.sleep(3)
            xdo("mousemove", "--window", window, 512, 342)
            xdo("click", 1)
            time.sleep(1)
            existing.game_command(process, window, log, "/function mcfr_capture:stage", "STARFIELD_SLIDE_READY")
            time.sleep(2)
            xdo("click", 3)
            proof = existing.game_command(process, window, log, "/function mcfr_capture:check",
                                          "STARFIELD_SLIDE_INSTALLED")
            frames = []
            for label, camera in ANGLES.items():
                existing.game_command(process, window, log, f"/function mcfr_capture:{label}",
                                      f"STARFIELD_SLIDE_{label}")
                time.sleep(3)
                xdo("key", "--clearmodifiers", "F1")
                try:
                    frame = collect(game, output / "native" / label, label, window, process.pid)
                finally:
                    xdo("key", "--clearmodifiers", "F1")
                frames.append({"angle": label, "camera": camera, "capture": frame})
            existing.write_json(output / "manifest.json", {"block": BLOCK, "placement": [0, 80, -1],
                                "server_proof": proof, "frames": frames})
        except Exception:
            ImageGrab.grab(xdisplay=os.environ["DISPLAY"]).save(output / "failure-screen.png")
            print(log.read_text(encoding="utf-8", errors="replace")[-5000:], flush=True)
            raise
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--probe", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    game = args.work / "game"
    (game / "mods").mkdir(parents=True)
    args.output.mkdir(parents=True)
    level(game)
    shoot(launch_args(args.probe, args.work / "downloads", game, args.output), game, args.output)


if __name__ == "__main__":
    main()
