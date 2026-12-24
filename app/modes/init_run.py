"""init_run mode: sets up a new run, which becomes the active one. The ones there were stay as they are.
The Python packages are checked before this module is imported (see cli.main). install_dependencies installs them.
First it asks everything, without creating or downloading anything:
1. base game (its locations and leader levels are looked up in app/static/data, after the questions) and the name
   of the romhack, if it's one. The folder of the run is named after the romhack or, without one, the base game
2. generations
3. clauses, one subsection each: the level cap (each leader's lowest or highest level), the tributes clause (after
   every gym, 3 pairs of its team are tributed, out of the later ones: 2 chosen, 1 drawn, deaths taking their place),
   only with it the soul overdrive clause (a pair of the same Pokémon or evolution line is in soul overdrive, ^: never
   tributed, as it can't be chosen and is a joker in the draw; it can still die) and, only with that one, the
   childhood friend clause (the starter pair is in soul overdrive), and whether encounters mode shows only the
   encounters reachable before the next leader (encounters_milestones.json; off by default in a romhack)
4. players
Then it does the rest without asking anything more, so the user can leave it running. If the files in
app/static/data are missing, it makes them again before anything else:
5. folders + pokemon_list.xlsx / gym_list.xlsx (always new: the folder of the run is new)
6. gym leaders and their medals, Elite Four + champion, the game's locations in pokemon_list.xlsx and the leaders in
   gym_list.xlsx
7. every Pokémon sprite up to the chosen generation that isn't in shared_sprites from another run, and the
   drop-down lists with their names in pokemon_list.xlsx; then the females that look different and the forms of the
   game's regions (pokemon_forms.json), so that box draws what it asks without downloading
8. player trainer sprites (always downloaded again)
9. run_config.json with everything chosen and generated (always written last)"""
from __future__ import annotations

import os
from datetime import datetime

from ..core import paths, static
from ..core.files import rel
from ..core.naming import folder_name, game_key, ordinal, pokemon_name, safe_filename
from ..core.prompts import ask_yes_no, in_columns
from ..core.settings import GAMES, GENERATIONS, NAME_LENGTH, SHARED_FOLDERS, TRAINER_SPRITE
from ..downloads import static_data
from ..downloads.leaders import download_leaders
from ..downloads.medals import download_medals
from ..downloads.pokemon import download_all_pokemon, prefetch_sprites
from ..downloads.trainers import download_trainers
from ..run import lists, run_config
from . import overdrive


def section(number: int, title: str) -> None:
    """Title of a step, with space around it."""
    print(f"\n\n== {number}. {title} ==\n")


def subsection(title: str) -> None:
    print(f"-- {title} --\n")


# ---------- 1. base game and romhack ----------
def ask_game() -> str:
    """Key of the base game in games.json."""
    names = in_columns([f"- {g['name']}" for g in GAMES.values()])
    print(f"Supported games:\n\n{names}\n")
    while True:
        typed = input("Which is the base game? (e.g. Emerald): ").strip()
        key = game_key(typed)
        if key in GAMES:
            return key
        print(f"\n  '{typed}' isn't one of the supported games. Choose one from the list above.\n")


def ask_romhack() -> str | None:
    """The name of the romhack, or None if the base game is played as it is."""
    while True:
        typed = input("Romhack name (Enter = it's not a romhack): ").strip()
        if typed.lower() in ("", "no", "none"):
            return None
        if folder_name(typed):
            return typed
        print(f"\n  Please type a name with letters or numbers, of up to {NAME_LENGTH} characters.\n")


def ask_run_name(title: str) -> str:
    """The name for the folder of the run: the romhack or the base game, unless there's already a run with it."""
    name = safe_filename(title)
    while not name or os.path.exists(paths.new_run(name)):
        if name:
            print(f"\nThere's already a run called {name}. To start it again, cancel with Ctrl+C and use end_run "
                  "first.")
        name = folder_name(input(f"Another name for this run, up to {NAME_LENGTH} characters "
                                 f"(e.g. {safe_filename(title)[:NAME_LENGTH - 2]}_2): "))
    return name


