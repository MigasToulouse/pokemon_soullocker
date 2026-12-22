"""Conventions encoded in the nickname and Pokémon columns of pokemon_list.xlsx."""
from __future__ import annotations

from typing import Tuple

# a row of a list: (Pokémon 1, Nickname, Pokémon 2, Location), and the Leader in gym_list.xlsx
Row = Tuple[str, ...]

DEAD_MARK = "+"        # a nickname ending in "+" means the pair is dead
TRIBUTE_MARK = "#"     # a nickname ending in "#" means the pair is tributed (tributes clause). With both: "Rocky#+"
OVERDRIVE_MARK = "^"   # soul overdrive (its clause, or the childhood friend's): never tributed. Dead too: "Rocky^+"
                       # it nullifies a tribute: "Rocky^#" can fight
MISSED = "MISSED"      # nickname of a missed encounter (exact, in capitals)
SHINY_MARK = "*~"      # a shiny kept apart: "Gleam*~". Drawn shiny in box only, last, until the players remove it
                       # to give it the place of the living pair it replaces
STATIC_MARK = "|"      # a static encounter: "Zzz|". Not an encounter left, drawn before the shinies kept apart
UNKNOWN = "?"          # Pokémon cell not known yet (same as leaving it empty)
STARTER = "Starter"    # location of the starter: the first one of every game in location_encounters.json
GENDERS = {"m": "male", "f": "female"}      # after the Pokémon's name: Pikachu-f = the female's image
SPECIES_WITH_MARK = {"nidoran-f", "nidoran-m"}      # two species, not the genders of one
REGIONS = {"a": "alola", "g": "galar", "h": "hisui", "p": "paldea"}    # after the name: Meowth-g = Galarian Meowth


def split_marks(nick: str) -> tuple[str, str]:
    """A nickname without the marks at its end, and the marks: 'Rocky#+' -> ('Rocky', '#+'). In any order, and with
    spaces in between."""
    base, marks = nick.rstrip(), ""
    while base:
        mark = SHINY_MARK if base.endswith(SHINY_MARK) else base[-1]
        if mark not in (DEAD_MARK, TRIBUTE_MARK, OVERDRIVE_MARK, STATIC_MARK, SHINY_MARK):
            break
        marks = mark + marks
        base = base[:-len(mark)].rstrip()
    return base, marks


def is_dead(nick: str) -> bool:
    return DEAD_MARK in split_marks(nick)[1]


def is_tribute(nick: str) -> bool:
    """Tributed, so it can't fight: soul overdrive (^) nullifies the tribute, so 'Rocky^#' isn't."""
    marks = split_marks(nick)[1]
    return TRIBUTE_MARK in marks and OVERDRIVE_MARK not in marks


def is_overdrive(nick: str) -> bool:
    return OVERDRIVE_MARK in split_marks(nick)[1]


def is_shiny(nick: str) -> bool:
    """Whether the pair is a shiny kept apart (*~): shown in box, but not in the gyms, the encounters or soul
    overdrive."""
    return SHINY_MARK in split_marks(nick)[1]


def is_static(nick: str) -> bool:
    """Whether the pair is a static encounter (|): never an encounter left."""
    return STATIC_MARK in split_marks(nick)[1]


def box_order(rows: list[Row]) -> list[Row]:
    """The rows as box draws them: the static encounters, then the Shiny ones, at the end."""
    return sorted(rows, key=lambda row: 2 if is_shiny(row[1]) else 1 if is_static(row[1]) else 0)    # stable


def is_starter(row: Row) -> bool:
    """Whether a row (Pokémon 1, Nickname, Pokémon 2, Location...) is the starter pair."""
    return row[3].strip().lower() == STARTER.lower()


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


def split_region(key: str) -> tuple[str, str | None]:
    """A Pokémon's slug without its regional mark, and the region: 'meowth-g' -> ('meowth', 'galar'),
    'diglett-alola' -> ('diglett-alola', None). Without the gender mark: split_gender goes first."""
    base, _, mark = key.rpartition("-")
    if base and mark in REGIONS:
        return base, REGIONS[mark]
    return key, None


def clean_nick(nick: str) -> str:
    """Nickname as shown: without the marks at the end ('Kaladink+' -> 'Kaladink', 'Rocky^+' -> 'Rocky')."""
    return split_marks(nick)[0]
