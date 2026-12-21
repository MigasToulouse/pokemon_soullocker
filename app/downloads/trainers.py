"""Images of trainers: the players' trainers, and the download used for gym leaders. Games with 3D characters
(renders in games.json) use 3D renders, and the others the sprites from Pokémon Showdown.
Single downloads raise an exception saying why they failed; the batch functions report their
progress on one line and list the failures at the end, without stopping."""
from __future__ import annotations

import os
import re
from typing import Any

from ..core.files import rel
from ..core.log import log
from ..core.naming import leader_slugs, slug
from ..core.progress import Progress
from ..core.settings import (
    GAMES,
    SHOWDOWN_TRAINER_INDEX,
    SHOWDOWN_TRAINER_URL,
    TRAINER_RENDER_NAMES,
    TRAINER_RENDER_URL,
)
from ..core.web import download_url, get_text
from ..imaging import check_image

_showdown_index: set[str] | None = None


def showdown_index() -> set[str]:
    """Names of every trainer sprite on Pokémon Showdown (empty set if the index can't be read)."""
    global _showdown_index
    if _showdown_index is None:
        try:
            _showdown_index = set(re.findall(r'href="([^"/]+)\.png"', get_text(SHOWDOWN_TRAINER_INDEX)))
        except Exception as e:
            print(f"WARNING: couldn't read the Showdown sprite index ({e}); guessing the sprite names instead.")
            _showdown_index = set()
    return _showdown_index


def showdown_candidates(name: str, tags: list[str]) -> list[str]:
    """Sprite names to try for a trainer, best first: the game's version tags, the plain name,
    then any other version of that trainer listed on Showdown."""
    slugs = leader_slugs(name)
    candidates = [f"{s}-{t}" for s in slugs for t in tags] + slugs
    index = showdown_index()
    if index:
        candidates = [c for c in candidates if c in index] + \
                     sorted(c for s in slugs for c in index if c.startswith(s + "-"))
    return list(dict.fromkeys(candidates))


def _download_image(url: str, dest: str) -> bool:
    """Downloads an image to dest. False if it isn't there or isn't an image."""
    try:
        download_url(url, dest)
        check_image(dest)
        return True
    except Exception as e:
        if os.path.exists(dest):
            log.warning("%s isn't a valid image: %s", url, e)
            os.remove(dest)
        return False


def download_trainer(game: str, name: str, dest: str) -> bool:
    """Downloads the image of a trainer to dest: the 3D render if the game uses them and there is one, else
    the best Showdown sprite. Returns whether a sprite had to be used instead of a render."""
    renders = GAMES[game].get("renders", False)
    if renders:
        render = TRAINER_RENDER_NAMES.get(name) or slug(name).replace("-", "")
        if _download_image(TRAINER_RENDER_URL.format(render), dest):
            return False
    for c in showdown_candidates(name, GAMES[game]["trainer_tags"]):
        if _download_image(SHOWDOWN_TRAINER_URL.format(c), dest):
            return renders
    raise RuntimeError("no image found")


def report_sprites(names: list[str]) -> None:
    """Says which trainers have a sprite because there's no 3D render of them."""
    if names:
        print("No 3D render found, so a sprite is used for:", ", ".join(dict.fromkeys(names)))


def download_trainers(game: str, players: list[dict[str, Any]], folder: str) -> None:
    """Downloads each player's trainer image into folder (each image once), replacing any previous one."""
    g = GAMES[game]
    images = {p["image"]: p["gender"] for p in players}
    progress = Progress("Trainer sprites", len(images))
    sprites = []
    for image, gender in images.items():
        character = g["boy"] if gender == "boy" else g["girl"]
        try:
            if download_trainer(game, character, os.path.join(folder, image)):
                sprites.append(character.capitalize())
            progress.success()
        except Exception as e:
            progress.fail(f"{image} ({character})", e)
    progress.finish(hint=f"Save your own images with those names in {rel(folder)}.")
    report_sprites(sprites)
