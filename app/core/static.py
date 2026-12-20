"""The files that come with the program, in app/static: images and data. Nothing here
downloads them: if a data file is missing, init_run makes it again first (downloads/static_data.py)."""
import json
import os
import sys

from .files import rel
from .settings import LEADERS_LEVELS, LOCATION_ENCOUNTERS, STATIC_IMAGES_DIR

RESTORE = "It comes with the program: restore it from the repository."


def static_image(filename):
    """Path of a static image, or None (with a warning) if it's missing."""
    path = os.path.join(STATIC_IMAGES_DIR, filename)
    if os.path.exists(path):
        return path
    print(f"WARNING: {rel(path)} is missing. {RESTORE}")
    return None


def _game_data(path, game):
    """The game's entry in a data file. Stops if the file is missing, broken or doesn't have the game."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)[game]
    except FileNotFoundError:
        sys.exit(f"Can't find {rel(path)}. {RESTORE}")
    except KeyError:
        sys.exit(f"{rel(path)} has no entry for '{game}'. {RESTORE}")
    except ValueError as e:
        sys.exit(f"{rel(path)} is not valid JSON: {e}")


def leader_levels(game):
    """{leader: {"min": lowest, "max": highest level among their Pokémon}}, with the Elite Four as one leader."""
    return _game_data(LEADERS_LEVELS, game)


def locations(game):
    """Names of the locations where Pokémon can be obtained, in play order."""
    return _game_data(LOCATION_ENCOUNTERS, game)
