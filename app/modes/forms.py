"""Not a mode: the forms of the Pokémon, which box asks for before drawing. A Pokémon cell of pokemon_list.xlsx
whose species has a form of a region that the game has (regional_forms in games.json, all of them with a romhack)
and doesn't say which one is asked for it; one whose female looks different, without -f or -m, for the gender. The
answer is written in the cell (Meowth-g, Pikachu-f*), so it's asked once. The original regional form has no mark: it's
kept in progress.original_forms of run_config.json ([nickname, 1 or 2, species]), and not asked again for that
Pokémon of that pair. The species and their forms are in app/static/data/pokemon_forms.json."""
from __future__ import annotations

from ..core import static
from ..core.naming import slug
from ..core.pairs import MISSED, REGIONS, clean_nick, is_unknown, split_gender, split_region
from ..core.prompts import numbered, pick
from ..run import lists, run_config
from ..run.run_config import Config

REGION_NAMES = {"alola": "Alolan", "galar": "Galarian", "hisui": "Hisuian", "paldea": "Paldean"}
REGION_MARKS = {region: mark for mark, region in REGIONS.items()}
GENDER_ANSWERS = {"f": "f", "female": "f", "m": "m", "male": "m"}


def ask_region(name: str, whose: str, regions: list[str]) -> str | None:
    """The region of the form, or None for the original one (Enter)."""
    options = ["Original"] + [REGION_NAMES[region] for region in regions]
    print(f"\n{whose} is {name}. Which form?")
    print(numbered(options))
    while True:
        typed = input("Form (Enter = original): ").strip()
        found = pick(typed, options) if typed else options[0]
        if found:
            return None if found == options[0] else regions[options.index(found) - 1]
        print("\n  Please type the number or the name of the form.\n")


def ask_gender(name: str, whose: str) -> str:
    """'f' or 'm'."""
    print(f"\n{whose} is {name}, whose female looks different.")
    while True:
        typed = input("Female or male? (f/m): ").strip().lower()
        if typed in GENDER_ANSWERS:
            return GENDER_ANSWERS[typed]
        print("\n  Please type f (female) or m (male).\n")


def check(config: Config) -> None:
    """Asks the forms that the Pokémon cells don't say, and writes them in pokemon_list.xlsx."""
    forms = static.pokemon_forms()
    allowed = static.regional_forms(config["game"], config.get("romhack_name"))
    players = [player["name"] for player in config["players"]]
    progress = config["progress"]
    kept = [list(item) for item in progress.get("original_forms") or []]
    changes, before = {}, len(kept)
    for number, row in lists.pokemon_cells():
        nick = row[1]
        if nick == MISSED:
            continue
        for index in (0, 2):
            value = row[index]
            if is_unknown(value.rstrip("*")):
                continue
            base, star = value.rstrip("*"), value[len(value.rstrip("*")):]
            without_gender, gender = split_gender(slug(base))
            species, region = split_region(without_gender)
            whose = f"{players[index // 2]}'s Pokémon of {clean_nick(nick)}"
            stem, gender_mark = (base[:-2], base[-2:]) if gender else (base, "")
            regions = [r for r in forms["regions"].get(species, []) if r in allowed]
            region_mark = ""
            original = [clean_nick(nick), index // 2 + 1, species]
            if regions and not region and original not in kept:
                chosen = ask_region(stem, whose, regions)
                if chosen:
                    region, region_mark = chosen, f"-{REGION_MARKS[chosen]}"
                else:
                    kept.append(original)
            if not region and not gender and species in forms["gender"]:
                gender_mark = f"-{ask_gender(stem, whose)}"
            name = stem + region_mark + gender_mark + star
            if name != value:
                changes[(number, index)] = name
    if changes:
        lists.set_pokemon(changes)
        print(f"\nWritten in pokemon_list.xlsx: {', '.join(changes.values())}")
    if len(kept) != before:
        progress["original_forms"] = kept
        run_config.save(config)
