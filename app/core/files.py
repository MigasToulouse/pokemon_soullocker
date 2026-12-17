"""Helpers for the project's files: paths as shown to the user, and retrying when a file is locked."""
import os

from .settings import ROOT


def rel(path):
    """path relative to the project folder, as shown in messages."""
    return os.path.relpath(path, ROOT)


def retry_if_locked(action, path):
    """Runs action(); while the file is open in another program (Excel, an image editor...), asks to
    close it and retries when the user presses Enter."""
    while True:
        try:
            return action()
        except PermissionError:
            what = f"A file in {rel(path)}" if os.path.isdir(path) else rel(path)
            input(f"{what} is locked (open in another program?). Close it and press Enter to retry...")
