"""Conventions encoded in the nickname and Pokémon columns of pokemon_list.xlsx."""
from __future__ import annotations

from typing import Tuple

# a row of a list: (Pokémon 1, Nickname, Pokémon 2, Location), and the Leader in gym_list.xlsx
Row = Tuple[str, ...]

DEAD_MARK = "+"        # a nickname ending in "+" means the pair is dead
MISSED = "MISSED"      # nickname of a missed encounter (exact, in capitals)
UNKNOWN = "?"          # Pokémon cell not known yet (same as leaving it empty)


def is_dead(nick: str) -> bool:
    return nick.rstrip().endswith(DEAD_MARK)


def is_unknown(pokemon: str) -> bool:
    """Whether the Pokémon of a cell is still to be filled in."""
    return pokemon in ("", UNKNOWN)


def clean_nick(nick: str) -> str:
    """Nickname as shown: without the dead mark at the end ('Kaladink+' -> 'Kaladink')."""
    return nick.rstrip().rstrip(DEAD_MARK).rstrip()
