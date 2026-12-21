"""Conventions encoded in the nickname and Pokémon columns of pokemon_list.xlsx."""
from __future__ import annotations

from typing import Tuple

# a row of a list: (Pokémon 1, Nickname, Pokémon 2, Location), and the Leader in gym_list.xlsx
Row = Tuple[str, ...]

DEAD_MARK = "+"        # a nickname ending in "+" means the pair is dead
MISSED = "MISSED"      # nickname of a missed encounter (exact, in capitals)
UNKNOWN = "?"          # Pokémon cell not known yet (same as leaving it empty)
GENDERS = {"m": "male", "f": "female"}      # after the Pokémon's name: Pikachu-f = the female's image
SPECIES_WITH_MARK = {"nidoran-f", "nidoran-m"}      # two species, not the genders of one


def is_dead(nick: str) -> bool:
    return nick.rstrip().endswith(DEAD_MARK)


def is_unknown(pokemon: str) -> bool:
    """Whether the Pokémon of a cell is still to be filled in."""
    return pokemon in ("", UNKNOWN)


def split_gender(key: str) -> tuple[str, str | None]:
    """A Pokémon's slug without its gender mark, and the gender: 'pikachu-f' -> ('pikachu', 'female'),
    'onix' -> ('onix', None). Nidoran-f and Nidoran-m are species of their own."""
    base, _, mark = key.rpartition("-")
    if base and mark in GENDERS and key not in SPECIES_WITH_MARK:
        return base, GENDERS[mark]
    return key, None


def clean_nick(nick: str) -> str:
    """Nickname as shown: without the dead mark at the end ('Kaladink+' -> 'Kaladink')."""
    return nick.rstrip().rstrip(DEAD_MARK).rstrip()
