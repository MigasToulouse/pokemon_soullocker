"""Helpers for the project's files: paths as shown to the user, and retrying when a file is locked."""
from __future__ import annotations

import os
from typing import Callable, TypeVar

from .settings import ROOT

T = TypeVar("T")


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
