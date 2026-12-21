"""switch_run mode: shows the runs there are and changes the active one, which is the run every other mode works on.
The run can also be given after the name of the mode: "switch_run radical red"."""
from __future__ import annotations

import json
import sys

from ..core import paths
from ..core.naming import slug


def describe(folder: str) -> str:
    """'Radical Red: FireRed, Ana / Beto', or what is known of it if init_run wasn't finished."""
    name = paths.run_name(folder)
    try:
        with open(paths.run_config_of(folder), encoding="utf-8") as f:
            run = json.load(f)
        return (f"{run.get('romhack_name') or name}: {run['game_name']}, "
                f"{' / '.join(p['name'] for p in run['players'])}")
    except Exception:
        return f"{name}: not finished"


def _key(text: str) -> str:
    return slug(text.replace("_", " ")).replace("-", "")


def find(typed: str, runs: list[str]) -> str | None:
    """The run with that number, name or part of its name. None if there isn't one, or it could be several."""
    names = {folder: _key(paths.run_name(folder)) for folder in runs}
    wanted = _key(typed)
    exact = [f for f in runs if wanted and names[f] == wanted]
    if exact:
        return exact[0]
    if typed.isdecimal() and 1 <= int(typed) <= len(runs):
        return runs[int(typed) - 1]
    similar = [f for f in runs if wanted and wanted in names[f]]
    return similar[0] if len(similar) == 1 else None


def show(runs: list[str], active: str | None) -> None:
    print("Runs in this project:\n")
    for number, folder in enumerate(runs, 1):
        print(f"    {number} - {describe(folder)}{'   <- active' if folder == active else ''}")
    print()


def run(*words: str) -> None:
    active = paths.active_run()
    # the active one first
    runs = sorted(paths.runs(), key=lambda folder: folder != active)
    if not runs:
        sys.exit("There's no run yet. Use init_run first.")
    show(runs, active)
    typed = " ".join(words)
    if typed:
        chosen = find(typed, runs)
        if not chosen:
            sys.exit(f"'{typed}' isn't one of them, or it could be several. Nothing was changed.")
    elif len(runs) == 1:
        print("There's only one, so there's nothing to change. Use init_run to add another one.")
        return
    else:
        enter = f" (Enter = {paths.run_name(active)})" if active else ""
        while True:
            typed = input(f"Which one do you want to use? Number or name{enter}: ").strip()
            chosen = active if not typed else find(typed, runs)
            if chosen:
                break
            print("\n  Please type the number or the name of one of the runs above.\n")
    paths.activate(chosen)
    print(f"\nActive run: {describe(chosen)}" + (" (no change)" if chosen == active else ""))
