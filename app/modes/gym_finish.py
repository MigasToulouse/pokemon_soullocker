"""gym_finish mode: after the fight against the leader started with gym_start (progress.started in run_config.json).
1. asks which pairs of its team died (Enter = none), by nickname or by their number in the list shown
2. with the tributes clause, the tributed pairs: 3 of the team, out of every later gym, 2 chosen by the players
   (one each) and 1 drawn at random from the rest. Every death takes the place of one: 1 death = 1 chosen by the
   player whose Pokémon didn't die (by both if both did) and the random one, 2 = only the random one, 3 or more =
   none. With the childhood friend clause, the starter can't be chosen, and if the draw falls on it, it's a joker:
   there's no random tribute
3. renders how the gym ended -> images/gyms/gym<n>_<leader>_end.png (<name>_end.png for the Elite Four): the team
   with the dead and the tributed ones and, with the tributes clause, who tributed each one below
4. marks them in pokemon_list.xlsx, the only file with these signals: + after the nickname of the dead ones, # after
   the tributed ones (box draws them in gold). Then the gym is finished and the level cap is the next leader's.
Nothing changes before step 4, so if the image can't be made, gym_finish can be run again."""
from __future__ import annotations

import secrets
import sys
from time import sleep
from typing import NamedTuple

from ..core import paths
from ..core.files import rel
from ..core.pairs import DEAD_MARK, TRIBUTE_MARK, Row, clean_nick, is_dead, is_starter
from ..core.prompts import numbered, pick
from ..rendering import render
from ..run import lists, run_config
from ..run.run_config import Config
from .gym_start import label, nick_key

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
    left = [nick for nick in nicknames if nick not in already]
    if not left:
        return []
    print(numbered(left))
    print()
    while True:
        typed = [n.strip() for n in input("Deaths: nicknames or numbers separated by ', ' (Enter = no deaths): ")
                 .split(",") if n.strip()]
        problems, deaths = [], []
        for nick in typed:
            found = pick(nick, left, nick_key)
            if found is None:
                problems.append(f"'{nick}' isn't one of the team that's still alive ({', '.join(left)}) or one of "
                                f"their numbers (1 to {len(left)}).")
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


def choosers(chosen: int, players: list[str], died: str | None = None) -> list[str]:
    """Who chooses each tribute: a player each or, when there's only one, the player whose Pokémon didn't die (died =
    the other one's name), or both together if both died (None)."""
    if chosen == CHOSEN:
        return players[:CHOSEN]
    other = [player for player in players if died and player != died]
    return (other[:1] or ["both players"]) * chosen


def ask_whose(players: list[str]) -> str | None:
    """Whose Pokémon died in the fight, with only one death: a player's name, or None if both of the pair died."""
    print(numbered([*players, "both"]))
    print()
    while True:
        typed = pick(input("Whose Pokémon died? Name or number: "), [*players, "both"])
        if typed == "both":
            return None
        if typed:
            return typed
        print(f"\n  Please type {players[0]}, {players[1]}, their number or both.\n")


def ask_tributes(choosable: list[str], who: list[str]) -> list[str]:
    """Asks for a tribute chosen by each of who, among the choosable nicknames, without repeating any."""
    chosen = []
    for chooser in who:
        left = [nick for nick in choosable if nick not in chosen]
        if not left:
            print("No pair left to choose.")
            break
        print(numbered(left))
        print()
        while True:
            nick = pick(input(f"Tribute chosen by {chooser} (nickname or number): "), left, nick_key)
            if nick:
                chosen.append(nick)
                print()
                break
            print(f"\n  Please type one of: {', '.join(left)}, or its number (1 to {len(left)}).\n")
    return chosen


def draw(pool: list[str]) -> str:
    return secrets.choice(pool)


DRAW_STEPS = 18         # names the roulette of the draw goes through before it stops
LINE = 46               # width of the frame of the draw


