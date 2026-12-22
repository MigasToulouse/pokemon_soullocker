"""Encounters mode: the encounters still to be done in pokemon_list.xlsx -> images/encounters_left.png, and where they
are on the map of the region -> images/encounters_map.png (in the games that have one).
An encounter is left while Pokémon 1, Pokémon 2 or both are empty or "?". Missed encounters, static ones (|)
and shinies kept apart (*~) aren't left.
The missing Pokémon are left blank, not drawn as Unown "?": most cells would be one."""
from __future__ import annotations

from ..core import paths
from ..core.pairs import MISSED, Row, is_shiny, is_static, is_unknown
from ..rendering import render, render_map
from ..run import lists, run_config


def is_left(row: Row) -> bool:
    """Whether the encounter is still to be done."""
    pokemon1, nick, pokemon2, _ = row
    if nick == MISSED or is_shiny(nick) or is_static(nick):
        return False
    return is_unknown(pokemon1) or is_unknown(pokemon2)


def run() -> None:
    lists.remind_started(run_config.load())        # load stops if init_run hasn't been run
    rows = [row for row in lists.load_rows(need_nickname=False) if is_left(row)]
    if not rows:
        print("No encounters left: every row has both Pokémon or is MISSED. No image was made.")
        return
    print(f"{len(rows)} encounters left")
    render(rows, paths.ENCOUNTERS_IMAGE, draw_unknown=False)
    render_map([row[3] for row in rows if row[3]], paths.ENCOUNTERS_MAP)
