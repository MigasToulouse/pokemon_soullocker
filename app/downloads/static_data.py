"""Rebuilds the data files in app/static/data when they're missing: leaders_levels.json and
location_encounters.json, for every game, from the Nuzlocke Tracker data. They come with the program, so
this is only a fallback for init_run. Changes here must keep giving the same files as the ones in the repository."""
from __future__ import annotations

import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from ..core.files import rel
from ..core.settings import (
    GAMES,
    LEADERS_LEVELS,
    LEAGUES_URL,
    LOCATION_ENCOUNTERS,
    LOCATION_FIXES,
    POKEMON_THREADS,
    ROUTES_URL,
)
from ..core.web import get_text
from ..run.run_config import elite_four_name

LEVELS_COMMENT = (
    "Lowest (min) and highest (max) level among each leader's Pokémon, for each game in games.json. The names are "
    "the ones in its gyms. Elite Four (Champion Cup in Sword/Shield) includes the champion (except in Black/White: "
    "Alder is only fought after the story). Sources: Nuzlocke Tracker data (github.com/domtronn/nuzlocke.data), "
    "checked against pokemondb.net.")
LOCATIONS_COMMENT = (
    "Locations of each game in games.json where Pokémon can be obtained (wild, gift or trade), in play order. "
    "Source: Nuzlocke Tracker data (github.com/domtronn/nuzlocke.data), with some misspellings corrected.")

# battle ids in the league files. Gyms: "3", "8a", "1n" (normal difficulty), "k1" (Kanto). "1c" is challenge mode
GYM_ID = re.compile(r"k?\d+[abn]?")
ELITE_ID = re.compile(r"e\d[abn]?|c\d?|ca|cn|ec")       # members, then the champion


# ---------- locations ----------
def parse_locations(text: str) -> list[str]:
    """Each line is "Location|encounter1,encounter2,..." (wild, gift and trade Pokémon). "--" lines are
    battles and "#" lines are comments. Locations without any Pokémon are skipped, and
    known misspellings corrected."""
    names = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("--", "#")):
            continue
        name, _, encounters = line.partition("|")
        if encounters.strip(" ,"):
            names.append(LOCATION_FIXES.get(name.strip(), name.strip()))
    return list(dict.fromkeys(n for n in names if n))       # no duplicates, order kept


# ---------- levels ----------
def parse_battles(text: str) -> list[tuple[str, str, list[int]]]:
    """[(id, trainer, levels)]. A battle is a line "--id|Trainer|..." and then one "pokemon|level|..." per Pokémon."""
    battles = []
    for line in text.splitlines():
        parts = line.strip().split("|")
        if parts[0].startswith("--"):
            battles.append((parts[0][2:], parts[1].strip() if len(parts) > 1 else "", []))
        elif battles and len(parts) > 1 and not parts[0].startswith("#") and parts[1].strip().isdecimal():
            battles[-1][2].append(int(parts[1]))
    return battles


def _same_trainer(name: str, trainer: str) -> bool:
    """The files write some names differently:
    'Island Kahuna Hala', 'Champion Leon', 'Erica', 'Chili, Cress or Cilan'."""
    words = [set(re.findall(r"\w+", n.lower().replace("erica", "erika"))) - {"or"} for n in (name, trainer)]
    return bool(words[0]) and words[0] <= words[1]


def game_levels(game: str, text: str) -> dict[str, dict[str, int]]:
    """{leader: {"min", "max"}} of a game, in the order of its gyms and then the Elite Four."""
    data = GAMES[game]
    battles = parse_battles(text)
    levels = {}
    for gym in data["gyms"]:
        name = gym["name"]
        found = [b[2] for b in battles if b[2] and GYM_ID.fullmatch(b[0]) and _same_trainer(name, b[1])]
        levels[name] = found[-1] if found else []           # earlier ones are training battles (Korrina)
    elite = []
    for name in data["elite_four"] + [data["champion"]]:
        found = [b[2] for b in battles if b[2] and ELITE_ID.fullmatch(b[0]) and _same_trainer(name, b[1])]
        if not found:
            raise ValueError(f"{name} isn't in the data")
        elite += found[0]                                   # later ones are rematches
    levels[elite_four_name(game)] = elite
    levels.update(data.get("level_fixes", {}))              # known mistakes in the source
    for name, found in levels.items():
        if not found:
            raise ValueError(f"{name} isn't in the data")
    return {name: {"min": min(found), "max": max(found)} for name, found in levels.items()}


# ---------- files ----------
def _dump(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False)


def _write(path: str, comment: str, entries: list[str]) -> None:
    """Writes the file in one go, so it's never left half made."""
    body = ",\n".join([f'  "_comment": {_dump(comment)}'] + entries)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".tmp", "w", encoding="utf-8", newline="\n") as f:
        f.write("{\n" + body + "\n}\n")
    os.replace(path + ".tmp", path)
    print("Created", rel(path))


def _fetch(url: str, key: str) -> dict[str, str]:
    """{game: text of its file}. Games that share a file download it once."""
    files = sorted({data[key] for data in GAMES.values()})
    with ThreadPoolExecutor(POKEMON_THREADS) as pool:
        texts = dict(zip(files, pool.map(lambda name: get_text(url.format(name)), files)))
    return {game: texts[data[key]] for game, data in GAMES.items()}


def create_levels() -> None:
    """Makes leaders_levels.json again, for every game."""
    entries = []
    for game, text in _fetch(LEAGUES_URL, "league_file").items():
        lines = [f"    {_dump(name)}: {_dump(levels)}" for name, levels in game_levels(game, text).items()]
        entries.append(f"  {_dump(game)}: {{\n" + ",\n".join(lines) + "\n  }")
    _write(LEADERS_LEVELS, LEVELS_COMMENT, entries)


def create_locations() -> None:
    """Makes location_encounters.json again, for every game."""
    entries = []
    for game, text in _fetch(ROUTES_URL, "route_file").items():
        names = parse_locations(text)
        if not names:
            raise ValueError(f"no locations for {game}")
        entries.append(f"  {_dump(game)}: [\n" + ",\n".join(f"    {_dump(n)}" for n in names) + "\n  ]")
    _write(LOCATION_ENCOUNTERS, LOCATIONS_COMMENT, entries)


def restore_missing() -> None:
    """Creates the data files that are missing. Existing ones are never changed. Stops if one can't be made."""
    for path, create in ((LEADERS_LEVELS, create_levels), (LOCATION_ENCOUNTERS, create_locations)):
        if os.path.exists(path):
            continue
        print(f"\n{rel(path)} is missing. Downloading its data for every game...")
        try:
            create()
        except Exception as e:
            sys.exit(f"Couldn't create {rel(path)} ({e}).\nCheck the connection and run init_run again, or restore "
                     "the file from the repository. No run was created.")
