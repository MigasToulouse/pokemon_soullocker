"""Conventions encoded in the nickname column of pokemon_list.xlsx."""

DEAD_MARK = "+"        # a nickname ending in "+" means the pair is dead
MISSED = "MISSED"      # nickname of a missed encounter (exact, in capitals)


def is_dead(nick):
    return nick.rstrip().endswith(DEAD_MARK)


def clean_nick(nick):
    """Nickname as shown: without the dead mark at the end ('Kaladink+' -> 'Kaladink')."""
    return nick.rstrip().rstrip(DEAD_MARK).rstrip()