# ---------- 2. generations ----------
def ask_generations(default: int) -> int:
    """Up to which generation the run includes. Enter keeps the default: the
    generation of the Pokémon that can be caught in the game (remakes: the original game's)."""
    print("Which generations does the run include?\n")
    for gen, total in GENERATIONS.items():
        print(f"    {gen} - {ordinal(gen)} gen ({total})")
    print()
    while True:
        typed = input(f"Select a number from {min(GENERATIONS)} to {max(GENERATIONS)} "  # noqa: S608 (not SQL)
                      f"(Enter = {default}, the Pokémon in this game): ").strip()
        if not typed:
            return default
        if typed.isdigit() and int(typed) in GENERATIONS:
            return int(typed)
        print("\n  That isn't one of the options.\n")


# ---------- 3. clauses ----------
CAPS = {"max": True, "+": True, "min": False, "-": False}


def ask_upper_cap() -> bool:
    """True = the level cap is the highest level among the next leader's Pokémon, False = the lowest."""
    subsection("Level cap")
    print("The level cap comes from the next leader's Pokémon: their lowest level (min) or their highest (max).\n")
    while True:
        typed = input("Level cap (min / max, or - / +, Enter = max): ").strip().lower()
        if not typed:
            return True
        if typed in CAPS:
            return CAPS[typed]
        print("\n  Please type 'min' or 'max' (or just '-' or '+').\n")


def ask_tributes() -> bool:
    subsection("Tributes clause")
    print("Optional. After every gym, 3 pairs of its team are tributed: they can't fight any later leader, and box\n"
          "draws them in gold. Each player chooses one and the third is drawn at random from the rest. Every death\n"
          "takes the place of one: 1 death = 1 chosen by the player whose Pokémon didn't die and the random one,\n"
          "2 = only the random one, 3 = none.\n")
    return ask_yes_no("Do you want to play with this clause? (yes / no, Enter = no): ", default=False)


def ask_soul_overdrive() -> bool:
    """Only asked with the tributes clause, which it changes."""
    subsection("Soul overdrive clause")
    print(f'  "{overdrive.OVERDRIVE}"\n\n'
          "Optional, as it changes the tributes clause. A pair whose two Pokémon are the same or of the same\n"
          "evolution line (a regional form is another line) goes into soul overdrive: ^ after its nickname.\n"
          "It's never tributed: it can't be chosen, and it's a joker in the random draw: if the draw falls on it,\n"
          "there's no random tribute that time. It can still die, like any other pair, and its death counts as one.\n"
          "The ^ can also be added by hand, and only a player removes it.\n")
    return ask_yes_no("Do you want to play with this clause too? (yes / no, Enter = no): ", default=False)


def ask_childhood_friend() -> bool:
    """Only asked with the soul overdrive clause."""
    subsection("Childhood friend clause")
    print(f'  "{overdrive.FRIEND}"\n\n'
          "Optional. The starter pair goes into soul overdrive, whatever its Pokémon are.\n")
    return ask_yes_no("Do you want to play with this clause too? (yes / no, Enter = no): ", default=False)


def ask_encounters_until_gym(romhack: str | None) -> bool:
    """Whether encounters mode shows only the encounters reachable before the next leader. In a romhack the
    locations are the base game's, so it's off unless the players want it."""
    subsection("Encounters milestones")
    print("Encounters milestones: each leader is a milestone. Encounters mode can show only the encounters you can\n"
          "reach before the next leader you haven't beaten, with 'Encounters until <gym> is cleared' on top, and the\n"
          "following ones once you beat that leader (gym_finish). After the last one, every encounter left.\n"
          "It goes by the base game's routes" + (", which your romhack may have changed" if romhack else "") + ".\n")
    enter = "yes" if not romhack else "no"
    return ask_yes_no(f"Only the encounters until the next gym? (yes / no, Enter = {enter}): ", default=not romhack)


# ---------- 4. players ----------
GENDERS = {"boy": "boy", "b": "boy", "girl": "girl", "g": "girl"}


