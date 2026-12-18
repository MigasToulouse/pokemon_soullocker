"""Box mode: asks for the level cap -> every pair in pokemon_list.xlsx in output/box.png, with the cap on top.
The cap is kept in run_config.json, as the default for the next time."""
from ..core.settings import LEVEL_MAX, LEVEL_MIN, OUTPUT_BOX
from ..rendering import render
from ..run import lists, run_config


def valid_level(value):
    return type(value) is int and LEVEL_MIN <= value <= LEVEL_MAX


def ask_level_cap(current):
    """Asks for the level cap. Enter keeps the current one, if there is one."""
    keep = f", Enter = {current}" if current else ""
    print()
    while True:
        typed = input(f"Lvl cap ({LEVEL_MIN} to {LEVEL_MAX}{keep}): ").strip()
        if not typed and current:
            return current
        if typed.isdecimal() and valid_level(int(typed)):
            return int(typed)
        print(f"\n  Please type a whole number from {LEVEL_MIN} to {LEVEL_MAX}.\n")


def run():
    config = run_config.load()          # stops if init hasn't been run
    rows = lists.load_rows()
    saved = config.get("level_cap")
    level_cap = ask_level_cap(saved if valid_level(saved) else None)
    if level_cap != saved:
        config["level_cap"] = level_cap
        run_config.save(config)
    render(rows, OUTPUT_BOX, title=f"Lvl cap {level_cap}")
