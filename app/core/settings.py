"""Project setup, loaded from app/config.json (paths, file names, download
sources, generations, render style and game data). Only the standard library is used here,
so it can be imported before the dependencies are checked."""
import json
import os
import sys

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # app/ (this file is in app/core)
ROOT = os.path.dirname(APP)                          # project folder: every path in config.json starts here
CONFIG_FILE = os.path.join(APP, "config.json")

try:
    with open(CONFIG_FILE, encoding="utf-8") as _f:
        CONFIG = json.load(_f)
except FileNotFoundError:
    sys.exit(f"Can't find {CONFIG_FILE}. It comes with the program: restore it from the repository.")
except ValueError as e:
    sys.exit(f"{CONFIG_FILE} is not valid JSON: {e}")


def _path(key):
    return os.path.join(ROOT, *CONFIG["paths"][key].split("/"))


def _public(section):
    """A config section without its "_comment" keys."""
    return {k: v for k, v in section.items() if not k.startswith("_")}


# ---------- paths ----------
RESOURCES = _path("resources")
RUN_DATA = _path("run_data")
SPRITES = _path("sprites")
POKEMON_SPRITES = _path("pokemon_sprites")
SHINY_SPRITES = _path("shiny_sprites")
LEADER_SPRITES = _path("leader_sprites")
TRAINER_SPRITES = _path("trainer_sprites")
CEMETERY_SPRITES = _path("cemetery_sprites")         # greyscale sprites of dead Pokémon
STATIC = _path("static")                             # shipped with the program
OUTPUT = _path("output")
GYMS = _path("gyms")
BACKUPS = _path("backups")                           # created by reset, when a backup is wanted
FOLDERS = [RESOURCES, RUN_DATA, SPRITES, POKEMON_SPRITES, SHINY_SPRITES, LEADER_SPRITES, TRAINER_SPRITES,
           CEMETERY_SPRITES, OUTPUT, GYMS]           # created by init

# ---------- files ----------
_files = CONFIG["files"]
RUN_CONFIG = os.path.join(RUN_DATA, _files["run_config"])
POKEMON_LIST = os.path.join(RUN_DATA, _files["pokemon_list"])
GYM_LIST = os.path.join(RUN_DATA, _files["gym_list"])
POKEDEX = os.path.join(POKEMON_SPRITES, _files["pokedex"])
TRAINER_SPRITE = _files["trainer_sprite"]          # {game}, {gender}
LEADER_SPRITE = _files["leader_sprite"]            # {number}, {name}
ELITE_FOUR_SPRITE = _files["elite_four_sprite"]
BACKUP_NAME = _files["backup"]                     # {date} = yyyymmdd, {name}

POKEMON_LIST_HEADERS = CONFIG["lists"]["pokemon_list_headers"]
GYM_LIST_HEADERS = CONFIG["lists"]["gym_list_headers"]

# ---------- outputs (relative to the project folder) ----------
OUTPUT_BOX = os.path.join(*CONFIG["paths"]["output"].split("/"), CONFIG["outputs"]["box"])
OUTPUT_ENCOUNTERS = os.path.join(*CONFIG["paths"]["output"].split("/"), CONFIG["outputs"]["encounters"])
OUTPUT_GYM = os.path.join(*CONFIG["paths"]["gyms"].split("/"), CONFIG["outputs"]["gym"])   # {number}, {name}
GYM_SIZE = CONFIG["outputs"]["gym_size"]
LEVEL_MIN, LEVEL_MAX = CONFIG["outputs"]["level_range"]         # accepted level caps

# ---------- dependencies (pip package -> module) ----------
REQUIRED_DEPENDENCIES = CONFIG["dependencies"]["required"]
OPTIONAL_DEPENDENCIES = CONFIG["dependencies"]["optional"]

# ---------- static images (paths.static) ----------
STATIC_IMAGES = _public(CONFIG["static_images"])
POKEBALL_IMG = STATIC_IMAGES["pokeball"]
CENTER_IMG = STATIC_IMAGES["pokemon_center"]
TOMBSTONE_IMG = STATIC_IMAGES["tombstone"]   # drawn above the nickname when the pair is dead
UNOWN_IMG = STATIC_IMAGES["unown"]           # Unown "?": Pokémon not known yet
MISSED_IMG = STATIC_IMAGES["missed"]         # both Pokémon cells of a missed encounter

# ---------- download sources ----------
_urls = CONFIG["urls"]
UA = {"User-Agent": _urls["user_agent"]}
POKEAPI_POKEMON_URL = _urls["pokeapi_pokemon"]
POKEAPI_SPECIES_LIST_URL = _urls["pokeapi_species_list"]
POKEAPI_VERSION_URL = _urls["pokeapi_version"]
POKEMON_SPRITE_URLS = _urls["pokemon_sprites"]       # {shiny} = "" or "shiny/", {id} = Pokédex / form id
SHOWDOWN_TRAINER_INDEX = _urls["showdown_trainer_index"]
SHOWDOWN_TRAINER_URL = _urls["showdown_trainer"]
ROUTES_URL = _urls["routes"]
POKEMON_THREADS = CONFIG["downloads"]["pokemon_threads"]

# ---------- generations and games ----------
GENERATIONS = {int(g): total for g, total in _public(CONFIG["generations"]).items()}
GAMES = _public(CONFIG["games"])
STYLE = CONFIG["style"]
