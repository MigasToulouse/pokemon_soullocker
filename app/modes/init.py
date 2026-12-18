"""Init mode: sets up a new run. It needs a clean project: cli.check_no_run asks for a reset otherwise.
The Python dependencies are checked and installed before this module is imported (see cli.main).
First it asks everything, without creating or downloading anything:
1. game
2. generations
3. players
Then it does the rest without asking anything more, so the user can leave it running:
4. folders + pokemon_list.xlsx / gym_list.xlsx (existing lists are kept, with a warning)
5. gym leaders, Elite Four + champion, and the game's locations in pokemon_list.xlsx if it's new
6. every Pokémon sprite up to the chosen generation
7. player trainer sprites (always downloaded again)
8. run_config.json with everything chosen and generated (always written last)"""
import os
from datetime import datetime

from ..core.files import rel
from ..core.naming import game_key, ordinal
from ..core.settings import FOLDERS, GAMES, GENERATIONS, GYM_LIST, POKEMON_LIST, TRAINER_SPRITE, TRAINER_SPRITES
from ..downloads.leaders import download_leaders
from ..downloads.locations import POKEAPI, fetch_locations
from ..downloads.pokemon import download_all_pokemon
from ..downloads.showdown import download_trainers
from ..run import lists, run_config


def section(number, title):
    """Title of a step, with space around it."""
    print(f"\n\n== {number}. {title} ==\n")


# ---------- 1. game ----------
def game_columns(names, rows=10):
    """Lay the names out top to bottom in columns of `rows` names each."""
    width = max(len(n) for n in names) + 4
    lines = []
    for r in range(min(rows, len(names))):
        cells = [f"- {n}" for n in names[r::rows]]
        lines.append("    " + "".join(c.ljust(width) for c in cells).rstrip())
    return "\n".join(lines)


def ask_game():
    names = game_columns([g["name"] for g in GAMES.values()])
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


# ---------- 3. players ----------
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


# ---------- 4. structure ----------
def create_structure():
    """Creates the missing folders and lists. Returns the lists created now."""
    for folder in FOLDERS:
        if not os.path.isdir(folder):
            os.makedirs(folder)
            print("Created folder", rel(folder))
    print()
    return lists.create_lists()


# ---------- 5. locations ----------
def fill_locations(game, new_lists):
    """Adds the game's locations to pokemon_list.xlsx if it was created in this init (an existing list
    is left alone). The Location column of gym_list.xlsx always starts empty."""
    if POKEMON_LIST not in new_lists:
        print(f"{rel(POKEMON_LIST)} isn't new, so no locations were added.")
        return
    names, source = fetch_locations(game)
    if not names:
        print("WARNING: couldn't get the game's locations. Fill in the Location column yourself.")
        return
    if source == POKEAPI:
        print("WARNING: the Nuzlocke Tracker data wasn't available, so the locations come from PokeAPI. "
              "They aren't in play order and may include places where no Pokémon can be obtained.")
    lists.add_locations(POKEMON_LIST, names)
    return source


# ---------- init ----------
def run():
    section(1, "Game")
    game = ask_game()

    section(2, "Generations")
    generations = ask_generations(GAMES[game]["generation"])

    section(3, "Players")
    players = []
    for n in (1, 2):
        if n > 1:
            print()
        gender, name = ask_player(n)
        players.append({"name": name, "gender": gender, "image": TRAINER_SPRITE.format(game=game, gender=gender)})

    # no questions from here on
    print("\n\nThat's all that's needed. The rest runs on its own: wait until it says Ready.")

    section(4, "Folders and lists")
    new_lists = create_structure()

    section(5, "Gym leaders and locations")
    leaders, elite_four = download_leaders(game)
    print()
    locations_source = fill_locations(game, new_lists)

    section(6, "Pokémon sprites")
    download_all_pokemon(GENERATIONS[generations])

    section(7, "Trainer sprites")
    download_trainers(game, players, TRAINER_SPRITES)

    section(8, "Run config")
    run_config.save({
        "created": datetime.now().isoformat(timespec="seconds"),
        "game": game,
        "game_name": GAMES[game]["name"],
        "generations": generations,
        "total_pokemon": GENERATIONS[generations],
        "players": players,
        "leaders": leaders,
        "elite_four": elite_four,
        "lists": {"pokemon_list": rel(POKEMON_LIST), "gym_list": rel(GYM_LIST),
                  "created_now": [rel(p) for p in new_lists], "locations_source": locations_source},
    })
    print(f"\n\nReady: {' / '.join(p['name'] for p in players)} - {GAMES[game]['name']} "
          f"(up to {ordinal(generations)} gen, {GENERATIONS[generations]} Pokémon)")