def reveal(pool: list[str], nick: str) -> None:
    """The suspense of the draw: a roulette through the pool that slows down until it stops on nick. Only in a
    terminal: piped, it just goes on."""
    print(f"\n{' THE DRAW ':=^{LINE}}")
    print("In the draw:", ", ".join(pool))
    if not sys.stdout.isatty() or len(pool) < 2:
        return
    print()
    width = max(len(name) for name in pool) + 12
    first = (pool.index(nick) - DRAW_STEPS) % len(pool)
    for step in range(DRAW_STEPS + 1):
        print(f"\r    >>>  {pool[(first + step) % len(pool)]}  <<<".ljust(width), end="", flush=True)
        sleep(0.05 + 0.45 * (step / DRAW_STEPS) ** 3)          # slower and slower
    sleep(0.8)
    print()


class Tributes(NamedTuple):
    """What decide_tributes decided."""
    chosen: list[tuple[str, str]]       # (who chose it: a player or "both players", nickname)
    drawn: str | None                   # the pair the draw fell on, if there was a draw
    joker: bool                         # the draw fell on the childhood friend: no random tribute

    def names(self) -> list[str]:
        """The nicknames tributed."""
        return [nick for _, nick in self.chosen] + ([self.drawn] if self.drawn and not self.joker else [])


def decide_tributes(config: Config, team: list[Row], deaths: list[str]) -> Tributes:
    """The tributes after the gym: the chosen ones and the drawn one, unless the draw was the joker."""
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
    died = None
    if chosen_count == 1:                   # one death: the tribute is chosen by the player whose Pokémon survived
        died = ask_whose(players)
        print()
    who = choosers(chosen_count, players, died)
    chosen = list(zip(who, ask_tributes([nick for nick in alive if nick != starter], who)))
    pool = [nick for nick in alive if nick not in [nick for _, nick in chosen]]
    nick = None
    if drawn and pool:
        nick = draw(pool)
        reveal(pool, nick)
        print()
        if nick == starter:
            print(f"  *** Lucky! The draw fell on {nick}, your childhood friend. No random tribute! ***")
        else:
            print(f"  *** {nick} is the random tribute! ***")
        print("=" * LINE)
    elif drawn:
        print("No pair left to draw.")
    return Tributes(chosen, nick, nick is not None and nick == starter)


def tribute_notes(tributes: Tributes) -> list[str]:
    """The lines below the image of how the gym ended: the heading, then who tributed each pair and the draw.
    Only the heading "No tributes!" if there were none."""
    notes = [f"{who[:1].upper()}{who[1:]}: {nick}" for who, nick in tributes.chosen]
    if tributes.joker:
        notes.append(f"Random: {tributes.drawn}, the childhood friend. No tribute!")
    elif tributes.drawn:
        notes.append(f"Random: {tributes.drawn}")
    return ["Tributes", *notes] if tributes.names() else ["No tributes!"]


# ---------- the image ----------
def final_rows(team: list[Row], deaths: list[str], tributed: list[str]) -> list[Row]:
    """The team as the gym ended: # after the nicknames of the tributed pairs, + after the dead ones."""
    rows = []
    for p1, nick, p2, loc, *_ in team:
        nick = clean_nick(nick)
        rows.append((p1, nick + TRIBUTE_MARK * (nick in tributed) + DEAD_MARK * (nick in deaths), p2, loc))
    return rows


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
    notes = []
    if config["rules"].get("tributes"):                     # the tributes clause
        tributes = decide_tributes(config, team, deaths)
        marks.update({nick: TRIBUTE_MARK for nick in tributes.names()})
        notes = tribute_notes(tributes)
    tributed = [nick for nick, mark in marks.items() if mark == TRIBUTE_MARK]
    render(final_rows(team, deaths, tributed), paths.gym_image(*leader, paths.END), leader,
           level_cap=run_config.level_cap(config), notes=notes, won=True)
    print()
    if marks:
        lists.mark(marks)

    config["progress"]["started"] = None
    run_config.save(config)
    next_cap(config)
    print(f"\nThe gym against {leader[1]} is finished.")
