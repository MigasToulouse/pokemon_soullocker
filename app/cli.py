"""Command line: picks the mode (init / box / gym / reset) and asks the gym-mode questions."""
import os
import sys

from . import dependencies
from .pairs import MISSED, clean_nick
from .settings import GYM_SIZE, OUTPUT, OUTPUT_BOX, OUTPUT_GYM, RESOURCES

MODES = ("init", "box", "gym", "reset")


def ask_mode():
    while True:
        mode = input("Mode (init / box / gym / reset): ").strip().lower()
        if mode in MODES:
            return mode
        print("Please type 'init', 'box', 'gym' or 'reset'.")


def ask_gym_rows(rows):
    """Asks for GYM_SIZE nicknames separated by ', ' and returns their rows in that order."""
    by_nick = {clean_nick(row[1]).lower(): row for row in rows if row[1] != MISSED}
    chosen = []
    while len(chosen) < GYM_SIZE:
        missing = GYM_SIZE - len(chosen)
        if not chosen:
            prompt = f"Enter {GYM_SIZE} nicknames separated by ', ': "
        else:
            print("So far:", ", ".join(clean_nick(r[1]) for r in chosen))
            prompt = f"{missing} missing. Enter {missing} more nickname{'s' if missing > 1 else ''}: "
        typed = [n.strip() for n in input(prompt).split(",") if n.strip()]
        for nick in typed:
            row = by_nick.get(clean_nick(nick).lower())
            if row is None:
                print(f"  '{nick}' isn't in the list, skipped.")
            elif row in chosen:
                print(f"  '{clean_nick(row[1])}' is already chosen, skipped.")
            elif len(chosen) >= GYM_SIZE:
                print(f"  '{clean_nick(row[1])}' ignored: you already have {GYM_SIZE}.")
            else:
                chosen.append(row)
    return chosen


def ask_leader():
    """Asks for the gym leader as '<number> <name>' (e.g. '5 Norman')."""
    while True:
        parts = input("Gym leader (number and name, e.g. '5 Norman'): ").strip().split(maxsplit=1)
        if len(parts) == 2 and parts[0].isdigit() and int(parts[0]) > 0:
            return int(parts[0]), parts[1].strip()
        print("Please type the gym number followed by the leader's name, e.g. '5 Norman'.")


def check_no_run():
    """init only starts on a clean project: stops with a warning if there's a run, finished or not."""
    found = [os.path.basename(f) for f in (RESOURCES, OUTPUT) if os.path.isdir(f)]
    if found:
        sys.exit(f"WARNING: there's already a run in this project (found: {', '.join(found)}).\n"
                 'Run "python soullocke.py reset" first: it removes the run and can keep a backup of its lists '
                 'and images.\nThen run init again. Nothing was changed.')


def main(argv=None):
    args = [a.lower() for a in (sys.argv[1:] if argv is None else argv)]
    mode = next((a for a in args if a in MODES), None) or ask_mode()
    if mode == "init":
        check_no_run()
    dependencies.ensure(offer_optional=mode == "init")
    # imported only now: these modules need the packages checked above
    from .data import lists, run_config
    from .naming import safe_filename
    from .rendering import render

    if mode == "init":
        from .initialize import init_mode
        init_mode()
        return
    if mode == "reset":
        from .reset import reset_mode
        reset_mode()
        return
    run_config.load()          # every other mode needs init to have been run first
    rows = lists.load_rows()
    if mode == "box":
        render(rows, OUTPUT_BOX)
    else:
        chosen = ask_gym_rows(rows)
        number, name = ask_leader()
        render(chosen, OUTPUT_GYM.format(number=number, name=safe_filename(name)), (number, name))
