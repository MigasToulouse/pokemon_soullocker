"""Project setup, loaded from app/config.json (paths, file names, download sources, generations,
render style) and app/static/data/games.json (the games). Only the standard library is used here,
so it can be imported before the dependencies are checked."""
from __future__ import annotations

import json
import os
import sys
from typing import Any

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # app/ (this file is in app/core)
ROOT = os.path.dirname(APP)                          # project folder: every path in config.json starts here
CONFIG_FILE = os.path.join(APP, "config.json")


def _load(path: str) -> Any:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        sys.exit(f"Can't find {path}. It comes with the program: restore it from the repository.")
    except ValueError as e:
        sys.exit(f"{path} is not valid JSON: {e}")


CONFIG: dict[str, Any] = _load(CONFIG_FILE)


def _path(key: str) -> str:
    return os.path.join(ROOT, *CONFIG["paths"][key].split("/"))


def _public(section: dict[str, Any]) -> dict[str, Any]:
    """A config section without its "_comment" keys."""
    return {k: v for k, v in section.items() if not k.startswith("_")}


# ---------- paths (those of the run are in paths.py) ----------
STATIC_IMAGES_DIR = _path("static_images")           # these three are shipped with the program
STATIC_MAPS_DIR = _path("static_maps")
STATIC_DATA_DIR = _path("static_data")
POKEMON_SPRITES = _path("pokemon_sprites")           # these four are shared by every run
SHINY_SPRITES = _path("shiny_sprites")
CEMETERY_SPRITES = _path("cemetery_sprites")         # greyscale sprites of dead Pokémon
WINNER_SPRITES = _path("winner_sprites")             # golden sprites of Pokémon that have won a gym
SHARED_SPRITES = _path("shared_sprites")             # the folder with those four
ACTIVE_RUN = _path("active_run")                     # file with the run in use, when there are several
SHARED_FOLDERS = [POKEMON_SPRITES, SHINY_SPRITES, CEMETERY_SPRITES, WINNER_SPRITES]
HISTORY = _path("history")                           # created by end_run, when the run is kept
LOG_FILE = _path("log")                              # technical details of the errors
DOC_SITE = _path("doc_site")                         # settings of the website of the documentation
VENV = _path("venv")                                 # the project's own Python environment

# ---------- files ----------
_files = CONFIG["files"]
POKEDEX = os.path.join(POKEMON_SPRITES, _files["pokedex"])
EVOLUTIONS = os.path.join(POKEMON_SPRITES, _files["evolutions"])   # {species: evolution chain}
GAMES_FILE = os.path.join(STATIC_DATA_DIR, _files["games"])
LEADERS_LEVELS = os.path.join(STATIC_DATA_DIR, _files["leaders_levels"])
LOCATION_ENCOUNTERS = os.path.join(STATIC_DATA_DIR, _files["location_encounters"])
POKEMON_FORMS = os.path.join(STATIC_DATA_DIR, _files["pokemon_forms"])
MILESTONES = os.path.join(STATIC_DATA_DIR, _files["encounters_milestones"])
REGION_MAPS = os.path.join(STATIC_DATA_DIR, _files["region_maps"])
REGION_MAP = _files["region_map"]                  # {region} = image in region_maps.json, in STATIC_MAPS_DIR
TRAINER_SPRITE = _files["trainer_sprite"]          # {game}, {gender}
WINNER_SPRITE = _files["winner_sprite"]            # {name}
LEADER_SPRITE = _files["leader_sprite"]            # {number}, {name}
ELITE_FOUR_SPRITE = _files["elite_four_sprite"]
HISTORY_NAME = _files["history"]                   # {date} = yyyymmdd, {name}

POKEMON_LIST_HEADERS = CONFIG["lists"]["pokemon_list_headers"]
GYM_LIST_HEADERS = CONFIG["lists"]["gym_list_headers"]

# ---------- limits ----------
GYM_SIZE: int = CONFIG["limits"]["gym_size"]                         # maximum pairs in a team
LEVEL_MIN, LEVEL_MAX = CONFIG["limits"]["level_range"]          # accepted level caps
LOG_SIZE: int = CONFIG["limits"]["log_size"]                         # bytes
NAME_LENGTH: int = CONFIG["limits"]["name_length"]                   # characters of a name that becomes a folder

