"""Shows the active run in short tables: the game and rules, the progress, the leaders with their teams and images,
and the pairs with their marks. Reads only; changes nothing.

    uv run python .claude/skills/show-run/show_run.py                 # everything, the empty places counted
    uv run python .claude/skills/show-run/show_run.py Amadeus Chuck   # only these nicknames or leaders
    uv run python .claude/skills/show-run/show_run.py --scratch <name> [...]   # the run of a scratch copy
"""
from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scratch"))
import scratch  # noqa: E402

args = sys.argv[1:]
ROOT = scratch.PROJECT
if "--scratch" in args:
    at = args.index("--scratch")
    if at + 1 >= len(args):
        sys.exit("Give the scratch's name after --scratch.")
    ROOT = scratch.folder(args[at + 1])
    del args[at:at + 2]
    if not os.path.isdir(os.path.join(ROOT, "app")):
        sys.exit(f"No scratch copy called {os.path.basename(ROOT)}.")
sys.path.insert(0, ROOT)
os.chdir(ROOT)
import app  # noqa: E402

if not os.path.abspath(app.__file__).startswith(os.path.abspath(ROOT)):     # never another copy, nor the real runs
    sys.exit(f"The app found isn't the one of {scratch.shown(ROOT)}.")
from app.core import paths  # noqa: E402  (after the path: the project's or the scratch's app)
from app.core.pairs import MISSED, split_marks  # noqa: E402
from app.run import lists, run_config  # noqa: E402

MARKS = {"+": "dead", "#": "tributed", "^": "overdrive", "~": "shiny apart", "|": "static"}


def table(rows: list[tuple], header: tuple) -> None:
    widths = [max(len(str(r[i])) for r in [header, *rows]) for i in range(len(header))]
    for row in [header, *rows]:
        print("  " + "  ".join(str(cell).ljust(width) for cell, width in zip(row, widths)).rstrip())  # noqa: B905  (3.8)


def wanted(*names: str) -> bool:
    return not args or any(name.lower() in (a.lower() for a in args) for name in names if name)


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not paths.active_run():
        print("No active run: there's none, or several and none chosen.")
        return 1
    config = run_config.load()
    print(f"Run: {os.path.basename(paths.active_run())}  game: {config['game']}"
          + (f"  romhack: {config['romhack_name']}" if config.get("romhack_name") else ""))
    print("Players: " + " / ".join(str(p.get("name", p)) if isinstance(p, dict) else str(p)
                                   for p in config.get("players", [])))
    print("Rules: " + ", ".join(f"{k}={v}" for k, v in config.get("rules", {}).items()))
    print("Progress: " + ", ".join(f"{k}={v}" for k, v in config.get("progress", {}).items() if k != "original_forms"))

    teams = lists.load_teams() if os.path.exists(paths.GYM_LIST) else {}
    leaders = []
    for number, name in run_config.leader_order(config):
        team = teams.get(name.lower(), [])
        images = [os.path.basename(p) for p in paths.defeat_images(number, name)]
        images += [os.path.basename(paths.gym_image(number, name, kind)) for kind in (paths.START, paths.END)
                   if os.path.exists(paths.gym_image(number, name, kind))]
        if wanted(name):
            leaders.append((number or "-", name, len(team), " ".join(images) or "-"))
    if leaders:
        print("\nLeaders:")
        table(leaders, ("n", "leader", "team", "images"))
    for _number, name in run_config.leader_order(config):
        if args and wanted(name) and teams.get(name.lower()):
            print(f"\nTeam against {name}:")
            table([tuple(r[:4]) for r in teams[name.lower()]], ("pokemon 1", "nickname", "pokemon 2", "location"))

    rows = lists.load_rows(quiet=True, need_nickname=False)
    pairs, empty = [], 0
    for p1, nick, p2, loc, *_ in rows:
        if not (p1 or nick or p2):
            empty += 1
            continue
        base, marks = split_marks(nick or "")
        if wanted(base, loc):
            state = [MARKS[m] for m in marks if m in MARKS]
            if base == MISSED:
                state.append("missed")
            elif "~" not in marks and any(not cell or cell.strip() == "?" for cell in (p1, p2)):
                state.append("not caught")
            pairs.append((base or "-", p1 or "-", p2 or "-", loc or "-", ", ".join(state) or "alive"))
    if pairs:
        print(f"\nPairs ({len(pairs)}" + (f", {empty} places still empty" if not args else "") + "):")
        table(pairs, ("nickname", "pokemon 1", "pokemon 2", "location", "state"))
    elif args and not leaders:
        print(f"\nNothing called {', '.join(args)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
