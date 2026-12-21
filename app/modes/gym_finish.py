"""gym_finish mode: after the fight against the leader started with gym_start (progress.started in run_config.json).
1. asks which pairs of its team died (Enter = none)
2. with the tributes clause, the tributed pairs: 3 of the team, out of every later gym, 2 chosen by the players
   (one each) and 1 drawn at random from the rest. Every death takes the place of one: 1 death = 1 chosen by both
   players and the random one, 2 = only the random one, 3 or more = none. With the childhood friend clause, the
   starter can't be chosen, and if the draw falls on it, it's a joker: there's no random tribute
3. marks them in pokemon_list.xlsx, the only file with these signals: + after the nickname of the dead ones, # after
   the tributed ones (box draws them in gold). Then the gym is finished and the level cap is the next leader's."""
from __future__ import annotations

import secrets
import sys

from ..core import paths
from ..core.files import rel
from ..core.pairs import DEAD_MARK, TRIBUTE_MARK, Row, clean_nick, is_dead, is_starter
from ..core.prompts import in_columns
from ..run import lists, run_config
from ..run.run_config import Config
from .gym_start import label

TRIBUTES = 3        # tributed after every gym with the tributes clause, deaths included
CHOSEN = 2          # of them, chosen by the players: one each


# ---------- deaths ----------
def dead_before(team: list[Row], rows: list[Row]) -> list[str]:
    """The nicknames of the team already marked dead in pokemon_list.xlsx (by hand), with no alive pair of that name."""
    alive = {clean_nick(row[1]).lower() for row in rows if not is_dead(row[1])}
    dead = {clean_nick(row[1]).lower() for row in rows if is_dead(row[1])}
    return [clean_nick(row[1]) for row in team if clean_nick(row[1]).lower() in dead - alive]


def ask_deaths(nicknames: list[str], already: list[str]) -> list[str]:
    """Asks which of the team's nicknames died in the fight, besides the ones already dead. Enter = none."""
    if already:
        print("Already dead in the list, so they count as deaths:", ", ".join(already))
    left = {nick.lower(): nick for nick in nicknames if nick not in already}
    if not left:
        return []
    while True:
        typed = [n.strip() for n in input("Deaths: nicknames separated by ', ' (Enter = no deaths): ").split(",")
                 if n.strip()]
        problems, deaths = [], []
        for nick in typed:
            found = left.get(clean_nick(nick).lower())
            if found is None:
                problems.append(f"'{nick}' isn't one of the team that's still alive: {', '.join(left.values())}.")
            elif found in deaths:
                problems.append(f"'{found}' is already there.")
            else:
                deaths.append(found)
        if not problems:
            return deaths
        print()
        for problem in problems:
            print(" ", problem)
        print("  Type them all again.\n")


# ---------- tributes ----------
def tribute_counts(deaths: int) -> tuple[int, bool]:
    """(chosen by the players, whether one is drawn): every death takes the place of a tribute, chosen ones first."""
    left = max(0, TRIBUTES - deaths)
    return max(0, left - 1), left > 0


def choosers(chosen: int, players: list[str]) -> list[str]:
    """Who chooses each tribute: a player each, or both together when there's only one."""
    return players[:CHOSEN] if chosen == CHOSEN else ["both players"] * chosen


def ask_tributes(choosable: list[str], who: list[str]) -> list[str]:
    """Asks for a tribute chosen by each of who, among the choosable nicknames, without repeating any."""
    chosen = []
    for chooser in who:
        left = {nick.lower(): nick for nick in choosable if nick not in chosen}
        if not left:
            print("No pair left to choose.")
            break
        print(in_columns([f"- {nick}" for nick in left.values()], fit=True))
        print()
        while True:
            typed = input(f"Tribute chosen by {chooser}: ").strip()
            nick = left.get(clean_nick(typed).lower())
            if nick:
                chosen.append(nick)
                print()
                break
            print(f"\n  Please type one of: {', '.join(left.values())}.\n")
    return chosen


def draw(pool: list[str]) -> str:
    return secrets.choice(pool)


def decide_tributes(config: Config, team: list[Row], deaths: list[str]) -> list[str]:
    """The nicknames tributed after the gym: the chosen ones and the drawn one, unless the draw was the joker."""
    chosen_count, drawn = tribute_counts(len(deaths))
    alive = [clean_nick(row[1]) for row in team if clean_nick(row[1]) not in deaths]
    starter = None
    if config["rules"].get("childhood_friend"):
        starter = next((clean_nick(row[1]) for row in team if is_starter(row) and clean_nick(row[1]) in alive), None)
    print(f"\nTributes: {len(deaths)} death{'s' * (len(deaths) != 1)}, so {chosen_count or 'none'} chosen and "
          f"{'one' if drawn else 'none'} drawn at random. They can't fight any later leader.")
    if starter:
        print(f"{starter} is the starter (childhood friend clause): it can't be chosen, and if it's drawn, it's a "
              "joker and there's no random tribute.")
    print()
    players = [player["name"] for player in config["players"]]
    tributes = ask_tributes([nick for nick in alive if nick != starter], choosers(chosen_count, players))
    pool = [nick for nick in alive if nick not in tributes]
    if drawn and pool:
        print("Drawing one of:", ", ".join(pool))
        nick = draw(pool)
        if nick == starter:
            print(f"Lucky! The draw fell on {nick}, your childhood friend. No random tribute!")
        else:
            print(f"Drawn: {nick}.")
            tributes.append(nick)
    elif drawn:
        print("No pair left to draw.")
    return tributes


# ---------- level cap ----------
def next_cap(config: Config) -> None:
    """After a gym, the level cap is the next leader's again, also if the user had typed their own in box mode."""
    level, why = lists.leader_cap(config)
    progress = config["progress"]
    if level and (level, False) != (progress.get("level_cap"), progress.get("custom_cap", False)):
        progress["level_cap"], progress["custom_cap"] = level, False
        run_config.save(config)
        print(f"The level cap is now {level}, {why}.")


# ---------- gym_finish ----------
def run() -> None:
    config = run_config.load()          # stops if init_run hasn't been run
    rows = lists.load_rows(quiet=True)
    order = run_config.leader_order(config)
    teams = lists.load_teams()
    lists.check_leaders([leader for _, leader in order])
    started = config["progress"].get("started")
    if not started:
        sys.exit("\nThere's no gym to finish: start one with gym_start. Nothing was changed.")
    leader = lists.next_leader(order, teams, started)
    team = teams.get(started.lower(), [])
    if leader is None or not team:
        config["progress"]["started"] = None
        run_config.save(config)
        sys.exit(f"\nThe team against {started} isn't in {rel(paths.GYM_LIST)} any more: start the gym again with "
                 "gym_start.")
    nicknames = [clean_nick(row[1]) for row in team]
    print(f"\nGym: {label(leader)}. Team: {', '.join(nicknames)}\n")

    already = dead_before(team, rows)
    new_deaths = ask_deaths(nicknames, already)
    deaths = [nick for nick in nicknames if nick in already or nick in new_deaths]
    marks = {nick: DEAD_MARK for nick in new_deaths}
    if config["rules"].get("tributes"):                     # the tributes clause
        marks.update({nick: TRIBUTE_MARK for nick in decide_tributes(config, team, deaths)})
    print()
    if marks:
        lists.mark(marks)

    config["progress"]["started"] = None
    run_config.save(config)
    next_cap(config)
    print(f"\nThe gym against {leader[1]} is finished.")
