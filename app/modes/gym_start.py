"""gym_start mode: asks for the leader and the team (1 to 6 pairs), saves the team in gym_list.xlsx and
renders it with the leader -> images/gyms/gym<n>_<leader>_start.png (<name>_start.png for the Elite Four, e.g.
elite_four_start.png).
No tributes here: gym_finish decides them after the fight. The gym is started (progress.started in run_config.json)
until gym_finish, and only one is started at a time. Before anything, the soul overdrive of the pairs is checked
(overdrive.py), so the image shows it."""
from __future__ import annotations

import sys

from ..core import paths
from ..core.files import rel
from ..core.naming import leader_slugs
from ..core.pairs import MISSED, SHINY_MARK, TRIBUTE_MARK, Row, clean_nick, is_dead, is_shiny, is_tribute, is_unknown
from ..core.prompts import from_number, in_columns, numbered
from ..core.settings import GYM_SIZE
from ..rendering import render
from ..run import lists, run_config
from ..run.run_config import Leader
from . import end_run, overdrive

ELITE_FOUR_KEYS = ("e", "e4", "elite", "elite4")      # besides its name and its first letter


def nick_key(nick: str) -> str:
    """How nicknames are compared when typed: without the marks, and without capitals."""
    return clean_nick(nick).lower()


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


def ask_leader(order: list[Leader], teams: dict[str, list[Row]], following: Leader, started: str | None = None
               ) -> Leader:
    """Shows the run's leaders and asks for one. Enter = following, the next one. started = the leader whose gym is
    started, if there's one."""
    def has_team(leader: Leader) -> bool:
        return bool(teams.get(leader[1].lower()))

    def state(leader: Leader) -> str:
        if started and leader[1].lower() == started.lower():
            return " (started)"
        return " (finished)" if has_team(leader) else ""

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
def why_not(row: Row) -> str | None:
    """Why a pair can't be in the team, or None if it can."""
    nick = clean_nick(row[1])
    if is_dead(row[1]):
        return f"'{nick}' is dead."
    if is_shiny(row[1]):
        return f"'{nick}' is a shiny kept apart ({SHINY_MARK}): it fights once you remove it, to replace a pair."
    if is_tribute(row[1]):
        return f"'{nick}' is tributed ({TRIBUTE_MARK} in pokemon_list.xlsx): it can't fight any more leaders."
    missing = [f"Pokémon {n}" for n, pokemon in ((1, row[0]), (2, row[2])) if is_unknown(pokemon)]
    if missing:
        return f"'{nick}' has no {' or '.join(missing)} yet. Fill it in pokemon_list.xlsx first."
    return None


def ask_team(rows: list[Row], full: bool = False) -> list[Row]:
    """Shows the nicknames that can be chosen, numbered, asks for 1 to GYM_SIZE of them separated by commas, as
    nicknames or numbers, and returns their rows in that order. A nickname made only of digits is the nickname.
    The valid ones are kept when another one is wrong, so only that one has to be typed again.
    full (the tributes clause) = exactly GYM_SIZE, or every one available if there are fewer."""
    by_nick = {}
    for row in rows:
        key = nick_key(row[1])
        usable = key not in by_nick or why_not(by_nick[key])        # a reused nickname: the usable one
        if row[1] != MISSED and usable:
            by_nick[key] = row
    available = [row for row in by_nick.values() if not why_not(row)]
    if not available:
        if not end_run.offer("WARNING: no pair can be chosen: they're all dead, missing a Pokémon or tributed."):
            sys.exit("\nNothing was changed.")
        sys.exit()
    print("\nAvailable nicknames:\n")
    print(numbered([clean_nick(row[1]) for row in available]))
    needed = min(GYM_SIZE, len(available)) if full else 1
    if full:
        print()
        print(FULL_TEAM.format(needed))
    print()
    chosen = []
    while True:
        if chosen:
            print("So far:", ", ".join(clean_nick(r[1]) for r in chosen))
            prompt = (f"{needed - len(chosen)} more: " if full
                      else f"Up to {GYM_SIZE - len(chosen)} more (Enter = continue with these): ")
        else:
            prompt = (f"Team: {needed} nicknames or numbers separated by ', ': " if full
                      else f"Team: 1 to {GYM_SIZE} nicknames or numbers separated by ', ': ")
        typed = [n.strip() for n in input(prompt).split(",") if n.strip()]
        if not typed and len(chosen) >= needed:
            return chosen
        problems, valid = [], []
        for nick in typed:
            row = by_nick.get(nick_key(nick))
            if row is None and nick.isdecimal():
                row = from_number(nick, available)
                if row is None:
                    problems.append(f"{nick} isn't one of the numbers: 1 to {len(available)}.")
                    continue
            if nick == MISSED:
                problems.append(f"{MISSED} is a missed encounter, not a pair.")
            elif row is None:
                problems.append(f"'{nick}' isn't in the list.")
            elif row in chosen or row in valid:
                problems.append(f"'{clean_nick(row[1])}' is already chosen.")
            else:
                reason = why_not(row)
                if reason:
                    problems.append(reason)
                else:
                    valid.append(row)
        if not typed:
            problems.append(f"Type {needed - len(chosen)} more nicknames or numbers." if full and chosen
                            else "Type at least one nickname or number.")
        if len(chosen) + len(valid) > GYM_SIZE:
            problems.append(f"That makes {len(chosen) + len(valid)} pairs and the maximum is {GYM_SIZE}. "
                            "None of these were added.")
            valid = []
        chosen += valid
        if not problems and len(chosen) >= needed:
            return chosen
        if not problems:
            continue
        print()
        for problem in problems:
            print(" ", problem)
        print()
        if len(chosen) == (needed if full else GYM_SIZE):        # nothing more can be added
            return chosen


FULL_TEAM = ("With the tributes clause the team is always full: six pairs, or every one that can fight if there are "
             "fewer. Choose {}.")


# ---------- gym_start ----------
def run() -> None:
    config = run_config.load()          # stops if init_run hasn't been run
    overdrive.check(config)
    rows = lists.load_rows()
    order = run_config.leader_order(config)
    teams = lists.load_teams()
    lists.check_leaders([leader for _, leader in order])
    started = config["progress"].get("started")
    following = lists.next_leader(order, teams, started)
    if following is None and not started:
        sys.exit("\nWARNING: there are no leaders left, they all have a saved team. Nothing was changed.\n"
                 f"To repeat one, empty its pairs in {rel(paths.GYM_LIST)} (keep the Leader column) and run gym_start "
                 "again.")
    if started:
        print(f"\nThe gym against {started} was started and isn't finished: its team can be chosen again, or run "
              "gym_finish after the fight.")
    number, name = ask_leader(order, teams, following or order[0], started)
    if started and name.lower() != started.lower():
        sys.exit(f"\nFinish the gym against {started} first, with gym_finish. Nothing was changed.")
    team = ask_team(rows, full=bool(config["rules"].get("tributes")))

    print()
    lists.save_team(name, team)
    config["progress"]["started"] = name
    run_config.save(config)
    level_cap = run_config.level_cap(config)                # box's, even the user's own
    if level_cap is None:
        print("No level cap saved yet, so the image won't show it. Box mode asks for it.")
    render(team, paths.gym_image(number, name, paths.START), (number, name), level_cap=level_cap, slots=GYM_SIZE)
    tributes = " and the tributes" if config["rules"].get("tributes") else ""
    print(f"\nAfter the fight, run gym_finish: it asks for the deaths{tributes}.")
