"""gym_start mode: asks for the leader and the team (1 to 6 pairs), saves the team in gym_list.xlsx and
renders it with the leader -> images/gyms/gym<n>_<leader>.png (<name>.png for the Elite Four, e.g. elite_four.png).
No bans here: gym_finish decides them after the fight. The leader is asked first: which pairs can be chosen depends
on it with the tributes clause (its own tributes are being replaced). Only one gym is started at a time."""
from __future__ import annotations

import sys

from ..core import paths
from ..core.files import rel
from ..core.naming import leader_slugs
from ..core.pairs import MISSED, Row, clean_nick, is_dead, is_unknown
from ..core.prompts import in_columns
from ..core.settings import GYM_SIZE
from ..rendering import render
from ..run import lists, run_config
from ..run.run_config import Leader

ELITE_FOUR_KEYS = ("e", "e4", "elite", "elite4")      # besides its name and its first letter


# ---------- leader ----------
def find_leader(typed: str, order: list[Leader]) -> Leader | None:
    """The (number, name) typed as a number, a name or both ('5', 'Norman', '5 Norman'), or None."""
    number, _, rest = typed.partition(" ")
    for leader in order:
        if number.isdecimal():
            if leader[0] == int(number) and (not rest.strip() or leader_slugs(rest)[:1] == leader_slugs(leader[1])[:1]):
                return leader
        elif leader_slugs(typed)[:1] == leader_slugs(leader[1])[:1]:
            return leader
        elif leader[0] is None and typed.lower() in (leader[1][0].lower(), *ELITE_FOUR_KEYS):
            return leader
    return None


def label(leader: Leader) -> str:
    return f"{leader[0] or leader[1][0]} - {leader[1]}"


def ask_leader(order: list[Leader], teams: dict[str, list[Row]], following: Leader) -> Leader:
    """Shows the run's leaders and asks for one. Enter = following, the next one."""
    def has_team(leader: Leader) -> bool:
        return bool(teams.get(leader[1].lower()))

    def state(leader: Leader) -> str:
        if not has_team(leader):
            return ""
        return " (finished)" if lists.finished(teams[leader[1].lower()]) else " (started)"

    print("\nLeaders:\n")
    print(in_columns([label(leader) + state(leader) for leader in order]))
    print()
    while True:
        typed = input(f"Which leader? Number or name (Enter = {label(following)}): ").strip()
        leader = find_leader(typed, order) if typed else following
        if leader:
            break
        print("\n  That isn't one of the leaders. Choose one from the list above, e.g. "
              f"'{order[0][0]}' or '{order[0][1]}'.\n")
    print(f"\nLeader: {label(leader)}")
    if has_team(leader):
        print("Its saved team will be replaced:", ", ".join(clean_nick(r[1]) for r in teams[leader[1].lower()]))
    return leader


# ---------- team ----------
def why_not(row: Row, used: dict[str, str]) -> str | None:
    """Why a pair can't be in the team, or None if it can. used = {nickname: leader} of the tributes."""
    nick = clean_nick(row[1])
    if is_dead(row[1]):
        return f"'{nick}' is dead."
    missing = [f"Pokémon {n}" for n, pokemon in ((1, row[0]), (2, row[2])) if is_unknown(pokemon)]
    if missing:
        return f"'{nick}' has no {' or '.join(missing)} yet. Fill it in pokemon_list.xlsx first."
    if nick.lower() in used:
        return f"'{nick}' was a tribute against {used[nick.lower()]}, and the tributes clause is on."
    return None


def ask_team(rows: list[Row], used: dict[str, str]) -> list[Row]:
    """Shows the nicknames that can be chosen, asks for 1 to GYM_SIZE of them separated by commas and
    returns their rows in that order.
    The valid ones are kept when another one is wrong, so only that one has to be typed again."""
    by_nick = {}
    for row in rows:
        key = clean_nick(row[1]).lower()
        if row[1] != MISSED and (key not in by_nick or is_dead(by_nick[key][1])):    # a reused nickname: the alive one
            by_nick[key] = row
    available = [clean_nick(row[1]) for row in by_nick.values() if not why_not(row, used)]
    if not available:
        sys.exit("\nNo pair can be chosen: they're all dead, missing a Pokémon or tributes.")
    print("\nAvailable nicknames:\n")
    print(in_columns([f"- {nick}" for nick in available], fit=True))
    print()
    chosen = []
    while True:
        if chosen:
            print("So far:", ", ".join(clean_nick(r[1]) for r in chosen))
            prompt = f"Up to {GYM_SIZE - len(chosen)} more (Enter = continue with these): "
        else:
            prompt = f"Team: 1 to {GYM_SIZE} nicknames separated by ', ': "
        typed = [n.strip() for n in input(prompt).split(",") if n.strip()]
        if not typed and chosen:
            return chosen
        problems, valid = [], []
        for nick in typed:
            row = by_nick.get(clean_nick(nick).lower())
            if nick == MISSED:
                problems.append(f"{MISSED} is a missed encounter, not a pair.")
            elif row is None:
                problems.append(f"'{nick}' isn't in the list.")
            elif row in chosen or row in valid:
                problems.append(f"'{clean_nick(row[1])}' is already chosen.")
            else:
                reason = why_not(row, used)
                if reason:
                    problems.append(reason)
                else:
                    valid.append(row)
        if not typed:
            problems.append("Type at least one nickname.")
        if len(chosen) + len(valid) > GYM_SIZE:
            problems.append(f"That makes {len(chosen) + len(valid)} pairs and the maximum is {GYM_SIZE}. "
                            "None of these were added.")
            valid = []
        chosen += valid
        if not problems:
            return chosen
        print()
        for problem in problems:
            print(" ", problem)
        print()
        if len(chosen) == GYM_SIZE:
            return chosen


# ---------- gym_start ----------
def run() -> None:
    config = run_config.load()          # stops if init_run hasn't been run
    rows = lists.load_rows()
    order = run_config.leader_order(config)
    teams = lists.load_teams()
    lists.check_leaders([leader for _, leader in order])
    started = lists.started_leader(order, teams)
    following = started or lists.next_leader(order, teams)
    if following is None:
        sys.exit("\nWARNING: there are no leaders left, they're all finished. Nothing was changed.\n"
                 f"To repeat one, empty its pairs in {rel(paths.GYM_LIST)} (keep the Leader column) and run gym_start "
                 "again.")
    if started:
        print(f"\nThe gym against {started[1]} was started and isn't finished: its team can be chosen again, or run "
              "gym_finish after the fight.")
    number, name = ask_leader(order, teams, following)
    if started and (number, name) != started:
        sys.exit(f"\nFinish the gym against {started[1]} first, with gym_finish. Nothing was changed.")

    used = {}
    if config["rules"].get("tributes"):                     # the tributes clause
        used = {nick: leader or "another leader" for nick, leader in lists.tributes(teams).items()
                if leader.lower() != name.lower()}
    team = ask_team(rows, used)

    print()
    lists.save_team(name, team)
    lists.sync_started(config)
    level_cap = run_config.level_cap(config)                # box's, even the user's own
    if level_cap is None:
        print("No level cap saved yet, so the image won't show it. Box mode asks for it.")
    render(team, paths.gym_image(number, name), (number, name), level_cap=level_cap)
    tributes = " and the tributes" if config["rules"].get("tributes") else ""
    print(f"\nAfter the fight, run gym_finish: it asks for the deaths{tributes}.")
