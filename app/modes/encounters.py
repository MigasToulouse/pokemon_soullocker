"""Encounters mode: the encounters still to be done in pokemon_list.xlsx -> images/encounters_left.png, and where they
are on the map of the region -> images/encounters_map.png (in the games that have one).
An encounter is left while Pokémon 1, Pokémon 2 or both are empty or "?". Missed encounters, static ones (|)
and shinies kept apart (~) aren't left.
Only the ones that can be done before the next leader not beaten is: the locations of that leader in
encounters_milestones.json (every one reachable until then), with "Encounters until {gym} is cleared" below the
name of the game. Rows whose location isn't one of the game's (added by the players) are always shown. With every
leader beaten, or in a game without entries (Scarlet, Violet), every encounter left. rules.encounters_until_gym
false (the players' choice in init_run; the default of a romhack, and of runs made before it existed in a romhack) =
always every encounter left.
The missing Pokémon are left blank, not drawn as Unown "?": most cells would be one."""
from __future__ import annotations

import os

from ..core import paths, static
from ..core.pairs import MISSED, Row, is_shiny, is_static, is_unknown
from ..rendering import render, render_map
from ..run import lists, run_config
from ..run.run_config import Config

UNTIL = "Encounters until {} is cleared"


def is_left(row: Row) -> bool:
    """Whether the encounter is still to be done."""
    pokemon1, nick, pokemon2, _ = row
    if nick == MISSED or is_shiny(nick) or is_static(nick):
        return False
    return is_unknown(pokemon1) or is_unknown(pokemon2)


def next_milestone(config: Config) -> dict[str, list[str] | str] | None:
    """{gym, locations} of the next leader not beaten (the one started, else the first without a team), or None, also
    when the players turned it off (rules.encounters_until_gym)."""
    if not config["rules"].get("encounters_until_gym", not config.get("romhack_name")):
        return None
    teams = lists.load_teams() if os.path.exists(paths.GYM_LIST) else {}
    following = lists.next_leader(run_config.leader_order(config), teams, config["progress"].get("started"))
    return static.milestones(config["game"]).get(following[1]) if following else None


def run() -> None:
    config = run_config.load()          # stops if init_run hasn't been run
    lists.remind_started(config)
    rows = [row for row in lists.load_rows(need_nickname=False) if is_left(row)]
    milestone, heading = next_milestone(config), None
    if milestone:
        reachable, known = set(milestone["locations"]), set(static.locations(config["game"]))
        rows = [row for row in rows if row[3] in reachable or row[3] not in known]
        heading = UNTIL.format(milestone["gym"])
    if not rows:
        until = f" until {milestone['gym']} is cleared" if milestone else ""
        print(f"No encounters left{until}: every row has both Pokémon or is MISSED. No image was made.")
        return
    print(f"{len(rows)} encounters left" + (f" ({heading[0].lower() + heading[1:]})" if heading else ""))
    render(rows, paths.ENCOUNTERS_IMAGE, draw_unknown=False, heading=heading)
    render_map([row[3] for row in rows if row[3]], paths.ENCOUNTERS_MAP, heading)
