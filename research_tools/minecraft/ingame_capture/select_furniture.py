"""Select the approved representative set or one named capture fixture."""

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


DETAIL_SHOTS = {
    "chrome_sink": ("-0.33 80.65 -0.69 -35 49", ("north", "west")),
    "small_blue_lamp": ("-0.10 78.55 -0.36 -35 -12", ("east", "west")),
}


def select_fixtures(selection):
    if selection.endswith("_detail"):
        fixture = selection.removesuffix("_detail")
        if fixture not in DETAIL_SHOTS:
            raise ValueError(f"No detail camera for {fixture!r}")
        names = (fixture,)
    else:
        names = {"representative_9": REPRESENTATIVE, "detail_review": tuple(DETAIL_SHOTS)}.get(selection, (selection,))
    for name in names:
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,63}", name):
            raise ValueError(f"Invalid fixture ID: {name!r}")
        directory = FIXTURES / name
        if not all((directory / file).is_file() for file in ("model.json", "texture.png")):
            raise ValueError(f"Missing model or texture for {name}")
    return names


if __name__ == "__main__":
    try:
        print("fixtures=" + json.dumps(select_fixtures(sys.argv[1])))
    except ValueError as error:
        sys.exit(str(error))
