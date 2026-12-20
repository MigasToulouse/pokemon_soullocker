"""Conventions encoded in the nickname and Pokémon columns of pokemon_list.xlsx."""

DEAD_MARK = "+"        # a nickname ending in "+" means the pair is dead
MISSED = "MISSED"      # nickname of a missed encounter (exact, in capitals)
UNKNOWN = "?"          # Pokémon cell not known yet (same as leaving it empty)


def is_dead(nick):
    return nick.rstrip().endswith(DEAD_MARK)


def is_unknown(pokemon):
    """Whether the Pokémon of a cell is still to be filled in."""
    return pokemon in ("", UNKNOWN)


def clean_nick(nick):
    """Nickname as shown: without the dead mark at the end ('Kaladink+' -> 'Kaladink')."""
    return nick.rstrip().rstrip(DEAD_MARK).rstrip()
