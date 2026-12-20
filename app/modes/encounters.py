"""Encounters mode: the encounters still to be done in pokemon_list.xlsx -> output/encounters_left.png.
An encounter is left while Pokémon 1, Pokémon 2 or both are empty or "?". Missed encounters aren't left.
The missing Pokémon are left blank, not drawn as Unown "?": most cells would be one."""
from ..core.pairs import MISSED, is_unknown
from ..core.settings import OUTPUT_ENCOUNTERS
from ..rendering import render
from ..run import lists, run_config


def is_left(row):
    pokemon1, nick, pokemon2, _ = row
    return nick != MISSED and (is_unknown(pokemon1) or is_unknown(pokemon2))


def run():
    run_config.load()          # stops if init_run hasn't been run
    rows = [row for row in lists.load_rows(need_nickname=False) if is_left(row)]
    if not rows:
        print("No encounters left: every row has both Pokémon or is MISSED. No image was made.")
        return
    print(f"{len(rows)} encounters left")
    render(rows, OUTPUT_ENCOUNTERS, draw_unknown=False)
