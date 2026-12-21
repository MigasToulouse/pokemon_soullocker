"""Reset mode: goes back to how the project was before init_run, to start a new run. In order:
1. shows what is there (game, players, pairs and images)
2. asks if it's kept in the history (default: yes) and its name there (default: the romhack's, or the base
   game's without one)
3. asks if the downloaded Pokémon, shared by every run, are removed too (default: no)
4. asks to type the word "reset"
5. if it's kept, moves everything but the downloaded images to history/<yyyymmdd>_<name>_history
6. deletes what is left of the folder of the run and, if it was asked for, the Pokémon shared by every run, and
   .active_run if it named this run
The history is a record of old runs to look back at, not something to play again: the sprites aren't in it.
Nothing changes before step 5, and nothing outside those two folders is touched. With several runs, it's
the active one."""
from __future__ import annotations

import json
import os
import shutil
import sys
from datetime import date

from ..core import paths
from ..core.files import rel, retry_if_locked
from ..core.naming import folder_name
from ..core.prompts import ask_yes_no
from ..core.settings import APP, HISTORY, HISTORY_NAME, NAME_LENGTH, ROOT, SHARED_SPRITES, VENV
from ..run.lists import load_rows

CONFIRM_WORD = "reset"
# never removed, nor anything inside them: the program, the old runs, its Python, git and Claude Code
PROTECTED = (APP, HISTORY, VENV, os.path.join(ROOT, ".git"), os.path.join(ROOT, ".claude"))


def _contains(folder: str, path: str) -> bool:
    """True if path is folder itself or is inside it."""
    folder, path = (os.path.normcase(os.path.realpath(p)) for p in (folder, path))
    try:
        return os.path.commonpath([folder, path]) == folder
    except ValueError:          # different drives
        return False


def check_folder(folder: str) -> None:
    """Stops if a path edited in config.json would make reset remove something else (e.g. the program)."""
    if (not _contains(ROOT, folder) or _contains(folder, ROOT)
            or any(_contains(p, folder) or _contains(folder, p) for p in PROTECTED)):
        sys.exit(f"Reset cancelled: {folder} isn't a safe folder to remove. Check the paths in config.json.")


def to_keep() -> list[str]:
    """What goes to the history: run_data, the images made and anything the user has put in the folder of the run."""
    own = [os.path.join(paths.RUN, f) for f in sorted(os.listdir(paths.RUN))]
    return [f for f in [paths.RUN_DATA] + [f for f in own if f != paths.RESOURCES] if os.path.exists(f)]


# ---------- 1. summary ----------
def show_summary() -> None:
    print("\nThis run will be removed:\n")
    try:
        with open(paths.RUN_CONFIG, encoding="utf-8") as f:
            run = json.load(f)
        print(f"  Base game: {run['game_name']}")
        print("  Romhack:", run.get("romhack_name") or "it's not a romhack")
        print(f"  Players: {' / '.join(p['name'] for p in run['players'])}")
    except Exception:           # init_run was never finished, or the file is broken
        print("  (no valid run config: init_run wasn't finished)")
    if os.path.exists(paths.POKEMON_LIST):
        try:
            print(f"  Pairs in {os.path.basename(paths.POKEMON_LIST)}: {len(load_rows(quiet=True))}")
        except (Exception, SystemExit) as e:      # reset is how to start again from a damaged list: it goes on
            print(f"  {os.path.basename(paths.POKEMON_LIST)} couldn't be read: {e}")
    images = sum(f.lower().endswith(".png") for _, _, files in os.walk(paths.IMAGES) for f in files)
    print(f"  Images made: {images}")
    print(f"  Folder: {rel(paths.RUN)}")
    extra = [os.path.basename(f) for f in to_keep() if f not in (paths.RUN_DATA, paths.IMAGES)]
    if extra:
        print(f"  Also inside it, not made by the program: {', '.join(extra)}")
    print()


# ---------- 2. history ----------
def history_folder(name: str) -> str:
    return os.path.join(HISTORY, HISTORY_NAME.format(date=date.today().strftime("%Y%m%d"), name=name))


def ask_history() -> str | None:
    """Folder of the history for this run, or None if it isn't kept. Its default name is the run's (the romhack or
    the base game), unless a run of today already has it."""
    print("Its lists and images can be kept in the history, to look back at them. You can't go on playing from there.")
    if not ask_yes_no("Do you want to keep them? (yes / no, Enter = yes): ", default=True):
        return None
    default = paths.run_name()
    if os.path.exists(history_folder(default)):
        default = ""
    while True:
        typed = input(f"Name in the history ({f'Enter = {default}' if default else 'e.g. Emerald'}): ").strip()
        name = folder_name(typed or default)
        if not name:
            print(f"\n  Please type a name with letters or numbers, of up to {NAME_LENGTH} characters.\n")
            continue
        folder = history_folder(name)
        if not os.path.exists(folder):
            return folder
        print(f"\n  {rel(folder)} already exists. Choose another name.\n")


# ---------- 3. shared Pokémon ----------
def ask_shared() -> bool:
    """Whether to remove the downloaded Pokémon too. False if there aren't any."""
    if not os.path.isdir(SHARED_SPRITES):
        return False
    check_folder(SHARED_SPRITES)
    others = len(paths.runs()) - 1
    print(f"\nThe downloaded Pokémon are in {rel(SHARED_SPRITES)}. If you keep them, the next run is ready sooner."
          + (" Your other runs use them too." if others > 0 else ""))
    return ask_yes_no("Do you want to delete them as well? (yes / no, Enter = no): ", default=False)


def delete(folder: str) -> None:
    retry_if_locked(lambda: shutil.rmtree(folder), folder)
    print("Deleted", rel(folder))


# ---------- reset ----------
def run() -> None:
    if not paths.runs():
        print("There's no run to reset.")
        if ask_shared():
            delete(SHARED_SPRITES)
        return
    check_folder(paths.RUN)
    show_summary()
    keep = to_keep()
    history = ask_history() if keep else None
    shared = ask_shared()
    if history:
        print(f"\n{', '.join(rel(f) for f in keep)} will be moved to {rel(history)}. The rest is deleted.")
    else:
        print("\nWARNING: if you don't keep the run, everything in the folder of the run is deleted for good.")
    if shared:
        print(f"{rel(SHARED_SPRITES)} is deleted too.")
    print()
    if input(f"Type '{CONFIRM_WORD}' to continue, or anything else to cancel: ").strip().lower() != CONFIRM_WORD:
        print("\nCancelled. Nothing was changed.")
        return
    print()

    if history:
        os.makedirs(history)
        for path in keep:
            kept = os.path.join(history, os.path.basename(path))
            retry_if_locked(lambda path=path, kept=kept: os.rename(path, kept), path)
        print("Kept in", rel(history))
    delete(paths.RUN)
    paths.forget(paths.RUN)
    if shared:
        delete(SHARED_SPRITES)
    left = [paths.run_name(folder) for folder in paths.runs()]
    if len(left) > 1:
        print(f"\nDone. Use switch_run to choose another run ({', '.join(left)}), or init_run to start a new one.")
    elif left:
        print(f"\nDone. The active run is now {left[0]}. Use init_run to start a new one.")
    else:
        print("\nDone. Use init_run to start a new run.")
