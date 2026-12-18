"""Gym mode: asks for the team's nicknames and the gym leader -> output/gyms/gym<n>_<leader>.png."""
from ..core.naming import safe_filename
from ..core.pairs import MISSED, clean_nick
from ..core.settings import GYM_SIZE, OUTPUT_GYM
from ..rendering import render
from ..run import lists, run_config


def ask_gym_rows(rows):
    """Asks for GYM_SIZE nicknames separated by ', ' and returns their rows in that order."""
    by_nick = {clean_nick(row[1]).lower(): row for row in rows if row[1] != MISSED}
    chosen = []
    while len(chosen) < GYM_SIZE:
        missing = GYM_SIZE - len(chosen)
        if not chosen:
            prompt = f"Enter {GYM_SIZE} nicknames separated by ', ': "
        else:
            print("\nSo far:", ", ".join(clean_nick(r[1]) for r in chosen))
            prompt = f"{missing} missing. Enter {missing} more nickname{'s' if missing > 1 else ''}: "
        print()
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
    print()
    while True:
        parts = input("Gym leader (number and name, e.g. '5 Norman'): ").strip().split(maxsplit=1)
        if len(parts) == 2 and parts[0].isdigit() and int(parts[0]) > 0:
            return int(parts[0]), parts[1].strip()
        print("\n  Please type the gym number followed by the leader's name, e.g. '5 Norman'.\n")


def run():
    run_config.load()          # stops if init hasn't been run
    chosen = ask_gym_rows(lists.load_rows())
    number, name = ask_leader()
    render(chosen, OUTPUT_GYM.format(number=number, name=safe_filename(name)), (number, name))
