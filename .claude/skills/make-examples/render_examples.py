"""Run inside a scratch copy by make_examples.py (its app/ first on the path): draws the examples of one game and
prints "made <file> <size>" for each.

    python render_examples.py <scratch folder> <examples.json> <game> <output folder>
"""
from __future__ import annotations

import json
import os
import sys

root, spec_file, game, out = sys.argv[1:5]
sys.path.insert(0, root)
os.chdir(root)
from PIL import Image  # noqa: E402

import app  # noqa: E402

assert app.__file__.startswith(root), app.__file__
from app.core import paths, static  # noqa: E402
from app.core.pairs import box_order  # noqa: E402
from app.core.settings import GYM_SIZE  # noqa: E402
from app.modes.encounters import UNTIL  # noqa: E402
from app.modes.gym_finish import final_rows  # noqa: E402
from app.rendering import render  # noqa: E402
from app.rendering.region_map import render_map  # noqa: E402
from app.rendering.summary import render_summary  # noqa: E402
from app.run import run_config  # noqa: E402

config = run_config.load()
ORDER = run_config.leader_order(config)


def leader(name: str) -> tuple:
    for number, found in ORDER:
        if found == name or (name == "Elite Four" and number is None):
            return number, found
    sys.exit(f"No leader {name} in {game}")


def cap(name: str) -> int:
    entry = next(e for e in config["leaders"] if e["name"] == name)
    return entry["levels"]["max"]


def resized(source: str, target: str, height: int = 0, width: int = 0) -> None:
    with Image.open(source) as im:
        if height:
            size = (round(im.width * height / im.height), height)
        else:
            size = (width, round(im.height * width / im.width))
        im.convert("RGBA").resize(size, Image.LANCZOS).save(target)
    print(f"made {os.path.basename(target)} {size[0]}x{size[1]}")


def rows_of(item: dict) -> list[tuple]:
    rows = [tuple(r) for r in item["rows"]]
    return box_order(rows) if item.get("box_order") else rows


def main() -> None:
    with open(spec_file, encoding="utf-8") as f:
        spec = {k: v for k, v in json.load(f).items() if not k.startswith("_")}
    work = os.path.join(root, "examples_work")
    os.makedirs(work, exist_ok=True)
    for name, item in spec.items():
        if item["game"] != game:
            continue
        raw = os.path.join(work, name + ".png")
        if item["kind"] == "table":
            fighting = leader(item["leader"]) if item.get("leader") else None
            options = {"slots": GYM_SIZE if fighting else 0, **item.get("options", {})}
            level_cap = item.get("level_cap") or (cap(fighting[1]) if fighting else None)
            render(rows_of(item), raw, fighting, level_cap=level_cap, **options)
        elif item["kind"] == "encounters":
            heading = UNTIL.format(static.milestones(config["game"])[item["leader"]]["gym"])
            render(rows_of(item), raw, draw_unknown=False, heading=heading)
            render_map([r[3] for r in item["rows"]], os.path.join(work, name + "_map.png"), heading)
            resized(os.path.join(work, name + "_map.png"), os.path.join(out, name + "_map.png"),
                    width=item["map_width"])
        elif item["kind"] == "summary":
            alive = [tuple(r) for r in item["pool"]]
            for number, found in ORDER:
                team = alive[:GYM_SIZE]
                deaths = item["deaths"].get("Elite Four" if number is None else found, [])
                render(final_rows(team, deaths, [], []), paths.gym_image(number, found, paths.END), (number, found),
                       level_cap=cap(found), won=True, slots=GYM_SIZE)
                alive = [r for r in alive if r[1] not in deaths]
            render_summary(config, raw)
        resized(raw, os.path.join(out, name + ".png"), height=item["height"])


main()
