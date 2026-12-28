"""Select the approved representative set or one named capture fixture."""

import argparse
import json
from pathlib import Path
import re
import sys


FIXTURES = Path(__file__).resolve().parent / "fixtures"
REPRESENTATIVE = (
    "green_dining_chair",
    "small_wooden_table",
    "large_oak_table",
    "oak_wardrobe",
    "large_metal_shelves",
    "red_comfy_couch",
    "large_oak_bed",
    "chrome_sink",
    "small_blue_lamp",
)

WOODEN_CHAIRS_01 = (
    "rw_227",
    "rw_316",
    "rw_413",
    "rw_415",
    "rw_108",
    "rw_121",
    "rw_230",
    "rw_277",
    "rw_283",
)

ROSEWOOD_BENCHES_09 = (
    "rw_020", "rw_072", "rw_118", "rw_211", "rw_221",
    "rw_266", "rw_278", "rw_355", "rw_364",
)


DETAIL_SHOTS = {
    "chrome_sink": ("-0.33 80.65 -0.69 -35 49", ("north", "west")),
    "small_blue_lamp": ("-0.10 78.55 -0.36 -35 -12", ("east", "west")),
    "rw_118": ("-0.12 79.56 -1.82 -24 23", ("east", "west")),
    "rw_211": ("0.14 79.14 -1.70 -16 18", ("east", "west")),
}

DETAIL_PRESETS = {
    "detail_review": ("chrome_sink", "small_blue_lamp"),
    "rosewood_bench_detail": ("rw_118", "rw_211"),
}


def select_fixtures(selection):
    if selection in DETAIL_PRESETS:
        names = DETAIL_PRESETS[selection]
    elif selection.endswith("_detail"):
        fixture = selection.removesuffix("_detail")
        if fixture not in DETAIL_SHOTS:
            raise ValueError(f"No detail camera for {fixture!r}")
        names = (fixture,)
    else:
        presets = {"representative_9": REPRESENTATIVE, "wooden_chairs_01": WOODEN_CHAIRS_01,
                   "rosewood_benches_09": ROSEWOOD_BENCHES_09}
        names = presets.get(selection, (selection,))
    for name in names:
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", name):
            raise ValueError(f"Invalid fixture ID: {name!r}")
        directory = FIXTURES / name
        if not all((directory / file).is_file() for file in ("model.json", "texture.png")):
            raise ValueError(f"Missing model or texture for {name}")
    return names


def selection_from_issue(event, commit):
    issue = event["issue"]
    owner = "sanato-nb"
    if (event["repository"]["full_name"] != f"{owner}/Minecraft_Furniture_Style_Research"
            or event["action"] != "opened"
            or issue["user"]["login"] != owner
            or event["sender"]["login"] != owner
            or not issue["title"].startswith("[Furniture Capture] ")):
        raise ValueError("Only new capture requests from the repository owner are accepted")
    body = issue.get("body") or ""
    if len(body) > 4096:
        raise ValueError("Capture request is too long")
    request = json.loads(body)
    if (not isinstance(request, dict) or request.keys() != {"fixture", "commit"}
            or not isinstance(request["fixture"], str)):
        raise ValueError("Issue body must be a JSON object containing only fixture and commit")
    if not commit or request["commit"] != commit:
        raise ValueError("Requested commit differs from main at issue creation; use the latest main SHA")
    return request["fixture"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("selection", nargs="?")
    mode.add_argument("--issue-event", type=Path)
    parser.add_argument("--commit")
    args = parser.parse_args()
    try:
        selection = (selection_from_issue(json.loads(args.issue_event.read_text(encoding="utf-8")), args.commit)
                     if args.issue_event else args.selection)
        fixtures = select_fixtures(selection)
    except (TypeError, ValueError, KeyError) as error:
        sys.exit(str(error))
    print(f"selection={selection}")
    print("fixtures=" + json.dumps(fixtures))
    print("profile=" + ("detail" if selection in DETAIL_PRESETS or selection.endswith("_detail") else "standard"))
    print(f"count={len(fixtures)}")


if __name__ == "__main__":
    main()
