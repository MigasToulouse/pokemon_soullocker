"""Rebuilds the data files in app/static/data when they're missing: leaders_levels.json and
location_encounters.json, for every game, from the Nuzlocke Tracker data, and pokemon_forms.json from PokeAPI.
They come with the program, so this is only a fallback for init_run. Changes here must keep giving the same files as
the ones in the repository."""
from __future__ import annotations

import json
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from typing import Any

from ..core.files import rel
from ..core.pairs import REGIONS
from ..core.settings import (
    GAMES,
    LEADERS_LEVELS,
    LEAGUES_URL,
    LOCATION_ENCOUNTERS,
    LOCATION_FIXES,
    MILESTONES,
    POKEAPI_SPECIES_LIST_URL,
    POKEAPI_SPECIES_URL,
    POKEMON_FORMS,
    POKEMON_THREADS,
    ROUTES_URL,
)
from ..core.web import get_json, get_text
from ..run.run_config import elite_four_name

LEVELS_COMMENT = (
    "Lowest (min) and highest (max) level among each leader's Pokémon, for each game in games.json. The names are "
    "the ones in its gyms. Elite Four (Champion Cup in Sword/Shield) includes the champion (except in Black/White: "
    "Alder is only fought after the story). Sources: Nuzlocke Tracker data (github.com/domtronn/nuzlocke.data), "
    "checked against pokemondb.net.")
LOCATIONS_COMMENT = (
    "Locations of each game in games.json where Pokémon can be obtained (wild, gift or trade), in play order. "
    "Source: Nuzlocke Tracker data (github.com/domtronn/nuzlocke.data), with some misspellings corrected.")
MILESTONES_COMMENT = (
    "For each game, each leader in the order they're fought: what's cleared (gym, shown as 'Encounters until {gym} is "
    "cleared') and every location of location_encounters.json where Pokémon can be caught before that leader is "
    "beaten. Made from the Nuzlocke Tracker data (a location is before the first leader whose battle comes after it), "
    "with milestone_fixes of games.json. Encounters mode shows only those of the next leader not beaten; Scarlet and "
    "Violet are open, so they have none.")
OPEN_GAMES = {"scarlet", "violet"}       # open world: no leader blocks any location
FORMS_COMMENT = (
    "Species whose female looks different from the male (gender), and the regional forms of each species (regions), "
    "from PokeAPI (has_gender_differences and varieties; Pikachu's caps aren't forms). Box asks which one when a "
    "Pokémon cell doesn't say it, and init_run downloads their sprites.")
ALL_SPECIES = 100000                    # more than there are: the whole Pokédex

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


def species_forms(species: str, data: dict[str, Any]) -> tuple[bool, list[str]]:
    """(whether its female looks different, its regions) from the PokeAPI species data."""
    names = [form["pokemon"]["name"] for form in data.get("varieties", [])]
    regions = [region for region in REGIONS.values()
               if any(n == f"{species}-{region}" or n.startswith(f"{species}-{region}-") and not n.endswith("-cap")
                      for n in names)]
    return bool(data.get("has_gender_differences")), regions


def create_forms() -> None:
    """Makes pokemon_forms.json again, from every species of PokeAPI."""
    species = [s["name"] for s in get_json(POKEAPI_SPECIES_LIST_URL.format(ALL_SPECIES))["results"]]
    with ThreadPoolExecutor(POKEMON_THREADS) as pool:
        found = dict(zip(species, pool.map(lambda s: species_forms(s, get_json(POKEAPI_SPECIES_URL.format(s))),
                                           species)))
    gender = [s for s in species if found[s][0]]
    regions = [f"    {_dump(s)}: {_dump(found[s][1])}" for s in species if found[s][1]]
    _write(POKEMON_FORMS, FORMS_COMMENT, [f'  "gender": {_dump(gender)}', '  "regions": {\n' + ",\n".join(regions)
                                          + "\n  }"])


# ---------- milestones ----------
def game_milestones(game: str, text: str) -> dict[str, dict[str, Any]]:
    """{leader: {"gym", "locations"}} of a game, from its route file and its milestone_fixes."""
    data = GAMES[game]
    order = [gym["name"] for gym in data["gyms"]]
    order.insert(data.get("elite_four_after", len(order)), elite_four_name(game))
    names = parse_locations(text)
    # where each leader's battle is, counted in locations seen before it (repeated names counted once)
    seen, positions = [], {}
    for line in (line.strip() for line in text.splitlines()):
        if line.startswith("--"):
            parts = line[2:].split("|")
            if len(parts) > 3 and parts[2] in ("gym-leader", "elite-four"):
                leader = next((name for name in order if name not in positions and (
                    parts[2] == "elite-four" and name == elite_four_name(game)
                    or parts[2] == "gym-leader" and _same_trainer(name, parts[3]))), None)
                if leader:
                    positions[leader] = len(seen)
        elif line and not line.startswith("#") and line.partition("|")[2].strip(" ,"):
            name = LOCATION_FIXES.get(line.partition("|")[0].strip(), line.partition("|")[0].strip())
            if name and name not in seen:
                seen.append(name)
    later = [positions.get(name) for name in order]
    for i in range(len(later) - 2, -1, -1):           # a leader not found: where the next one is
        if later[i] is None:
            later[i] = later[i + 1]
    first = {}                                        # location -> the first leader it's reachable before
    for index, name in enumerate(names):
        first[name] = next((leader for leader, at in zip(order, later) if at is not None and index < at), None)
    first.update(data.get("milestone_fixes", {}))
    return {leader: {"gym": data["milestone_gyms"][leader],
                     "locations": [name for name in names if first[name] in order[:i + 1]]}
            for i, leader in enumerate(order)}


def create_milestones() -> None:
    """Makes encounters_milestones.json again, for every game."""
    entries = []
    for game, text in _fetch(ROUTES_URL, "route_file").items():
        if game in OPEN_GAMES:
            entries.append(f"  {_dump(game)}: {{}}")
            continue
        lines = [f"    {_dump(leader)}: {_dump(milestone)}"
                 for leader, milestone in game_milestones(game, text).items()]
        entries.append(f"  {_dump(game)}: {{\n" + ",\n".join(lines) + "\n  }")
    _write(MILESTONES, MILESTONES_COMMENT, entries)


def restore_missing() -> None:
    """Creates the data files that are missing. Existing ones are never changed. Stops if one can't be made."""
    for path, create in ((LEADERS_LEVELS, create_levels), (LOCATION_ENCOUNTERS, create_locations),
                         (POKEMON_FORMS, create_forms), (MILESTONES, create_milestones)):
        if os.path.exists(path):
            continue
        print(f"\n{rel(path)} is missing. Downloading its data for every game...")
        try:
            create()
        except Exception as e:
            sys.exit(f"Couldn't create {rel(path)} ({e}).\nCheck the connection and run init_run again, or restore "
                     "the file from the repository. No run was created.")
