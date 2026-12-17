"""Gym leaders and the Elite Four + champion composite (sprites/leaders), downloaded from Showdown.
Single downloads raise an exception saying why they failed; the batch functions report their
progress on one line and list the failures at the end, without stopping."""
import os

from PIL import Image

from ..core.files import rel
from ..core.naming import safe_filename, slug
from ..core.progress import Progress
from ..core.settings import ELITE_FOUR_SPRITE, GAMES, LEADER_SPRITE, LEADER_SPRITES, STYLE
from ..imaging import compose_row, remove_background
from .showdown import download_showdown


def leader_path(number, name):
    return os.path.join(LEADER_SPRITES, LEADER_SPRITE.format(number=number, name=safe_filename(name).lower()))


def elite_four_path():
    return os.path.join(LEADER_SPRITES, ELITE_FOUR_SPRITE)


def gym_entries(game):
    """[(number, name, [sprite names])] of the game's gyms, in order."""
    entries = []
    for number, gym in enumerate(GAMES[game]["gyms"], 1):
        if isinstance(gym, dict):
            entries.append((number, gym["name"], gym["sprites"]))
        else:
            entries.append((number, gym, [gym]))
    return entries


def _download_group(names, tags, dest, label, progress):
    """Downloads several trainers and saves them side by side in one image (e.g. the Elite Four +
    champion). Missing trainers are reported to progress and left out of the image."""
    images = []
    for n in names:
        tmp = dest + f".{slug(n)}.download"
        try:
            download_showdown(n, tags, tmp)
            images.append(remove_background(Image.open(tmp)))
            progress.success()
        except Exception as e:
            progress.fail(f"{label}: {n}", e)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
    if images:
        compose_row(images, STYLE["elite_four_height"]).save(dest, "PNG")


def download_leaders(game):
    """Downloads every gym leader (gym<n>_<name>.png) and composes the Elite Four + champion
    (elite_four.png). Returns what was saved, for run_config.json."""
    os.makedirs(LEADER_SPRITES, exist_ok=True)
    g = GAMES[game]
    tags = g["trainer_tags"]
    entries = gym_entries(game)
    members = g["elite_four"] + [g["champion"]]
    progress = Progress("Gym leaders and Elite Four", sum(len(s) for _, _, s in entries) + len(members))
    leaders = []
    for number, name, sprites in entries:
        dest = leader_path(number, name)
        if len(sprites) == 1:
            try:
                download_showdown(sprites[0], tags, dest)
                progress.success()
            except Exception as e:
                progress.fail(f"gym {number}: {name}", e)
        else:
            _download_group(sprites, tags, dest, f"gym {number}", progress)
        leaders.append({"number": number, "name": name, "image": os.path.basename(dest)})
    _download_group(members, tags, elite_four_path(), "Elite Four", progress)
    progress.finish(hint=f"Save your own images in {rel(LEADER_SPRITES)} as "
                         f"{LEADER_SPRITE.format(number='<n>', name='<name>')} or {ELITE_FOUR_SPRITE}.")
    elite_four = {"members": g["elite_four"], "champion": g["champion"], "image": ELITE_FOUR_SPRITE}
    return leaders, elite_four


def get_leader_image(number, name, run):
    """The leader image of a gym: sprites/leaders/gym<number>_<name>.png, else the image init saved
    for that gym number (run = run_config), or elite_four.png when the name is "Elite Four".
    If none exists it's downloaded by name. White backgrounds are removed."""
    os.makedirs(LEADER_SPRITES, exist_ok=True)
    if slug(name).replace("-", "") in ("elitefour", "elite4", "league"):
        paths = [elite_four_path()]
    else:
        paths = [leader_path(number, name)] + [os.path.join(LEADER_SPRITES, l["image"])
                                               for l in run.get("leaders", []) if l["number"] == number]
    for path in paths:
        if os.path.exists(path):
            return remove_background(Image.open(path))
    dest = leader_path(number, name)
    try:
        download_showdown(name, GAMES[run["game"]]["trainer_tags"], dest)
        return remove_background(Image.open(dest))
    except Exception as e:
        print(f"WARNING: couldn't download an image for {name} ({e}). Save one as {rel(dest)} and run again.")
        return None