def ask_player(n: int) -> tuple[str, str]:
    while True:
        gender = GENDERS.get(input(f"Player {n} gender (boy / girl, or b / g): ").strip().lower())
        if gender:
            break
        print("\n  Please type 'boy' or 'girl' (or just 'b' or 'g').\n")
    while True:
        name = input(f"Player {n} name: ").strip()
        if name:
            return gender, name
        print("\n  The name can't be empty.\n")


# ---------- 5. structure ----------
def create_structure() -> None:
    """Creates the folders (the shared ones may be there from another run) and both lists."""
    for folder in paths.FOLDERS + SHARED_FOLDERS:
        if not os.path.isdir(folder):
            os.makedirs(folder)
            print("Created folder", rel(folder))
    print()
    lists.create_lists()


# ---------- init_run ----------
def run() -> None:
    section(1, "Base game")
    game = ask_game()
    print()
    romhack = ask_romhack()
    title = romhack or GAMES[game]["name"]
    run_name = ask_run_name(title)

    section(2, "Generations")
    generations = ask_generations(GAMES[game]["generation"])

    section(3, "Clauses")
    upper_cap = ask_upper_cap()
    print()
    tributes = ask_tributes()
    soul_overdrive = childhood_friend = False
    if tributes:
        print()
        soul_overdrive = ask_soul_overdrive()
    if soul_overdrive:
        print()
        childhood_friend = ask_childhood_friend()
    print()
    until_gym = ask_encounters_until_gym(romhack)

    section(4, "Players")
    players = []
    for n in (1, 2):
        if n > 1:
            print()
        gender, name = ask_player(n)
        players.append({"name": name, "gender": gender, "image": TRAINER_SPRITE.format(game=game, gender=gender)})

    # no questions from here on
    print("\n\nThat's all that's needed. The rest runs on its own: wait until it says Ready.")

    # before creating anything: if they're missing and can't be made, nothing is created
    static_data.restore_missing()
    locations, leader_levels = static.locations(game), static.leader_levels(game)

    paths.use(run_name)         # from here on, every path is the new run's
    section(5, "Folders and lists")
    create_structure()
    paths.activate(paths.RUN)

    section(6, "Gym leaders and locations")
    leaders = download_leaders(game)
    download_medals(game)
    print()
    lists.add_locations(paths.POKEMON_LIST, locations)      # the Location column of gym_list.xlsx starts empty
    lists.add_leaders([leader["name"] for leader in leaders])

    section(7, "Pokémon sprites")
    species = download_all_pokemon(GENERATIONS[generations])
    if species:
        print()
        lists.add_pokemon_choices([pokemon_name(s) for s in sorted(species)])
        regions = static.regional_forms(game, romhack)       # so that box draws them without downloading
        prefetch_sprites([form for s in species for form in static.form_names(s, regions)], "Female and regional forms")

    section(8, "Trainer sprites")
    download_trainers(game, players, paths.TRAINER_SPRITES)

    section(9, "Run config")
    run_config.save({
        "created": datetime.now().isoformat(timespec="seconds"),
        "game": game,
        "game_name": GAMES[game]["name"],
        "romhack_name": romhack,            # None = the base game as it is
        "generations": generations,
        "players": players,
        "rules": {"tributes": tributes, "soul_overdrive": soul_overdrive, "childhood_friend": childhood_friend,
                  "upper_cap": upper_cap, "encounters_until_gym": until_gym},
        "progress": {"level_cap": None,     # set by box mode, and by gym_finish to the next leader's
                     "custom_cap": False,   # the level cap was typed by the user in box mode, until the next gym
                     "started": None,       # the leader of the gym started by gym_start, until gym_finish
                     "overdrive": []},      # the nicknames that have had ^ (soul overdrive): never added again
        "leaders": [{"number": leader["number"], "name": leader["name"], "levels": leader_levels[leader["name"]],
                     **leader} for leader in leaders],
    })
    print(f"\n\nReady: {' / '.join(p['name'] for p in players)} - {title} "
          f"(up to {ordinal(generations)} gen, {GENERATIONS[generations]} Pokémon)")
