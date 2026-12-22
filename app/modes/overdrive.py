"""Not a mode: the soul overdrive of the pairs, which box, gym_start and gym_finish check before anything else.
With the soul overdrive clause, a pair whose two Pokémon are the same or of the same evolution line (a regional form
is another line) is in soul overdrive; with the childhood friend clause, the starter pair is. Its nickname gets ^ in
pokemon_list.xlsx, and from then on it can't be tributed: it can't be chosen, and the draw falling on it is a joker.
The players can add ^ by hand too. The nicknames that have had it are kept in progress.overdrive of run_config.json,
so the program never adds it again: once a pair has it, only the players remove it."""
from __future__ import annotations

from ..core.pairs import (
    MISSED,
    OVERDRIVE_MARK,
    clean_nick,
    is_dead,
    is_overdrive,
    is_shiny,
    is_starter,
    is_tribute,
    is_unknown,
)
from ..downloads.pokemon import same_line
from ..run import lists, run_config
from ..run.run_config import Config

OVERDRIVE = "Two souls, one blazing heart! Their bond overflows with energy, and no tribute can break it."
FRIEND = "Together since the very first step! A friendship forged in childhood shines beyond any tribute."


def check(config: Config) -> None:
    """Adds ^ to the pairs that have just come into soul overdrive, and says why."""
    rules = config["rules"]
    clause, friend = rules.get("soul_overdrive"), rules.get("childhood_friend")
    if not (clause or friend):
        return
    progress = config["progress"]
    seen = list(progress.get("overdrive") or [])
    known = {nick.lower() for nick in seen}
    found = {}                                  # {nickname: why}
    for p1, nick, p2, location in lists.load_rows(quiet=True):
        name, key = clean_nick(nick), clean_nick(nick).lower()
        if nick == MISSED or not name or is_shiny(nick) or key in known:
            continue
        if is_dead(nick) or is_tribute(nick):
            continue
        if is_overdrive(nick):                  # added by hand: never again by the program either
            seen.append(name)
        elif friend and is_starter((p1, nick, p2, location)):
            found[name] = f"{name} is your childhood friend. {FRIEND}"
        elif clause and not is_unknown(p1) and not is_unknown(p2) and same_line(p1, p2):
            found[name] = f"{name} ({p1.rstrip('*')} and {p2.rstrip('*')}): {OVERDRIVE}"
        known.add(key)
    if found:
        print("\nSoul overdrive!")
        for why in found.values():
            print(" ", why)
        lists.mark(dict.fromkeys(found, OVERDRIVE_MARK))
    if len(seen) + len(found) != len(progress.get("overdrive") or []):
        progress["overdrive"] = seen + list(found)
        run_config.save(config)
