"""Box mode: asks for the level cap -> every pair in pokemon_list.xlsx in images/box.png, with the game and the cap
on top. The cap is kept in run_config.json, where gym_start reads it. Its default is the highest level among the
next leader's Pokémon, or the lowest if upper_cap is false. A cap the user types that isn't that one is their own
(progress.custom_cap): it's the default until the next gym, which goes back to the next leader's.
Before that, the soul overdrive of the pairs is checked (overdrive.py), and the forms of the Pokémon that the list
doesn't say are asked and written in it (forms.py)."""
from __future__ import annotations

from ..core import paths
from ..core.pairs import box_order
from ..core.settings import LEVEL_MAX, LEVEL_MIN
from ..rendering import render
from ..run import lists, run_config
from ..run.run_config import Config
from . import forms, overdrive


def default_level_cap(config: Config) -> tuple[int | None, str]:
    """(level, why): the user's own cap until the next gym, else the next leader's highest or lowest level or, if it
    isn't known, the saved cap. (None, "") without one."""
    saved = run_config.level_cap(config)
    if saved and config["progress"].get("custom_cap"):
        return saved, "your own, until the next gym"
    level, why = lists.leader_cap(config)
    if level:
        return level, why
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
    lists.remind_started(config)
    overdrive.check(config)
    forms.check(config)
    rows = box_order(lists.load_rows())         # in the image only: the list stays as it is
    level_cap = ask_level_cap(*default_level_cap(config))
    progress = config["progress"]
    custom = level_cap != lists.leader_cap(config)[0]        # the user's own, until the next gym
    if (level_cap, custom) != (progress.get("level_cap"), progress.get("custom_cap", False)):
        progress["level_cap"], progress["custom_cap"] = level_cap, custom
        run_config.save(config)
    render(rows, paths.BOX_IMAGE, level_cap=level_cap)      # the tributed pairs (#) are drawn in gold
