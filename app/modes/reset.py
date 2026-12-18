"""Reset mode: goes back to how the project was before init, to start a new run. In order:
1. shows what is there (game, players, pairs and images)
2. asks if a backup is wanted (default: yes) and its name (default: the game's)
3. asks to type the word "reset"
4. with a backup, moves run_data/ and output/ to backups/<yyyymmdd>_<name>_backup
5. deletes what is left of resources/ and output/
The backup is a record of the run to look back at, not something to restore: the sprites aren't kept.
Nothing changes before step 4, and nothing outside resources/ and output/ is touched."""
import json
import os
import shutil
import sys
from datetime import date

from ..core.files import rel, retry_if_locked
from ..core.naming import safe_filename
from ..core.prompts import ask_yes_no
from ..core.settings import APP, BACKUP_NAME, BACKUPS, OUTPUT, POKEMON_LIST, RESOURCES, ROOT, RUN_CONFIG, RUN_DATA
from ..run.lists import load_rows

CONFIRM_WORD = "reset"


def _contains(folder, path):
    """True if path is folder itself or is inside it."""
    folder, path = (os.path.normcase(os.path.realpath(p)) for p in (folder, path))
    try:
        return os.path.commonpath([folder, path]) == folder
    except ValueError:          # different drives
        return False


def check_folders(folders):
    """Stops if a path edited in config.json would make reset remove something else (e.g. the program)."""
    for folder in folders:
        if (not _contains(ROOT, folder) or _contains(APP, folder)
                or any(_contains(folder, p) for p in (ROOT, APP, BACKUPS))):
            sys.exit(f"Reset cancelled: {folder} isn't a safe folder to remove. Check the paths in config.json.")


# ---------- 1. summary ----------
def show_summary(folders):
    """Shows the run and returns the game's name (None if it isn't known)."""
    game = None
    print("\nThis run will be removed:\n")
    try:
        with open(RUN_CONFIG, encoding="utf-8") as f:
            run = json.load(f)
        game = run["game_name"]
        print(f"  Game: {game}")
        print(f"  Players: {' / '.join(p['name'] for p in run['players'])}")
    except Exception:           # init was never finished, or the file is broken
        print("  (no valid run config: init wasn't finished)")
    if os.path.exists(POKEMON_LIST):
        try:
            print(f"  Pairs in {os.path.basename(POKEMON_LIST)}: {len(load_rows(quiet=True))}")
        except Exception as e:
            print(f"  {os.path.basename(POKEMON_LIST)} couldn't be read ({e})")
    images = sum(f.lower().endswith(".png") for _, _, files in os.walk(OUTPUT) for f in files)
    print(f"  Images made: {images}")
    print("  Folders:", ", ".join(rel(f) for f in folders))
    print()
    return game


# ---------- 2. backup ----------
def backup_folder(name):
    return os.path.join(BACKUPS, BACKUP_NAME.format(date=date.today().strftime("%Y%m%d"), name=name))


def ask_backup(game):
    """Folder for the backup, or None if it isn't wanted. Its default name is the game's, unless today's
    backup already has it."""
    if not ask_yes_no("Do you want to keep a backup of its lists and images? (yes / no, Enter = yes): ", default=True):
        return None
    default = safe_filename(game or "")
    if default and os.path.exists(backup_folder(default)):
        default = ""
    while True:
        typed = input(f"Backup name ({f'Enter = {default}' if default else 'e.g. Emerald'}): ").strip()
        name = safe_filename(typed or default)
        if not name:
            print("\n  Please type a name with letters or numbers.\n")
            continue
        folder = backup_folder(name)
        if not os.path.exists(folder):
            return folder
        print(f"\n  {rel(folder)} already exists. Choose another name.\n")


# ---------- reset ----------
def run():
    check_folders([RESOURCES, OUTPUT])
    folders = [f for f in (RESOURCES, OUTPUT) if os.path.isdir(f)]
    if not folders:
        print("There's nothing to reset: the project is already clean.")
        return
    game = show_summary(folders)
    keep = [f for f in (RUN_DATA, OUTPUT) if os.path.isdir(f)]
    backup = ask_backup(game) if keep else None
    if backup:
        print(f"\n{' and '.join(rel(f) for f in keep)} will be moved to {rel(backup)}. The rest is deleted.\n")
    else:
        print("\nWARNING: without a backup, the lists and images are deleted for good.\n")
    if input(f"Type '{CONFIRM_WORD}' to continue, or anything else to cancel: ").strip().lower() != CONFIRM_WORD:
        print("\nCancelled. Nothing was changed.")
        return
    print()

    if backup:
        os.makedirs(backup)
        for folder in keep:
            retry_if_locked(lambda: os.rename(folder, os.path.join(backup, os.path.basename(folder))), folder)
        print("Backup saved in", rel(backup))
    for folder in folders:
        if os.path.isdir(folder):           # output/ is already gone if it was moved to the backup
            retry_if_locked(lambda: shutil.rmtree(folder), folder)
            print("Deleted", rel(folder))
    print('\nDone. Run "python soullocke.py init" to start a new run.')