# ---------- dependencies (package -> module; the versions are in pyproject.toml) ----------
UV_VERSION: str = CONFIG["dependencies"]["uv_version"]
REQUIRED_DEPENDENCIES: dict[str, str] = CONFIG["dependencies"]["required"]
OPTIONAL_DEPENDENCIES: dict[str, str] = CONFIG["dependencies"]["optional"]
DOCS_DEPENDENCIES: dict[str, str] = CONFIG["dependencies"]["docs"]     # to build the website of the documentation

# ---------- the git hook of the checks, for developers (core/git_hook.py) ----------
_git_hook = CONFIG["git_hook"]
GIT_FOLDER = os.path.join(ROOT, _git_hook["git"])
HOOK_CONFIG = os.path.join(ROOT, _git_hook["config"])
GIT_HOOK = os.path.join(ROOT, *_git_hook["hook"].split("/"))
HOOK_MARKER: str = _git_hook["marker"]
HOOK_MARKER_WITHIN: int = _git_hook["marker_within"]          # characters
HOOK_COMMAND: list[str] = _git_hook["command"]

# ---------- static images (paths.static_images) ----------
STATIC_IMAGES = _public(CONFIG["static_images"])
POKEBALL_IMG = STATIC_IMAGES["pokeball"]
CENTER_IMG = STATIC_IMAGES["pokemon_center"]
TOMBSTONE_IMG = STATIC_IMAGES["tombstone"]   # drawn above the nickname when the pair is dead
UNOWN_IMG = STATIC_IMAGES["unown"]           # Unown "?": Pokémon not known yet
WINNER_IMG = STATIC_IMAGES["winner"]         # drawn above the nickname of a pair that has won a gym
MISSED_IMG = STATIC_IMAGES["missed"]         # both Pokémon cells of a missed encounter
OVERDRIVE_IMG = STATIC_IMAGES["soul_overdrive"]   # drawn above the nickname of a soul overdrive pair
CRACKED_IMG = STATIC_IMAGES["cracked_pokeball"]   # over the medal of a gym lost (gym_finish)
LAUREL_IMG = STATIC_IMAGES["laurel"]         # around the leader who won (gym_finish, a gym lost)

# ---------- download sources ----------
_urls = CONFIG["urls"]
UA = {"User-Agent": _urls["user_agent"]}
POKEAPI_POKEMON_URL = _urls["pokeapi_pokemon"]
POKEAPI_SPECIES_LIST_URL = _urls["pokeapi_species_list"]
POKEAPI_SPECIES_URL = _urls["pokeapi_species"]                     # for a name that /pokemon/ doesn't have (Aegislash)
POKEMON_SPRITE_URLS: list[str] = _urls["pokemon_sprites"]       # {shiny} = "" or "shiny/", {id} = Pokédex / form id
POKEMON_FEMALE_SPRITE_URLS: list[str] = _urls["pokemon_female_sprites"]     # the same, for the female images
TRAINER_RENDER_URL = _urls["trainer_renders"]
TRAINER_RENDER_NAMES = _urls["render_names"]
SHOWDOWN_TRAINER_INDEX = _urls["showdown_trainer_index"]
SHOWDOWN_TRAINER_URL = _urls["showdown_trainer"]
MEDAL_URL = _urls["medals"]                          # {} = the medal of a gym
ROUTES_URL = _urls["routes"]                         # these two only to rebuild the files in app/static/data
LEAGUES_URL = _urls["leagues"]
LOCATION_FIXES = _public(CONFIG["location_fixes"])    # {misspelled name in those files: right name}
POKEMON_THREADS: int = CONFIG["downloads"]["pokemon_threads"]

# ---------- generations and games ----------
GENERATIONS: dict[int, int] = {int(g): total for g, total in _public(CONFIG["generations"]).items()}


def _games() -> dict[str, dict[str, Any]]:
    """Every game in games.json. The ones with same_as are completed with the other game's data."""
    games = _public(_load(GAMES_FILE))
    for key, game in games.items():
        base = games.get(game.get("same_as"))
        if "same_as" in game and (base is None or "same_as" in base):
            sys.exit(f"{GAMES_FILE}: same_as of '{key}' must be a game with its own data.")
    return {key: {k: v for k, v in {**games.get(game.get("same_as"), {}), **game}.items() if k != "same_as"}
            for key, game in games.items()}


GAMES: dict[str, dict[str, Any]] = _games()
STYLE: dict[str, Any] = CONFIG["style"]
