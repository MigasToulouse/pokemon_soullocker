"""clean_project: takes the project back to how it was before any init_run, to test the program from scratch. It
removes what the program makes besides the files it comes with: every run, .active_run, the downloaded Pokémon, the
history and the log. Then it offers to remove the lines init added to the settings of the terminal. .venv is left,
as the program runs from it: the player is told to delete it by hand to finish.
Standard library only, like the other dev commands that look after the project."""
from __future__ import annotations

import glob
import os

from ..core import paths, terminal
from ..core.files import check_removable, rel, remove_folder, retry_if_locked
from ..core.log import stop_log
from ..core.settings import ACTIVE_RUN, HISTORY, LOG_FILE, SHARED_SPRITES, VENV

CONFIRM_WORD = "clean_project"


def to_remove() -> tuple[list[str], list[str]]:
    """(folders, files) that the program made and are there now."""
    folders = paths.runs() + [folder for folder in (SHARED_SPRITES, HISTORY) if os.path.isdir(folder)]
    files = [ACTIVE_RUN] if os.path.isfile(ACTIVE_RUN) else []
    files += sorted(glob.glob(glob.escape(LOG_FILE) + "*"))           # the log and its old copy
    return folders, files


def venv_note() -> None:
    if os.path.isdir(VENV):
        print(f"\nTo finish, delete the folder {rel(VENV)} by hand: the program runs from it, so it can't delete it.\n"
              "Then the launcher, or init, makes it again.")


def run() -> None:
    folders, files = to_remove()
    for folder in folders:
        check_removable(folder)         # a path edited in config.json could point anywhere
    if not folders and not files:
        print("Nothing to clean: the project is as it was before any init_run.")
        terminal.remove()
        venv_note()
        return
    print("This takes the project back to how it was before any init_run. These are deleted for good:\n")
    for path in folders + files:
        print(f"    {rel(path)}{os.sep if path in folders else ''}")
    print("\nWARNING: every run, with its videos, and the history are lost.\n")
    if input(f"Type '{CONFIRM_WORD}' to continue, or anything else to cancel: ").strip().lower() != CONFIRM_WORD:
        print("\nCancelled. Nothing was changed.")
        return
    print()
    stop_log()                          # Windows doesn't delete an open file
    for folder in folders:
        remove_folder(folder)
    for file in files:
        retry_if_locked(lambda file=file: os.remove(file), file)
        print("Deleted", rel(file))
    print("\nDone: the project is as it was before any init_run.")
    terminal.remove()
    venv_note()
