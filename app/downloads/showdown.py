"""Trainer sprites from Pokémon Showdown: the players' trainers, and the download used for gym leaders.
Single downloads raise an exception saying why they failed; the batch functions report their
progress on one line and list the failures at the end, without stopping."""
import os
import re

from PIL import Image

from ..core.files import rel
from ..core.naming import leader_slugs
from ..core.progress import Progress
from ..core.settings import GAMES, SHOWDOWN_TRAINER_INDEX, SHOWDOWN_TRAINER_URL
from ..core.web import download_url, get_text


_showdown_index = None


def showdown_index():
    """Names of every trainer sprite on Pokémon Showdown (empty set if the index can't be read)."""
    global _showdown_index
    if _showdown_index is None:
        try:
            _showdown_index = set(re.findall(r'href="([^"/]+)\.png"', get_text(SHOWDOWN_TRAINER_INDEX)))
        except Exception as e:
            print(f"WARNING: couldn't read the Showdown sprite index ({e}); guessing the sprite names instead.")
            _showdown_index = set()
    return _showdown_index


def showdown_candidates(name, tags):
    """Sprite names to try for a trainer, best first: the game's version tags, the plain name,
    then any other version of that trainer listed on Showdown."""
    slugs = leader_slugs(name)
    candidates = [f"{s}-{t}" for s in slugs for t in tags] + slugs
    index = showdown_index()
    if index:
        candidates = [c for c in candidates if c in index] + \
                     sorted(c for s in slugs for c in index if c.startswith(s + "-"))
    return list(dict.fromkeys(candidates))


def download_showdown(name, tags, dest):
    """Downloads the best Showdown sprite of a trainer to dest."""
    for c in showdown_candidates(name, tags):
        try:
            download_url(SHOWDOWN_TRAINER_URL.format(c), dest)
            Image.open(dest).verify()
            return
        except Exception:
            if os.path.exists(dest):
                os.remove(dest)
    raise RuntimeError("no sprite found on Pokémon Showdown")


def download_trainers(game, players, folder):
    """Downloads each player's trainer sprite into folder (each image once), replacing any previous one."""
    g = GAMES[game]
    images = {p["image"]: p["gender"] for p in players}
    progress = Progress("Trainer sprites", len(images))
    for image, gender in images.items():
        character = g["boy"] if gender == "boy" else g["girl"]
        try:
            download_showdown(character, g["trainer_tags"], os.path.join(folder, image))
            progress.success()
        except Exception as e:
            progress.fail(f"{image} ({character})", e)
    progress.finish(hint=f"Save your own images with those names in {rel(folder)}.")
