"""Project setup, loaded from config.json in the project folder (paths, file names, download
sources, generations, render style and game data). Only the standard library is used here,
so it can be imported before the dependencies are checked."""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # project folder
CONFIG_FILE = os.path.join(ROOT, "config.json")

try:
    with open(CONFIG_FILE, encoding="utf-8") as _f:
        CONFIG = json.load(_f)
except FileNotFoundError:
    sys.exit(f"Can't find {CONFIG_FILE}. It must be in the project folder, next to the app folder.")
except ValueError as e:
    sys.exit(f"config.json is not valid JSON: {e}")


def _path(key):
    return os.path.join(ROOT, *CONFIG["paths"][key].split("/"))


def _public(section):
    """A config section without its "_comment" keys."""
    return {k: v for k, v in section.items() if not k.startswith("_")}


# ---------- paths ----------
RESOURCES = _path("resources")
SOULLOCKE_DATA = _path("soullocke_data")
SPRITES = _path("sprites")
POKEMON_SPRITES = _path("pokemon_sprites")
LEADER_SPRITES = _path("leader_sprites")
TRAINER_SPRITES = _path("trainer_sprites")
STATIC = _path("static")
GYMS = _path("gyms")
FOLDERS = [RESOURCES, SOULLOCKE_DATA, SPRITES, POKEMON_SPRITES, LEADER_SPRITES, TRAINER_SPRITES, STATIC, GYMS]

# ---------- files ----------
_files = CONFIG["files"]
RUN_CONFIG = os.path.join(SOULLOCKE_DATA, _files["run_config"])
POKEMON_LIST = os.path.join(SOULLOCKE_DATA, _files["pokemon_list"])
GYM_LIST = os.path.join(SOULLOCKE_DATA, _files["gym_list"])
POKEDEX = os.path.join(POKEMON_SPRITES, _files["pokedex"])
TRAINER_SPRITE = _files["trainer_sprite"]          # {game}, {gender}
LEADER_SPRITE = _files["leader_sprite"]            # {number}, {name}
ELITE_FOUR_SPRITE = _files["elite_four_sprite"]

POKEMON_LIST_HEADERS = CONFIG["lists"]["pokemon_list_headers"]
GYM_LIST_HEADERS = CONFIG["lists"]["gym_list_headers"]

# ---------- outputs ----------
OUTPUT_BOX = CONFIG["outputs"]["box"]
OUTPUT_GYM = os.path.join(*CONFIG["outputs"]["gym"].split("/"))
GYM_SIZE = CONFIG["outputs"]["gym_size"]

# ---------- dependencies (pip package -> module) ----------
REQUIRED_DEPENDENCIES = CONFIG["dependencies"]["required"]
OPTIONAL_DEPENDENCIES = CONFIG["dependencies"]["optional"]

# ---------- static images (paths.static) ----------
STATIC_IMAGES = _public(CONFIG["static_images"])
POKEBALL_IMG = STATIC_IMAGES["pokeball"]["file"]
CENTER_IMG = STATIC_IMAGES["pokemon_center"]["file"]
TOMBSTONE_IMG = STATIC_IMAGES["tombstone"]["file"]   # drawn instead of both Pokémon when the pair is dead
UNOWN_IMG = STATIC_IMAGES["unown"]["file"]
GRASS_IMG = STATIC_IMAGES["grass_tile"]["file"]      # optional: if present, used as the background tile
STATIC_URLS = {s["file"]: s["urls"] for s in STATIC_IMAGES.values() if s["urls"]}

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
