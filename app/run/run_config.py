"""run_data/run_config.json: the game, the players, the rules and the leaders of this run, written by init_run, and
its progress, kept up to date by later modes: level_cap (box and gym_finish), tributes (gym_finish) and started
(the gym started and not finished, for the menu, which can't read gym_list.xlsx)."""
from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict, Optional, Tuple

from ..core import paths
from ..core.files import rel
from ..core.settings import GAMES, LEVEL_MAX, LEVEL_MIN

Config = Dict[str, Any]                 # the content of run_config.json
Leader = Tuple[Optional[int], str]     # (gym number, name). The Elite Four has no number

ELITE_FOUR = "Elite Four"      # its name, unless the game has elite_four_name

NOT_SET_UP = "There's no run yet. Use init_run first."
GYM_STARTED = "The gym against {} was started: use gym_finish after the fight."
NOT_FINISHED = "This run wasn't finished: init_run was interrupted. Use end_run, and then init_run again."


def _dump(data: Config) -> str:
    """JSON that's easy to read: one line per player, leader, rule..."""
    def line(value: Any) -> str:
        return json.dumps(value, ensure_ascii=False)

    parts = []
    for key, value in data.items():
        if isinstance(value, dict) and value:
            text = "{\n" + ",\n".join(f"    {line(k)}: {line(v)}" for k, v in value.items()) + "\n  }"
        elif isinstance(value, list) and value:
            text = "[\n" + ",\n".join(f"    {line(v)}" for v in value) + "\n  ]"
        else:
            text = line(value)
        parts.append(f"  {line(key)}: {text}")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def save(data: Config) -> None:
    text = _dump(data)
    with open(paths.RUN_CONFIG, "w", encoding="utf-8") as f:
        f.write(text)
    print("Saved", rel(paths.RUN_CONFIG))


def load() -> Config:
    """The run config. Stops the program if init_run hasn't been run (or the file is broken)."""
    try:
        with open(paths.RUN_CONFIG, encoding="utf-8") as f:
            data = json.load(f)
        if len(data["players"]) != 2:
            raise ValueError("it must have exactly 2 players")
        for key, kind in (("game", str), ("rules", dict), ("progress", dict), ("leaders", list)):
            if not isinstance(data.get(key), kind):
                raise ValueError(f"'{key}' is missing or wrong; runs made by an earlier version can't be used")
        if data["game"] not in GAMES:
            raise ValueError(f"'{data['game']}' isn't one of the supported games")
        for entry in data["players"] + data["leaders"]:
            if not _file_name(entry.get("image")):
                raise ValueError(f"{entry.get('image')!r} isn't the name of an image of the run")
        return data
    except FileNotFoundError:
        sys.exit(NOT_FINISHED if paths.runs() else NOT_SET_UP)
    except Exception as e:
        sys.exit(f'{rel(paths.RUN_CONFIG)} is not valid ({e}). Use end_run and then init_run.')


def started_gym() -> str | None:
    """progress.started of the active run, for the menu: the leader whose gym is started, or None. Never stops: the
    menu works without a run, or with one that isn't valid."""
    try:
        with open(paths.RUN_CONFIG, encoding="utf-8") as f:
            started = json.load(f)["progress"].get("started")
        return started if isinstance(started, str) else None
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return None


def _file_name(name: object) -> bool:
    """True if name is only the name of a file, so it's looked for in the folder of the run and nowhere else."""
    return (isinstance(name, str) and name not in ("", ".", "..") and not any(c in name for c in "/\\:")
            and os.path.basename(name) == name)


def game_name(config: Config) -> str:
    """The name shown in the images: the romhack's or, without one, the base game's."""
    return config.get("romhack_name") or GAMES[config["game"]]["name"]


def valid_level(value: object) -> bool:
    return type(value) is int and LEVEL_MIN <= value <= LEVEL_MAX


def level_cap(config: Config) -> int | None:
    """The level cap saved by box mode, or None."""
    value = config["progress"].get("level_cap")
    return value if valid_level(value) else None


def elite_four_name(game: str) -> str:
    """What the game calls the Elite Four, e.g. Champion Cup in Sword/Shield: its name in the list of
    leaders, gym_list.xlsx and the banner."""
    return GAMES[game].get("elite_four_name", ELITE_FOUR)


def fight_order(game: str, gyms: list[dict[str, Any]], elite_four: dict[str, Any]) -> list[dict[str, Any]]:
    """The leaders in the order they're fought: the Elite Four goes last, or after gym elite_four_after in the
    games that continue with more gyms (Johto, then Kanto)."""
    after = GAMES[game].get("elite_four_after", len(gyms))
    return gyms[:after] + [elite_four] + gyms[after:]


def leader_order(config: Config) -> list[Leader]:
    """[(gym number, name)] of the run's leaders, in the order they're fought. The Elite Four has no number (None)."""
    return [(leader["number"], leader["name"]) for leader in config["leaders"]]
