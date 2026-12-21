"""The log: soullocker.log, in the project folder, with the technical details of what goes wrong. It's one file for
every run. The messages for the player are still printed: this is only for finding the cause of an error.
Only the program in .venv writes it, as on Windows two processes can't share it."""
from __future__ import annotations

import logging
import platform
from logging.handlers import RotatingFileHandler

from .settings import LOG_FILE, LOG_SIZE

log = logging.getLogger("soullocker")
log.addHandler(logging.NullHandler())       # without the file, nothing goes to the terminal
logging.raiseExceptions = False             # nor if the file can't be written


def start_log(title: str, debug: bool = False) -> None:
    """Opens the file and writes the first line of this use of the program. Without permission to write it, the
    program works without a log. debug = write every step too."""
    if log_started():
        return
    try:
        handler = RotatingFileHandler(LOG_FILE, maxBytes=LOG_SIZE, backupCount=1, encoding="utf-8")
    except OSError:
        return
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(module)s: %(message)s"))
    log.addHandler(handler)
    log.setLevel(logging.DEBUG if debug else logging.INFO)
    log.info("---------- %s (Python %s, %s)", title, platform.python_version(), platform.platform())


def log_started() -> bool:
    return any(isinstance(handler, RotatingFileHandler) for handler in log.handlers)


def stop_log() -> None:
    """Closes the file, so that it can be deleted (clean_project). What comes after isn't written anywhere."""
    for handler in [h for h in log.handlers if isinstance(h, RotatingFileHandler)]:
        log.removeHandler(handler)
        handler.close()
