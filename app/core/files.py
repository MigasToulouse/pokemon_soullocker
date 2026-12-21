"""Helpers for the project's files: paths as shown to the user, retrying when a file is locked, and removing folders
safely."""
from __future__ import annotations

import os
import shutil
import sys
from typing import Callable, TypeVar

from .settings import APP, ROOT, VENV

T = TypeVar("T")
# never removed, nor anything inside them: the program, its Python, git and Claude Code
PROTECTED = (APP, VENV, os.path.join(ROOT, ".git"), os.path.join(ROOT, ".claude"))


def rel(path: str) -> str:
    """path relative to the project folder, as shown in messages."""
    return os.path.relpath(path, ROOT)


def save_whole(path: str, save: Callable[[str], object]) -> None:
    """Calls save() with a temporary name and renames the file when it's finished. So if the program is interrupted,
    there's never half a file that would be taken as good the next time."""
    temporary = path + ".part"
    save(temporary)
    os.replace(temporary, path)


def retry_if_locked(action: Callable[[], T], path: str) -> T:
    """Runs action(); while the file is open in another program (Excel, an image editor...), asks to
    close it and retries when the user presses Enter."""
    while True:
        try:
            return action()
        except PermissionError:
            what = f"A file in {rel(path)}" if os.path.isdir(path) else rel(path)
            input(f"{what} is locked (open in another program?). Close it and press Enter to retry...")


# ---------- removing folders ----------
def contains(folder: str, path: str) -> bool:
    """True if path is folder itself or is inside it."""
    folder, path = (os.path.normcase(os.path.realpath(p)) for p in (folder, path))
    try:
        return os.path.commonpath([folder, path]) == folder
    except ValueError:          # different drives
        return False


def check_removable(folder: str, protected: tuple[str, ...] = ()) -> None:
    """Stops if removing folder would remove the project, something outside it, a folder of PROTECTED or of protected:
    a path edited in config.json could point anywhere."""
    if (not contains(ROOT, folder) or contains(folder, ROOT)
            or any(contains(p, folder) or contains(folder, p) for p in PROTECTED + protected)):
        sys.exit(f"Cancelled: {folder} isn't a safe folder to remove. Check the paths in config.json.")


def remove_folder(folder: str) -> None:
    retry_if_locked(lambda: shutil.rmtree(folder), folder)
    print("Deleted", rel(folder))
