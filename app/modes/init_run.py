"""init_run mode: sets up a new run. It needs a clean project: cli.check_no_run asks for a reset otherwise.
The Python packages are checked before this module is imported (see cli.main). install_dependencies installs them.
First it asks everything, without creating or downloading anything:
1. game (its locations and leader levels are looked up in app/static/data, after the questions)
2. generations
3. rules: if the winners of a gym are banned from the other ones, and if the level cap is each
   leader's lowest or highest level
4. players
Then it does the rest without asking anything more, so the user can leave it running. If the files in
app/static/data are missing, it makes them again before anything else:
5. folders + pokemon_list.xlsx / gym_list.xlsx (existing lists are kept, with a warning)
6. gym leaders and their medals, Elite Four + champion, the game's locations in pokemon_list.xlsx and the leaders in
   gym_list.xlsx (only in the lists that are new)
7. every Pokémon sprite up to the chosen generation, and the drop-down lists with their names in
   pokemon_list.xlsx
8. player trainer sprites (always downloaded again)
9. run_config.json with everything chosen and generated (always written last)"""
import os
from datetime import datetime

from ..core import static
from ..core.files import rel
from ..core.naming import game_key, ordinal, pokemon_name
from ..core.prompts import ask_yes_no, in_columns
from ..core.settings import FOLDERS, GAMES, GENERATIONS, GYM_LIST, POKEMON_LIST, TRAINER_SPRITE, TRAINER_SPRITES
from ..downloads.leaders import download_leaders
from ..downloads.medals import download_medals
from ..downloads.pokemon import download_all_pokemon
from ..downloads import static_data
from ..downloads.trainers import download_trainers
from ..run import lists, run_config


def section(number, title):
    """Title of a step, with space around it."""
    print(f"\n\n== {number}. {title} ==\n")


# ---------- 1. game ----------
def ask_game():
    names = in_columns([f"- {g['name']}" for g in GAMES.values()])
    print(f"Supported games:\n\n{names}\n")
    while True:
        typed = input("Which Pokémon game will be played? (e.g. Emerald): ").strip()
        key = game_key(typed)
        if key in GAMES:
            return key
        print(f"\n  '{typed}' isn't one of the supported games. Choose one from the list above.\n")


# ---------- 2. generations ----------
def ask_generations(default):
    """Up to which generation the run includes. Enter keeps the default: the
    generation of the Pokémon that can be caught in the game (remakes: the original game's)."""
    print("Which generations does the run include?\n")
    for gen, total in GENERATIONS.items():
        print(f"    {gen} - {ordinal(gen)} gen ({total})")
    print()
    while True:
        typed = input(f"Select a number from {min(GENERATIONS)} to {max(GENERATIONS)} "
                      f"(Enter = {default}, the Pokémon in this game): ").strip()
        if not typed:
            return default
        if typed.isdigit() and int(typed) in GENERATIONS:
            return int(typed)
        print("\n  That isn't one of the options.\n")


# ---------- 3. rules ----------
def ask_winners_banned():
    print("If winners are banned, a pair used against a gym leader can't be used against another one.\n")
    return ask_yes_no("Ban the winners of each gym during the run? (yes / no, Enter = no): ", default=False)


CAPS = {"max": True, "+": True, "min": False, "-": False}


def ask_upper_cap():
    """True = the level cap is the highest level among the next leader's Pokémon, False = the lowest."""
    print("The level cap comes from the next leader's Pokémon: their lowest level (min) or their highest (max).\n")
    while True:
        typed = input("Level cap (min / max, or - / +, Enter = max): ").strip().lower()
        if not typed:
            return True
        if typed in CAPS:
            return CAPS[typed]
        print("\n  Please type 'min' or 'max' (or just '-' or '+').\n")


# ---------- 4. players ----------
GENDERS = {"boy": "boy", "b": "boy", "girl": "girl", "g": "girl"}


def ask_player(n):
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
def create_structure():
    """Creates the missing folders and lists. Returns the lists created now."""
    for folder in FOLDERS:
        if not os.path.isdir(folder):
            os.makedirs(folder)
            print("Created folder", rel(folder))
    print()
    return lists.create_lists()


# ---------- 6. locations ----------
def fill_locations(names, new_lists):
    """Adds the game's locations to pokemon_list.xlsx if it was created in this init_run (an existing list
    is left alone). The Location column of gym_list.xlsx always starts empty."""
    if POKEMON_LIST in new_lists:
        lists.add_locations(POKEMON_LIST, names)
    else:
        print(f"{rel(POKEMON_LIST)} isn't new, so no locations were added.")


# ---------- init_run ----------
def run():
    section(1, "Game")
    game = ask_game()

    section(2, "Generations")
    generations = ask_generations(GAMES[game]["generation"])

    section(3, "Rules")
    winners_banned = ask_winners_banned()
    print()
    upper_cap = ask_upper_cap()

    section(4, "Players")
    players = []
    for n in (1, 2):
        if n > 1:
            print()
        gender, name = ask_player(n)
        players.append({"name": name, "gender": gender, "image": TRAINER_SPRITE.format(game=game, gender=gender)})

    # no questions from here on
    print("\n\nThat's all that's needed. The rest runs on its own: wait until it says Ready.")

    # before creating anything: if they're missing and can't be made, the project stays clean
    static_data.restore_missing()
    locations, leader_levels = static.locations(game), static.leader_levels(game)

    section(5, "Folders and lists")
    new_lists = create_structure()

    section(6, "Gym leaders and locations")
    leaders = download_leaders(game)
    download_medals(game)
    print()
    fill_locations(locations, new_lists)
    if GYM_LIST in new_lists:
        lists.add_leaders([leader["name"] for leader in leaders])

    section(7, "Pokémon sprites")
    species = download_all_pokemon(GENERATIONS[generations])
    if species and POKEMON_LIST in new_lists:
        print()
        lists.add_pokemon_choices([pokemon_name(s) for s in sorted(species)])

    section(8, "Trainer sprites")
    download_trainers(game, players, TRAINER_SPRITES)

    section(9, "Run config")
    run_config.save({
        "created": datetime.now().isoformat(timespec="seconds"),
        "game": game,
        "game_name": GAMES[game]["name"],
        "generations": generations,
        "players": players,
        "rules": {"winners_banned": winners_banned, "upper_cap": upper_cap},
        "progress": {"level_cap": None,     # set by box mode
                     "winners": []},        # nicknames in gym_list.xlsx, kept up to date by gym mode
        "leaders": [{"number": leader["number"], "name": leader["name"], "levels": leader_levels[leader["name"]],
                     **leader} for leader in leaders],
    })
    print(f"\n\nReady: {' / '.join(p['name'] for p in players)} - {GAMES[game]['name']} "
          f"(up to {ordinal(generations)} gen, {GENERATIONS[generations]} Pokémon)")
