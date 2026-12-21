"""Gym mode: asks for the leader and the team (1 to 6 pairs), saves the team in gym_list.xlsx and
renders it with the leader -> images/gyms/gym<n>_<leader>.png (<name>.png for the Elite Four, e.g. elite_four.png).
The leader is asked first: which pairs can be chosen depends on it with the winners clause."""
from __future__ import annotations

import sys

from ..core import paths
from ..core.files import rel
from ..core.naming import leader_slugs
from ..core.pairs import MISSED, Row, clean_nick, is_dead, is_starter, is_unknown
from ..core.prompts import in_columns
from ..core.settings import GYM_SIZE
from ..rendering import render
from ..run import lists, run_config
from ..run.run_config import Config, Leader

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


def ask_leader(order: list[Leader], teams: dict[str, list[Row]], following: Leader) -> Leader:
    """Shows the run's leaders and asks for one. Enter = following, the next one."""
    def label(leader: Leader) -> str:
        return f"{leader[0] or leader[1][0]} - {leader[1]}"

    def has_team(leader: Leader) -> bool:
        return bool(teams.get(leader[1].lower()))

    print("\nLeaders:\n")
    print(in_columns([label(leader) + (" (team saved)" if has_team(leader) else "") for leader in order]))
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
    """Why a pair can't be in the team, or None if it can. used = {nickname: leader} of the banned winners."""
    nick = clean_nick(row[1])
    if is_dead(row[1]):
        return f"'{nick}' is dead."
    missing = [f"Pokémon {n}" for n, pokemon in ((1, row[0]), (2, row[2])) if is_unknown(pokemon)]
    if missing:
        return f"'{nick}' has no {' or '.join(missing)} yet. Fill it in pokemon_list.xlsx first."
    if nick.lower() in used:
        return f"'{nick}' was already used against {used[nick.lower()]}, and the winners clause is on."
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
        sys.exit("\nNo pair can be chosen: they're all dead, missing a Pokémon or banned winners.")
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


def next_cap(config: Config) -> None:
    """After a gym, the level cap is the next leader's again, also if the user had typed their own in box mode."""
    level, why = lists.leader_cap(config)
    progress = config["progress"]
    if level and (level, False) != (progress.get("level_cap"), progress.get("custom_cap", False)):
        progress["level_cap"], progress["custom_cap"] = level, False
        run_config.save(config)
        print(f"The level cap is now {level}, {why}.")


# ---------- gym ----------
def run() -> None:
    config = run_config.load()          # stops if init_run hasn't been run
    rows = lists.load_rows()
    order = run_config.leader_order(config)
    teams = lists.load_teams()
    lists.check_leaders([leader for _, leader in order])
    following = lists.next_leader(order, teams)
    if following is None:
        sys.exit("\nWARNING: there are no leaders left, they all have a saved team. Nothing was changed.\n"
                 f"To repeat one, empty its pairs in {rel(paths.GYM_LIST)} (keep the Leader column) and run gym again.")
    number, name = ask_leader(order, teams, following)

    rules = config["rules"]
    starter_too = not rules.get("childhood_friend")         # the childhood friend clause: the starter never wins
    used = {}
    if rules.get("winners_banned"):                         # the winners clause
        used = {clean_nick(row[1]).lower(): row[4] or "another leader"
                for leader, team in teams.items() if leader != name.lower() for row in team
                if starter_too or not is_starter(row)}
    team = ask_team(rows, used)

    print()
    lists.save_team(name, team)
    winners = lists.winners(starter_too)
    if winners != config["progress"].get("winners"):
        config["progress"]["winners"] = winners
        run_config.save(config)

    level_cap = run_config.level_cap(config)                # box's, even the user's own
    if level_cap is None:
        print("No level cap saved yet, so the image won't show it. Box mode asks for it.")
    render(team, paths.gym_image(number, name), (number, name), level_cap=level_cap)
    next_cap(config)
