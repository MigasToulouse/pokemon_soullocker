"""Copies files of the active run to <run>/backups/<date and time>/, keeping their folders, before changing them.

    uv run python .claude/skills/backup-run/backup_run.py                    # run_data and images
    uv run python .claude/skills/backup-run/backup_run.py images/gyms/gym5_Chuck_end.png resources/run_data
"""
from __future__ import annotations

import os
import shutil
import sys
import time

PROJECT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
os.chdir(PROJECT)                   # the commands below are relative to the project folder
sys.path.insert(0, PROJECT)
from app.core import paths  # noqa: E402  (after the path, so it's this project's)

DEFAULT = ["resources/run_data", "images"]


def main(wanted: list[str]) -> int:
    run = paths.active_run()
    if not run:
        print("No active run: there's none, or several and none chosen (switch_run).")
        return 1
    destination = os.path.join(run, "backups", time.strftime("%Y-%m-%d_%H%M%S"))
    copied = 0
    for name in wanted or DEFAULT:
        source = os.path.normpath(os.path.join(run, name))
        if os.path.commonpath([source, run]) != run or source.startswith(os.path.join(run, "backups")):
            print(f"Skipped, not a file of the run: {name}")
            continue
        if not os.path.exists(source):
            print(f"Skipped, it doesn't exist: {name}")
            continue
        target = os.path.join(destination, os.path.relpath(source, run))
        os.makedirs(os.path.dirname(target), exist_ok=True)
        if os.path.isdir(source):
            shutil.copytree(source, target)
        else:
            shutil.copy2(source, target)
        copied += 1
    if not copied:
        print("Nothing copied.")
        return 1
    print(f"Backup: {os.path.relpath(destination)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
