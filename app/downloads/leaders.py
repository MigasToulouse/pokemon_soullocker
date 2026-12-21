"""Gym leaders and the Elite Four + champion composite (sprites/leaders), downloaded with trainers.py.
Single downloads raise an exception saying why they failed; the batch functions report their
progress on one line and list the failures at the end, without stopping."""
from __future__ import annotations

import os
from typing import Any

from PIL import Image

from ..core import paths
from ..core.files import rel
from ..core.naming import safe_filename, slug
from ..core.progress import Progress
from ..core.settings import ELITE_FOUR_SPRITE, GAMES, LEADER_SPRITE, STYLE
from ..imaging import compose_row, compose_wheel, remove_background
from ..run.run_config import Config, elite_four_name, fight_order
from .trainers import download_trainer, report_sprites


def leader_path(number: int, name: str) -> str:
    """Where the image of a gym leader is saved."""
    return os.path.join(paths.LEADER_SPRITES, LEADER_SPRITE.format(number=number, name=safe_filename(name).lower()))


def elite_four_path() -> str:
    """Where the image of the Elite Four and the champion is saved."""
    return os.path.join(paths.LEADER_SPRITES, ELITE_FOUR_SPRITE)


def gym_entries(game: str) -> list[tuple[int, str, list[str]]]:
    """[(number, name, [sprite names])] of the game's gyms, in order."""
    return [(number, gym["name"], gym.get("sprites", [gym["name"]]))
            for number, gym in enumerate(GAMES[game]["gyms"], 1)]


def _download_group(game: str, names: list[str], dest: str, label: str, progress: Progress,
                    sprites: list[str]) -> dict[str, Image.Image]:
    """Downloads several trainers: {name: image}. Missing ones are reported to progress and left out.
    Adds to sprites the ones without a 3D render."""
    images = {}
    for n in names:
        tmp = dest + f".{slug(n)}.download"
        try:
            if download_trainer(game, n, tmp):
                sprites.append(n)
            images[n] = remove_background(Image.open(tmp))
            progress.success()
        except Exception as e:
            progress.fail(f"{label}: {n}", e)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
    return images


def download_leaders(game: str) -> list[dict[str, Any]]:
    """Downloads every gym leader (gym<n>_<name>.png) and composes the Elite Four around the champion
    (elite_four.png). Returns them in the order they're fought, for run_config.json."""
    os.makedirs(paths.LEADER_SPRITES, exist_ok=True)
    g = GAMES[game]
    entries = gym_entries(game)
    members = g["elite_four"] + [g["champion"]]
    elite_name = elite_four_name(game)
    progress = Progress(f"Gym leaders and {elite_name}", sum(len(s) for _, _, s in entries) + len(members))
    leaders, no_render = [], []
    for number, name, sprites in entries:
        dest = leader_path(number, name)
        if len(sprites) == 1:
            try:
                if download_trainer(game, sprites[0], dest):
                    no_render.append(name)
                progress.success()
            except Exception as e:
                progress.fail(f"gym {number}: {name}", e)
        else:
            images = _download_group(game, sprites, dest, f"gym {number}", progress, no_render)
            if images:
                compose_row(list(images.values()), STYLE["leader_group_height"]).save(dest, "PNG")
        leaders.append({"number": number, "name": name, "image": os.path.basename(dest)})
    images = _download_group(game, members, elite_four_path(), elite_name, progress, no_render)
    if images:
        champion = images.pop(g["champion"], None)
        colors = STYLE["colors"]
        compose_wheel(list(images.values()), champion, STYLE["elite_four_size"], tuple(colors["cut_yellow"]),
                      (255, 255, 255), [tuple(c) for c in colors["emblem"]]).save(elite_four_path(), "PNG")
    progress.finish(hint=f"Save your own images in {rel(paths.LEADER_SPRITES)} as "
                         f"{LEADER_SPRITE.format(number='<n>', name='<name>')} or {ELITE_FOUR_SPRITE}.")
    report_sprites(no_render)
    elite_four = {"number": None, "name": elite_name, "image": ELITE_FOUR_SPRITE, "members": g["elite_four"],
                  "champion": g["champion"]}
    return fight_order(game, leaders, elite_four)


def get_leader_image(number: int | None, name: str, run: Config) -> Image.Image | None:
    """The leader image of a gym: sprites/leaders/gym<number>_<name>.png, else the image init_run saved
    for that gym number (run = run_config), else it's downloaded by name. Without a number it's the
    Elite Four: elite_four.png, with its members and the champion. White backgrounds are removed."""
    os.makedirs(paths.LEADER_SPRITES, exist_ok=True)
    if number is None:
        if os.path.exists(elite_four_path()):
            return remove_background(Image.open(elite_four_path()))
        print(f"WARNING: can't find {rel(elite_four_path())}. Save an image there and run again.")
        return None
    options = [leader_path(number, name)] + [os.path.join(paths.LEADER_SPRITES, leader["image"])
                                             for leader in run.get("leaders", []) if leader["number"] == number]
    for path in options:
        if os.path.exists(path):
            return remove_background(Image.open(path))
    dest = leader_path(number, name)
    try:
        download_trainer(run["game"], name, dest)
        return remove_background(Image.open(dest))
    except Exception as e:
        print(f"WARNING: couldn't download an image for {name} ({e}). Save one as {rel(dest)} and run again.")
        return None
