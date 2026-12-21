"""Box mode: asks for the level cap -> every pair in pokemon_list.xlsx in images/box.png, with the game and the cap
on top. The cap is kept in run_config.json, where gym mode reads it. Its default is the highest level among the
next leader's Pokémon, or the lowest if upper_cap is false."""
from __future__ import annotations

import os

from ..core import paths
from ..core.settings import LEVEL_MAX, LEVEL_MIN
from ..rendering import render
from ..run import lists, run_config
from ..run.run_config import Config


def default_level_cap(config: Config) -> tuple[int | None, str]:
    """(level, why): the next leader's highest or lowest level or, if it isn't known, the saved cap.
    (None, "") without one. In a romhack it says that the level is the base game's."""
    cap, name = ("max", "highest") if config["rules"].get("upper_cap", True) else ("min", "lowest")
    if os.path.exists(paths.GYM_LIST):
        following = lists.next_leader(run_config.leader_order(config), lists.load_teams())
        level = next((leader.get("levels", {}).get(cap) for leader in config["leaders"]
                      if following and leader["name"] == following[1]), None)
        if run_config.valid_level(level):
            if config.get("romhack_name"):
                name += " base game"
            return level, f"{following[1]}'s {name} lvl"
    saved = run_config.level_cap(config)
    return saved, "the last one used" if saved else ""


def ask_level_cap(default: int | None, why: str) -> int:
    """Asks for the level cap. Enter = default, if there is one."""
    enter = f", Enter = {default}, {why}" if default else ""
    print()
    while True:
        typed = input(f"Lvl cap ({LEVEL_MIN} to {LEVEL_MAX}{enter}): ").strip()
        if not typed and default:
            return default
        if typed.isdecimal() and run_config.valid_level(int(typed)):
            return int(typed)
        print(f"\n  Please type a whole number from {LEVEL_MIN} to {LEVEL_MAX}.\n")


def run() -> None:
    config = run_config.load()          # stops if init_run hasn't been run
    rows = lists.load_rows()
    level_cap = ask_level_cap(*default_level_cap(config))
    progress = config["progress"]
    if level_cap != progress.get("level_cap"):
        progress["level_cap"] = level_cap
        run_config.save(config)
    # winners are only marked with the winners clause, chosen in init_run (without the starter, with the childhood
    # friend clause: gym leaves it out of them)
    winners = progress.get("winners", ()) if config["rules"].get("winners_banned") else ()
    render(rows, paths.BOX_IMAGE, level_cap=level_cap, winners=winners)
