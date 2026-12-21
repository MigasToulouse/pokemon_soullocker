"""The files that come with the program, in app/static: images, maps and data. Nothing here
downloads them: if a data file is missing, init_run makes it again first (downloads/static_data.py)."""
from __future__ import annotations

import json
import os
import sys
from functools import lru_cache
from typing import Any

from .files import rel
from .settings import LEADERS_LEVELS, LOCATION_ENCOUNTERS, REGION_MAP, REGION_MAPS, STATIC_IMAGES_DIR, STATIC_MAPS_DIR

RESTORE = "It comes with the program: restore it from the repository."


def static_image(filename: str, folder: str = STATIC_IMAGES_DIR) -> str | None:
    """Path of a static image, or None (with a warning) if it's missing."""
    path = os.path.join(folder, filename)
    if os.path.exists(path):
        return path
    print(f"WARNING: {rel(path)} is missing. {RESTORE}")
    return None


def _data(path: str) -> Any:
    """A data file. Stops if it's missing or broken."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        sys.exit(f"Can't find {rel(path)}. {RESTORE}")
    except ValueError as e:
        sys.exit(f"{rel(path)} is not valid JSON: {e}")


def _game_data(path: str, game: str) -> Any:
    """The game's entry in a data file. Stops if the file doesn't have the game."""
    try:
        return _data(path)[game]
    except KeyError:
        sys.exit(f"{rel(path)} has no entry for '{game}'. {RESTORE}")


@lru_cache(maxsize=None)
def region_maps() -> dict[str, Any]:
    """{map: {image, crop, inside, areas}}: where the locations are on the region maps."""
    return _data(REGION_MAPS)


def map_image(image: str) -> str | None:
    """Path of a region's map, or None (with a warning) if it's missing."""
    return static_image(REGION_MAP.format(region=image), STATIC_MAPS_DIR)


def leader_levels(game: str) -> dict[str, dict[str, int]]:
    """{leader: {"min": lowest, "max": highest level among their Pokémon}}, with the Elite Four as one leader."""
    return _game_data(LEADERS_LEVELS, game)


def locations(game: str) -> list[str]:
    """Names of the locations where Pokémon can be obtained, in play order."""
    return _game_data(LOCATION_ENCOUNTERS, game)
