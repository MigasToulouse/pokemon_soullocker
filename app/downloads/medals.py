"""The medal each gym leader gives (sprites/medals), from the PokeAPI sprites: badges or, in Alola, where
there are none, the Z-Crystal of the kahuna. The Elite Four gives no medal."""
from __future__ import annotations

import os

from PIL import Image

from ..core import paths
from ..core.files import rel
from ..core.progress import Progress
from ..core.settings import GAMES, MEDAL_URL
from ..core.web import download_url
from ..imaging import check_image
from .leaders import gym_entries, leader_path


def medal_path(number: int, name: str) -> str:
    """Same file name as the leader's image, in the medals folder."""
    return os.path.join(paths.MEDAL_SPRITES, os.path.basename(leader_path(number, name)))


def _download_medal(game: str, number: int, dest: str) -> None:
    os.makedirs(paths.MEDAL_SPRITES, exist_ok=True)
    try:
        download_url(MEDAL_URL.format(GAMES[game]["gyms"][number - 1]["medal"]), dest)
        check_image(dest)
    except Exception:
        if os.path.exists(dest):
            os.remove(dest)
        raise


def download_medals(game: str) -> None:
    """Downloads the medal of every gym of the game."""
    entries = gym_entries(game)
    progress = Progress("Medals", len(entries))
    for number, name, _ in entries:
        try:
            _download_medal(game, number, medal_path(number, name))
            progress.success()
        except Exception as e:
            progress.fail(f"gym {number}: {name}", e)
    progress.finish(hint=f"Save your own images in {rel(paths.MEDAL_SPRITES)} with the same names as in the leaders "
                         "folder.")


def get_medal(game: str, number: int | None, name: str) -> Image.Image | None:
    """The medal of a gym leader, downloaded if init_run couldn't. None for the Elite Four or if there isn't one."""
    if number is None:
        return None
    path = medal_path(number, name)
    if not os.path.exists(path):
        try:
            _download_medal(game, number, path)
        except Exception as e:
            print(f"WARNING: couldn't download {name}'s medal ({e}). Save one as {rel(path)} and run again.")
            return None
    return Image.open(path).convert("RGBA")
