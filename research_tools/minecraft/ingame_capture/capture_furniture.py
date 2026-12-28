"""Stage one original furniture asset and collect real Minecraft F2 frames from selected directions."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import time

import nbtlib as nbt
from PIL import Image, ImageDraw

from capture_f2 import collect, xdo
from select_furniture import DETAIL_SHOTS, ROSEWOOD_BENCHES_09


VERSION = "1.21.11"
DATA_VERSION = 4671
CLIENT_SHA256 = "1473c9489ac50fda3c435049a76a70d61a10b8610db27f5ba9d8756b686cd3bd"
WORLD_NAME = "Furniture F2 Capture"
USERNAME = "RenderAudit"
SIZE = (1024, 684)
FACINGS = {"north": 0, "east": 90, "south": 180, "west": 270}
FIXTURES = Path(__file__).resolve().parent / "fixtures"
BLOCK = "minecraft:carved_pumpkin"
TEXTURE_ID = "mcfr_capture:block/specimen"
CAMERA = "-1.6 80.60 -2.5 -35 24"
BENCH_CAMERA = "-2.35 81.05 -3.65 -35 22"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2) + "\n", encoding="utf-8")


def pack_metadata(path, version):
    write_json(path / "pack.mcmeta", {"pack": {
        "description": "Temporary furniture F2 capture fixture",
        "min_format": version, "max_format": version,
    }})


def fixture_files(fixture):
    if not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", fixture):
        raise ValueError("Fixture must be a simple repository asset ID")
    source = FIXTURES / fixture
    model, texture = source / "model.json", source / "texture.png"
    for path in (model, texture):
        if not path.is_file() or not path.resolve().is_relative_to(FIXTURES.resolve()):
            raise ValueError(f"Fixture has no repository file: {path.name}")
    return model, texture


def stage_resources(game, model_file, texture_file):
    model = json.loads(model_file.read_text(encoding="utf-8"))
    textures = model["textures"]
    if not textures or len(set(textures.values())) != 1 or "parent" in model or not model["elements"]:
        raise ValueError("Capture fixtures require a standalone model and one texture atlas")
    with Image.open(texture_file) as atlas:
        if atlas.format != "PNG":
            raise ValueError("Fixture texture must be a PNG")
        atlas.verify()
    pack = game / "resourcepacks/mcfr_capture"
    assets = pack / "assets"
    model["textures"] = dict.fromkeys(textures, TEXTURE_ID)
    write_json(assets / "mcfr_capture/models/block/specimen.json", model)
    texture = assets / "mcfr_capture/textures/block/specimen.png"
    texture.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(texture_file, texture)
    write_json(assets / "minecraft/blockstates/carved_pumpkin.json", {"variants": {
        f"facing={name}": {"model": "mcfr_capture:block/specimen", "y": angle}
        for name, angle in FACINGS.items()
    }})
    pack_metadata(pack, [75, 0])


def stage_world(game, camera=CAMERA, facings=FACINGS, bright_end_grain=False):
    world = game / "saves" / WORLD_NAME
    pack = world / "datapacks/mcfr_capture"
    pack_metadata(pack, [94, 1])
    functions = pack / "data/mcfr_capture/function"
    functions.mkdir(parents=True)
    for facing in facings:
        block_state = f"{BLOCK}[facing={facing}]"
        (functions / f"{facing}.mcfunction").write_text(
            f"setblock 0 80 0 {block_state}\n"
            f"tp @s {camera}\n"
            f"execute if block 0 80 0 {block_state} run say MCFR_F2_STATE_{facing}_PASS\n",
            encoding="utf-8",
        )
    end_lighting = (
        "setblock 0 80 -1 minecraft:light[level=15]\n"
        "setblock 0 80 1 minecraft:light[level=15]\n"
        "effect give @s minecraft:night_vision infinite 0 true\n"
    ) if bright_end_grain else ""
    (functions / "stage.mcfunction").write_text(
        "gamemode spectator @s\n"
        "time set 6000\n"
        "weather clear\n"
        "fill -7 79 -7 7 79 7 minecraft:light_gray_concrete\n"
        "setblock -1 82 -1 minecraft:light[level=15]\n"
        "setblock 1 82 1 minecraft:light[level=15]\n"
        f"{end_lighting}say MCFR_F2_STAGE_READY\n", encoding="utf-8",
    )

    def dimension(kind, generator):
        return nbt.Compound({"type": nbt.String(kind), "generator": generator})

    def noise(settings, biome):
        return nbt.Compound({"type": nbt.String("minecraft:noise"), "settings": nbt.String(settings),
                             "biome_source": nbt.Compound(biome)})

    flat = nbt.Compound({"type": nbt.String("minecraft:flat"), "settings": nbt.Compound({
        "biome": nbt.String("minecraft:plains"), "features": nbt.Byte(0), "lakes": nbt.Byte(0),
        "layers": nbt.List[nbt.Compound]([
            nbt.Compound({"height": nbt.Int(1), "block": nbt.String("minecraft:bedrock")}),
            nbt.Compound({"height": nbt.Int(1), "block": nbt.String("minecraft:grass_block")}),
        ]),
        "structure_overrides": nbt.List[nbt.String]([]),
    })})
    dimensions = nbt.Compound({
        "minecraft:overworld": dimension("minecraft:overworld", flat),
        "minecraft:the_nether": dimension("minecraft:the_nether", noise("minecraft:nether", {
            "type": nbt.String("minecraft:multi_noise"), "preset": nbt.String("minecraft:nether"),
        })),
        "minecraft:the_end": dimension("minecraft:the_end", noise("minecraft:end", {
            "type": nbt.String("minecraft:the_end"),
        })),
    })
    level = nbt.Compound({
        "DataVersion": nbt.Int(DATA_VERSION), "version": nbt.Int(19133), "LevelName": nbt.String(WORLD_NAME),
        "GameType": nbt.Int(1), "Difficulty": nbt.Byte(0), "initialized": nbt.Byte(1),
        "allowCommands": nbt.Byte(1), "Time": nbt.Long(6000), "DayTime": nbt.Long(6000),
        "Version": nbt.Compound({"Name": nbt.String(VERSION), "Id": nbt.Int(DATA_VERSION),
                                 "Series": nbt.String("main"), "Snapshot": nbt.Byte(0)}),
        "spawn": nbt.Compound({"dimension": nbt.String("minecraft:overworld"),
                               "pos": nbt.IntArray([0, 81, -3]), "yaw": nbt.Float(0), "pitch": nbt.Float(0)}),
        "game_rules": nbt.Compound({name: nbt.Byte(0) for name in (
            "minecraft:advance_time", "minecraft:advance_weather", "minecraft:spawn_mobs",
        )}),
        "DataPacks": nbt.Compound({"Enabled": nbt.List[nbt.String](["vanilla", "file/mcfr_capture"]),
                                   "Disabled": nbt.List[nbt.String]([])}),
        "enabled_features": nbt.List[nbt.String](["minecraft:vanilla"]),
        "WorldGenSettings": nbt.Compound({"seed": nbt.Long(0), "generate_features": nbt.Byte(0),
                                          "bonus_chest": nbt.Byte(0), "dimensions": dimensions}),
    })
    nbt.File({"Data": level}, gzipped=True).save(world / "level.dat")
    (game / "screenshots").mkdir()
    (game / "options.txt").write_text(
        'version:4671\nonboardAccessibility:false\ntutorialStep:none\nrenderDistance:5\nsimulationDistance:5\n'
        'maxFps:30\nguiScale:2\nfov:0.0\nfullscreen:false\npauseOnLostFocus:false\n'
        'resourcePacks:["vanilla","file/mcfr_capture"]\nincompatibleResourcePacks:[]\n',
        encoding="utf-8",
    )


def prepare_client(probe, work, game):
    # Reuse only the frozen launcher asset downloader. Its old furniture mods are excluded.
    prepare = runpy.run_path(str(probe.resolve()))["prepare"]
    prepare.__globals__["MODS"] = {VERSION: []}
    _, client, assets, index, libraries = prepare(VERSION, work, None)
    if digest(client) != CLIENT_SHA256:
        raise ValueError("Unexpected Minecraft 1.21.11 client digest")
    return [
        "java", "-Xmx2G", "-XX:ActiveProcessorCount=4", "-cp", os.pathsep.join(map(str, [client, *libraries])),
        "net.fabricmc.loader.impl.launch.knot.KnotClient", "--username", USERNAME,
        "--version", VERSION, "--gameDir", str(game), "--assetsDir", str(assets),
        "--assetIndex", index, "--accessToken", "0", "--width", str(SIZE[0]), "--height", str(SIZE[1]),
        "--quickPlaySingleplayer", WORLD_NAME,
    ]


def wait_for(process, condition, reason, seconds):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"Minecraft exited before {reason}: {process.returncode}")
        result = condition()
        if result:
            return result
        time.sleep(0.35)
    raise TimeoutError(f"Timed out waiting for {reason}")


def visible_window(process):
    try:
        windows = xdo("search", "--all", "--onlyvisible", "--pid", process.pid, "--name", "^Minecraft").split()
    except subprocess.CalledProcessError as error:
        if error.returncode == 1:
            return None
        raise
    if len(windows) > 1:
        raise RuntimeError("More than one visible Minecraft client window")
    return int(windows[0]) if windows else None


def game_command(process, window, log, command, marker):
    offset = log.stat().st_size
    xdo("windowfocus", "--sync", window)
    xdo("key", "--clearmodifiers", "t")
    time.sleep(0.55)
    xdo("type", "--clearmodifiers", "--delay", "25", command)
    xdo("key", "--clearmodifiers", "Return")

    def server_ack():
        with log.open("rb") as stream:
            stream.seek(offset)
            for line in stream.read().decode("utf-8", errors="replace").splitlines():
                if "[Server thread/" in line and line.endswith(f"[{USERNAME}] {marker}"):
                    return line
        return None

    return wait_for(process, server_ack, marker, 35)


def take_photos(command, game, output, camera=CAMERA, facings=FACINGS):
    log = output / "client.log"
    rows = []
    with log.open("wb") as stream, subprocess.Popen(
        command, cwd=game, stdout=stream, stderr=subprocess.STDOUT,
    ) as process:
        try:
            wait_for(process, lambda: f"{USERNAME} joined the game" in log.read_text(
                encoding="utf-8", errors="replace"), "singleplayer join", 150)
            window = wait_for(process, lambda: visible_window(process), "client window", 30)
            xdo("windowfocus", "--sync", window)
            time.sleep(4)
            xdo("mousemove", "--window", window, SIZE[0] // 2, SIZE[1] // 2)
            xdo("click", 1)
            time.sleep(1)
            game_command(process, window, log, "/function mcfr_capture:stage", "MCFR_F2_STAGE_READY")
            for facing in facings:
                angle = FACINGS[facing]
                proof = game_command(process, window, log, f"/function mcfr_capture:{facing}",
                                     f"MCFR_F2_STATE_{facing}_PASS")
                time.sleep(3)
                xdo("key", "--clearmodifiers", "F1")
                try:
                    result = collect(game, output / "native" / facing, facing, window, process.pid, *SIZE)
                finally:
                    xdo("key", "--clearmodifiers", "F1")
                rows.append({"facing": facing, "rotation_y": angle, "block": BLOCK, "position": [0, 80, 0],
                             "camera": camera, "server_state_verified": True, "server_log_line": proof,
                             "capture": result})
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=20)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
    return rows


def comparison_image(output, rows):
    cell_w, cell_h = 512, 342
    margin, label = 12, 28
    row_count = (len(rows) + 1) // 2
    sheet = Image.new("RGB", (cell_w * 2 + margin * 3, (cell_h + label) * row_count + margin * (row_count + 1)), "#22272d")
    draw = ImageDraw.Draw(sheet)
    for index, row in enumerate(rows):
        facing = row["facing"]
        source = output / "native" / facing / row["capture"]["file"]
        if digest(source) != row["capture"]["sha256"]:
            raise ValueError(f"F2 hash changed for {facing}")
        x = margin + (index % 2) * (cell_w + margin)
        y = margin + (index // 2) * (cell_h + label + margin)
        draw.text((x, y + 5), facing.upper(), fill="white")
        with Image.open(source) as original:
            left = (original.width - cell_w) // 2
            top = (original.height - cell_h) // 2
            panel = original.crop((left, top, left + cell_w, top + cell_h))
            sheet.paste(panel.convert("RGB"), (x, y + label))
    sheet.save(output / "instant-comparison.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fixture", required=True)
    parser.add_argument("--profile", choices=("standard", "detail"), default="standard")
    parser.add_argument("--legacy-probe", type=Path, required=True)
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.profile == "detail" and args.fixture not in DETAIL_SHOTS:
        parser.error(f"No detail camera is defined for {args.fixture!r}")
    standard_camera = BENCH_CAMERA if args.fixture in ROSEWOOD_BENCHES_09 else CAMERA
    camera, facings = DETAIL_SHOTS[args.fixture] if args.profile == "detail" else (standard_camera, tuple(FACINGS))
    model, texture = fixture_files(args.fixture)
    work, output = args.work.resolve(), args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    game = work / "game"
    stage_resources(game, model, texture)
    stage_world(game, camera, facings, bright_end_grain=args.fixture == "rw_211" and args.profile == "detail")
    command = prepare_client(args.legacy_probe, work / "client-cache", game)
    rows = take_photos(command, game, output, camera, facings)
    if tuple(row["facing"] for row in rows) != facings:
        raise RuntimeError("Expected exactly one native F2 PNG for each requested facing")
    comparison_image(output, rows)
    write_json(output / "report.json", {
        "fixture": args.fixture, "input_commit": os.environ.get("GITHUB_SHA"),
        "minecraft_version": VERSION, "client_sha256": CLIENT_SHA256,
        "model_sha256": digest(model), "texture_sha256": digest(texture),
        "test_mode": "visual resource-pack override in a disposable world",
        "capture_profile": args.profile, "requested_facings_verified": True,
        "four_facing_states_verified": facings == tuple(FACINGS), "visual_quality_approved": False,
        "instant_image": "instant-comparison.png", "captures": rows,
    })


if __name__ == "__main__":
    main()
