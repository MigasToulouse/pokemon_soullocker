"""The folders and files of the run. They're all in one folder in the project, {name}_run_generated, named after the
romhack or, without one, the base game. There can be several runs: these are the paths of the active one, the only one
there is or the one chosen with switch_run. init_run sets them for a new run, which becomes the active one.
The Pokémon sprites are shared by every run, so they're in settings.
Use them as paths.X, always through the module: they change when init_run calls use()."""
from __future__ import annotations

import os

from .naming import safe_filename
from .settings import ACTIVE_RUN, CONFIG, ROOT

_folders, _files, _outputs = CONFIG["run_paths"], CONFIG["files"], CONFIG["outputs"]
_BEFORE, _AFTER = _folders["run"].split("{name}")

# the paths of the active run, set by use()
RUN: str
RESOURCES: str
RUN_DATA: str
SPRITES: str
LEADER_SPRITES: str
TRAINER_SPRITES: str
MEDAL_SPRITES: str
IMAGES: str
GYMS: str
FOLDERS: list[str]
RUN_CONFIG: str
POKEMON_LIST: str
GYM_LIST: str
BOX_IMAGE: str
ENCOUNTERS_IMAGE: str
ENCOUNTERS_MAP: str
GYM_IMAGE: str
ELITE_FOUR_IMAGE: str
SUMMARY_IMAGE: str


def runs() -> list[str]:
    """The folders of the runs there are in the project, finished or not. """
    return [os.path.join(ROOT, f) for f in sorted(os.listdir(ROOT))
            if f.startswith(_BEFORE) and f.endswith(_AFTER) and len(f) > len(_BEFORE + _AFTER)
            and os.path.isdir(os.path.join(ROOT, f))]


def run_name(folder: str | None = None) -> str:
    """The name in the folder of a run (by default, the active one)."""
    return os.path.basename(folder or RUN)[len(_BEFORE):-len(_AFTER)]


def run_config_of(folder: str) -> str:
    """The run_config.json of any run."""
    return os.path.join(folder, *_folders["run_data"].split("/"), _files["run_config"])


def active_run() -> str | None:
    """The folder of the active run. None if there are no runs, or several and none was chosen."""
    found = runs()
    if len(found) == 1:
        return found[0]
    try:
        with open(ACTIVE_RUN, encoding="utf-8") as f:
            chosen = os.path.join(ROOT, f.read().strip())
    except (OSError, ValueError):
        return None
    return chosen if chosen in found else None


def activate(folder: str) -> None:
    """Makes a run the active one, from now on."""
    with open(ACTIVE_RUN, "w", encoding="utf-8") as f:
        f.write(os.path.basename(folder) + "\n")
    use(run_name(folder))


def forget(folder: str) -> None:
    """Deletes .active_run if it names this run, once it's removed: it would point to a run that isn't there."""
    try:
        with open(ACTIVE_RUN, encoding="utf-8") as f:
            named = f.read().strip()
    except (OSError, ValueError):
        return
    if named == os.path.basename(folder):
        os.remove(ACTIVE_RUN)


def new_run(name: str) -> str:
    """The folder a new run with this name would have."""
    return os.path.join(ROOT, _folders["run"].format(name=name))


def use(name: str) -> None:
    """Makes every path here belong to the run with this name, which has to be valid in a file name."""
    global RUN, RESOURCES, RUN_DATA, SPRITES, LEADER_SPRITES, TRAINER_SPRITES, MEDAL_SPRITES, IMAGES, GYMS, VIDEOS
    global FOLDERS
    global RUN_CONFIG, POKEMON_LIST, GYM_LIST, BOX_IMAGE, ENCOUNTERS_IMAGE, ENCOUNTERS_MAP, GYM_IMAGE, ELITE_FOUR_IMAGE
    global SUMMARY_IMAGE

    RUN = new_run(name)

    def folder(key: str) -> str:
        return os.path.join(RUN, *_folders[key].split("/"))

    RESOURCES = folder("resources")
    RUN_DATA = folder("run_data")
    SPRITES = folder("sprites")
    LEADER_SPRITES = folder("leader_sprites")
    TRAINER_SPRITES = folder("trainer_sprites")
    MEDAL_SPRITES = folder("medal_sprites")
    IMAGES = folder("images")                           # the images made by box, gym_start and encounters
    GYMS = folder("gyms")
    VIDEOS = folder("videos")                           # where the players put the recordings of their gyms
    FOLDERS = [RUN, RESOURCES, RUN_DATA, SPRITES, LEADER_SPRITES, TRAINER_SPRITES, MEDAL_SPRITES, IMAGES,
               GYMS, VIDEOS]                            # created by init_run

    RUN_CONFIG = os.path.join(RUN_DATA, _files["run_config"])
    POKEMON_LIST = os.path.join(RUN_DATA, _files["pokemon_list"])
    GYM_LIST = os.path.join(RUN_DATA, _files["gym_list"])

    BOX_IMAGE = os.path.join(IMAGES, _outputs["box"])
    ENCOUNTERS_IMAGE = os.path.join(IMAGES, _outputs["encounters"])
    ENCOUNTERS_MAP = os.path.join(IMAGES, _outputs["encounters_map"])
    GYM_IMAGE = os.path.join(GYMS, _outputs["gym"])                     # {number}, {name}
    ELITE_FOUR_IMAGE = os.path.join(GYMS, _outputs["elite_four"])       # {name}
    SUMMARY_IMAGE = os.path.join(IMAGES, _outputs["summary"])


START, END, DEFEAT = "start", "end", "defeat"   # the stages of a gym image: made by gym_start and by gym_finish


def gym_image(number: int | None, name: str, stage: str) -> str:
    """The image of a gym: gym<number>_<name>_<stage>.png, or the Elite Four's (number None), <name>_<stage>.png.
    stage = START (gym_start: the team), END (gym_finish: how it ended) or DEFEAT (gym_finish: the gym was lost,
    to be fought again)."""
    if number is None:
        return ELITE_FOUR_IMAGE.format(name=safe_filename(name).lower(), stage=stage)
    return GYM_IMAGE.format(number=number, name=safe_filename(name), stage=stage)


def defeat_images(number: int | None, name: str, new: bool = False) -> list[str]:
    """The defeat images of a gym, in the order they were lost: DEFEAT, then DEFEAT2, DEFEAT3...; with new, the path of
    the next one is added at the end."""
    found, count = [], 1
    while True:
        path = gym_image(number, name, DEFEAT + (str(count) if count > 1 else ""))
        if not os.path.exists(path):
            return found + [path] * new
        found.append(path)
        count += 1


# without an active run, a folder that doesn't exist: its files are just not found
use(run_name(active_run()) if active_run() else "")
