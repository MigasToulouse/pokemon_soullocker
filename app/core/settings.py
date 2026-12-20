"""Project setup, loaded from app/config.json (paths, file names, download sources, generations,
render style) and app/static/data/games.json (the games). Only the standard library is used here,
so it can be imported before the dependencies are checked."""
import json
import os
import sys

APP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # app/ (this file is in app/core)
ROOT = os.path.dirname(APP)                          # project folder: every path in config.json starts here
CONFIG_FILE = os.path.join(APP, "config.json")


def _load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        sys.exit(f"Can't find {path}. It comes with the program: restore it from the repository.")
    except ValueError as e:
        sys.exit(f"{path} is not valid JSON: {e}")


CONFIG = _load(CONFIG_FILE)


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
WINNER_SPRITES = _path("winner_sprites")             # golden sprites of Pokémon that have won a gym
MEDAL_SPRITES = _path("medal_sprites")
STATIC_IMAGES_DIR = _path("static_images")           # these two are shipped with the program
STATIC_DATA_DIR = _path("static_data")
OUTPUT = _path("output")
GYMS = _path("gyms")
BACKUPS = _path("backups")                           # created by reset, when a backup is wanted
DOC_SITE = _path("doc_site")                         # settings of the website of the documentation
VENV = _path("venv")                                 # the project's own Python environment
FOLDERS = [RESOURCES, RUN_DATA, SPRITES, POKEMON_SPRITES, SHINY_SPRITES, LEADER_SPRITES, TRAINER_SPRITES,
           CEMETERY_SPRITES, WINNER_SPRITES, MEDAL_SPRITES, OUTPUT, GYMS]   # created by init_run

# ---------- files ----------
_files = CONFIG["files"]
RUN_CONFIG = os.path.join(RUN_DATA, _files["run_config"])
POKEMON_LIST = os.path.join(RUN_DATA, _files["pokemon_list"])
GYM_LIST = os.path.join(RUN_DATA, _files["gym_list"])
POKEDEX = os.path.join(POKEMON_SPRITES, _files["pokedex"])
GAMES_FILE = os.path.join(STATIC_DATA_DIR, _files["games"])
LEADERS_LEVELS = os.path.join(STATIC_DATA_DIR, _files["leaders_levels"])
LOCATION_ENCOUNTERS = os.path.join(STATIC_DATA_DIR, _files["location_encounters"])
TRAINER_SPRITE = _files["trainer_sprite"]          # {game}, {gender}
WINNER_SPRITE = _files["winner_sprite"]            # {name}
LEADER_SPRITE = _files["leader_sprite"]            # {number}, {name}
ELITE_FOUR_SPRITE = _files["elite_four_sprite"]
BACKUP_NAME = _files["backup"]                     # {date} = yyyymmdd, {name}

POKEMON_LIST_HEADERS = CONFIG["lists"]["pokemon_list_headers"]
GYM_LIST_HEADERS = CONFIG["lists"]["gym_list_headers"]

# ---------- outputs (relative to the project folder) ----------
OUTPUT_BOX = os.path.join(*CONFIG["paths"]["output"].split("/"), CONFIG["outputs"]["box"])
OUTPUT_ENCOUNTERS = os.path.join(*CONFIG["paths"]["output"].split("/"), CONFIG["outputs"]["encounters"])
OUTPUT_GYM = os.path.join(*CONFIG["paths"]["gyms"].split("/"), CONFIG["outputs"]["gym"])   # {number}, {name}
OUTPUT_ELITE_FOUR = os.path.join(*CONFIG["paths"]["gyms"].split("/"), CONFIG["outputs"]["elite_four"])   # {name}

# ---------- limits ----------
GYM_SIZE = CONFIG["limits"]["gym_size"]                         # maximum pairs in a team
LEVEL_MIN, LEVEL_MAX = CONFIG["limits"]["level_range"]          # accepted level caps

# ---------- dependencies (package -> module; the versions are in pyproject.toml) ----------
UV_VERSION = CONFIG["dependencies"]["uv_version"]
REQUIRED_DEPENDENCIES = CONFIG["dependencies"]["required"]
OPTIONAL_DEPENDENCIES = CONFIG["dependencies"]["optional"]
DOCS_DEPENDENCIES = CONFIG["dependencies"]["docs"]             # to make the website of the documentation

# ---------- static images (paths.static_images) ----------
STATIC_IMAGES = _public(CONFIG["static_images"])
POKEBALL_IMG = STATIC_IMAGES["pokeball"]
CENTER_IMG = STATIC_IMAGES["pokemon_center"]
TOMBSTONE_IMG = STATIC_IMAGES["tombstone"]   # drawn above the nickname when the pair is dead
UNOWN_IMG = STATIC_IMAGES["unown"]           # Unown "?": Pokémon not known yet
WINNER_IMG = STATIC_IMAGES["winner"]         # drawn above the nickname of a pair that has won a gym
MISSED_IMG = STATIC_IMAGES["missed"]         # both Pokémon cells of a missed encounter

# ---------- download sources ----------
_urls = CONFIG["urls"]
UA = {"User-Agent": _urls["user_agent"]}
POKEAPI_POKEMON_URL = _urls["pokeapi_pokemon"]
POKEAPI_SPECIES_LIST_URL = _urls["pokeapi_species_list"]
POKEMON_SPRITE_URLS = _urls["pokemon_sprites"]       # {shiny} = "" or "shiny/", {id} = Pokédex / form id
TRAINER_RENDER_URL = _urls["trainer_renders"]
TRAINER_RENDER_NAMES = _urls["render_names"]
SHOWDOWN_TRAINER_INDEX = _urls["showdown_trainer_index"]
SHOWDOWN_TRAINER_URL = _urls["showdown_trainer"]
MEDAL_URL = _urls["medals"]                          # {} = the medal of a gym
ROUTES_URL = _urls["routes"]                         # these two only to rebuild the files in app/static/data
LEAGUES_URL = _urls["leagues"]
LOCATION_FIXES = _public(CONFIG["location_fixes"])    # {misspelled name in those files: right name}
POKEMON_THREADS = CONFIG["downloads"]["pokemon_threads"]

# ---------- generations and games ----------
GENERATIONS = {int(g): total for g, total in _public(CONFIG["generations"]).items()}


def _games():
    """Every game in games.json. The ones with same_as are completed with the other game's data."""
    games = _public(_load(GAMES_FILE))
    for key, game in games.items():
        base = games.get(game.get("same_as"))
        if "same_as" in game and (base is None or "same_as" in base):
            sys.exit(f"{GAMES_FILE}: same_as of '{key}' must be a game with its own data.")
    return {key: {k: v for k, v in {**games.get(game.get("same_as"), {}), **game}.items() if k != "same_as"}
            for key, game in games.items()}


GAMES = _games()
STYLE = CONFIG["style"]
