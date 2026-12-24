"""Pokémon sprites: downloaded from PokeAPI to shared_sprites/pokemon (shinies to shared_sprites/shiny), with their ids
cached in pokedex.json, and the greyscale sprites of dead Pokémon (shared_sprites/cemetery). Also whether two Pokémon
are of the same evolution line, for the soul overdrive clause, with the lines cached in evolutions.json.
Every run uses the same ones, and end_run keeps them.
Single downloads raise an exception saying why they failed; the batch functions report their
progress on one line and list the failures at the end, without stopping."""
from __future__ import annotations

import json
import os
import re
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import Callable, Iterable, Tuple

from PIL import Image

from ..core.files import save_whole
from ..core.log import log
from ..core.naming import slug
from ..core.pairs import split_gender, split_region
from ..core.progress import Progress
from ..core.settings import (
    CEMETERY_SPRITES,
    EVOLUTIONS,
    POKEAPI_POKEMON_URL,
    POKEAPI_SPECIES_LIST_URL,
    POKEAPI_SPECIES_URL,
    POKEDEX,
    POKEMON_FEMALE_SPRITE_URLS,
    POKEMON_SPRITE_URLS,
    POKEMON_SPRITES,
    POKEMON_THREADS,
    SHINY_SPRITES,
    STYLE,
    WINNER_SPRITE,
    WINNER_SPRITES,
)
from ..core.web import download_url, get_json
from ..imaging import check_image, gold_scale, greyscale

Job = Tuple[str, Callable[[], object]]      # (name shown, what downloads it)

_pokedex_lock = threading.Lock()


def _load_json(path: str) -> dict[str, int]:
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


def _save_json(path: str, data: dict[str, int]) -> None:
    def save(temporary: str) -> None:
        with open(temporary, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1)

    os.makedirs(os.path.dirname(path), exist_ok=True)
    save_whole(path, save)


def _load_pokedex() -> dict[str, int]:
    return _load_json(POKEDEX)


def _save_pokedex(pokedex: dict[str, int]) -> None:
    _save_json(POKEDEX, pokedex)


def _api_id(name: str) -> int:
    """The id of a name on PokeAPI: a Pokémon or form of /pokemon/, or else a species, whose id is the one of its
    default form (Aegislash is only aegislash-shield and aegislash-blade in /pokemon/)."""
    try:
        return get_json(POKEAPI_POKEMON_URL.format(name))["id"]
    except Exception as e:
        log.debug("%s isn't a Pokémon of PokeAPI, trying it as a species: %s", name, e)
        return get_json(POKEAPI_SPECIES_URL.format(name))["id"]


def _species_id(name: str) -> int:
    with _pokedex_lock:
        pid = _load_pokedex().get(name)
    return pid if pid is not None else _api_id(name)


def _female_id(species: str) -> int:
    """The female's own form (meowstic-female), or else the species: its female image is tried when downloading."""
    try:
        return _api_id(f"{species}-female")
    except Exception as e:
        log.debug("%s has no female form, so the species is used: %s", species, e)
        return _species_id(species)


def _regional_id(species: str, region: str) -> int:
    """The id of a species' form of that region: species-region on /pokemon/ (meowth-galar), or else the first of the
    species' forms starting with it (tauros-paldea-combat-breed)."""
    try:
        return get_json(POKEAPI_POKEMON_URL.format(f"{species}-{region}"))["id"]
    except Exception as e:
        log.debug("%s-%s isn't a Pokémon of PokeAPI, looking among the forms of the species: %s", species, region, e)
    forms = get_json(POKEAPI_SPECIES_URL.format(species)).get("varieties", [])
    for form in forms:
        if form["pokemon"]["name"].startswith(f"{species}-{region}-"):
            return int(re.search(r"/(\d+)/?$", form["pokemon"]["url"]).group(1))
    raise RuntimeError(f"{species} has no {region.capitalize()} form")


def is_female(base: str) -> bool:
    return split_gender(slug(base))[1] == "female"


def pokemon_id(base: str) -> int:
    """Pokédex (or form) id of a Pokémon name, from pokedex.json or else PokeAPI (then cached). With a gender mark:
    the female's own form if it has one (Meowstic-f), or else the species, whose id is the male's. With a regional mark
    (before the gender's): the form of that region (Meowth-g)."""
    key = slug(base)
    with _pokedex_lock:
        pid = _load_pokedex().get(key)
    if pid is None:
        species, gender = split_gender(key)
        species, region = split_region(species)
        try:
            if region:
                pid = _regional_id(species, region)
            else:
                pid = _female_id(species) if gender == "female" else _species_id(species)  # male: the species' own
        except Exception as e:
            raise RuntimeError(f"not found on PokeAPI as '{key}' ({e})") from e
        with _pokedex_lock:
            pokedex = _load_pokedex()
            pokedex[key] = pid
            _save_pokedex(pokedex)
    return pid


def sprite_path(base: str, shiny: bool = False) -> str:
    """Where the sprite of a Pokémon is saved. The male's is the species' (Pikachu-m = Pikachu)."""
    key = slug(base)
    species, gender = split_gender(key)
    if gender == "male":
        key = species
    if shiny:
        return os.path.join(SHINY_SPRITES, f"{key}_shiny.png")
    return os.path.join(POKEMON_SPRITES, f"{key}.png")


def download_pokemon_sprite(pid: int, dest: str, shiny: bool = False, female: bool = False) -> None:
    """Tries each source in POKEMON_SPRITE_URLS (HOME render first), after the female images if it's female. What isn't
    an image (an error page, or one made to fill the memory when opened) is removed, and the next source is tried."""
    for url in (POKEMON_FEMALE_SPRITE_URLS if female else []) + POKEMON_SPRITE_URLS:
        try:
            download_url(url.format(id=pid, shiny="shiny/" if shiny else ""), dest)
            check_image(dest)
            return
        except Exception as e:
            log.debug("Trying the next source of #%s: %s", pid, e)
            if os.path.exists(dest):
                os.remove(dest)
    raise RuntimeError(f"no {'shiny ' if shiny else ''}sprite found for #{pid}")


def _download_sprites(items: list[Job], label: str, already: int = 0) -> None:
    """items = [(shown name, job)] where job() downloads one sprite or raises. Runs them in parallel."""
    progress = Progress(label, already + len(items), done=already)

    def run(item: Job) -> None:
        name, job = item
        try:
            job()
            progress.success()
        except Exception as e:
            progress.fail(name, e)

    with ThreadPoolExecutor(POKEMON_THREADS) as pool:
        list(pool.map(run, items))
    progress.finish()


def download_all_pokemon(total: int) -> list[str]:
    """Downloads the sprites of Pokédex #1..total (the ones already there are kept) and
    writes their names and numbers to pokedex.json. Returns the names ([] if the Pokédex wasn't available)."""
    os.makedirs(POKEMON_SPRITES, exist_ok=True)
    try:
        species = get_json(POKEAPI_SPECIES_LIST_URL.format(total))["results"]
    except Exception as e:
        print(f"WARNING: couldn't get the Pokédex from PokeAPI ({e}). "
              "Sprites will be downloaded when they're first drawn.")
        return []
    with _pokedex_lock:
        pokedex = _load_pokedex()
        for s in species:
            pokedex[s["name"]] = int(re.search(r"/(\d+)/?$", s["url"]).group(1))
        _save_pokedex(pokedex)

    todo = [s["name"] for s in species if not os.path.exists(os.path.join(POKEMON_SPRITES, s["name"] + ".png"))]
    jobs = [(name.capitalize(), lambda name=name: download_pokemon_sprite(
             pokedex[name], os.path.join(POKEMON_SPRITES, name + ".png"))) for name in todo]
    _download_sprites(jobs, "Pokémon sprites", already=len(species) - len(todo))
    return [s["name"] for s in species]


def prefetch_sprites(names: Iterable[str], label: str = "Pokémon sprites") -> None:
    """Downloads the missing sprites of these list names ("*" at the end = shiny). Silent if none is missing."""
    missing = {}
    for name in names:
        base, shiny = name.rstrip("*"), name.endswith("*")
        if base and not os.path.exists(sprite_path(base, shiny)):
            missing[(slug(base), shiny)] = (base, shiny)
    if not missing:
        return
    for folder in (POKEMON_SPRITES, SHINY_SPRITES):
        os.makedirs(folder, exist_ok=True)
    jobs = [(base + (" (shiny)" if shiny else ""),
             lambda base=base, shiny=shiny: download_pokemon_sprite(pokemon_id(base), sprite_path(base, shiny), shiny,
                                                                    is_female(base)))
            for base, shiny in missing.values()]
    _download_sprites(jobs, label)


# ---------- evolution lines (soul overdrive clause) ----------
def _chain(species: str) -> int:
    """The evolution chain of a species on PokeAPI, from evolutions.json or else PokeAPI (then cached). A name that
    isn't a species (a form, e.g. rotom-wash) is looked up as a Pokémon first, for its species."""
    with _pokedex_lock:
        chains = _load_json(EVOLUTIONS)
    if species in chains:
        return chains[species]
    try:
        data = get_json(POKEAPI_SPECIES_URL.format(species))
    except Exception as e:
        log.debug("%s isn't a species of PokeAPI, looking for the species of the Pokémon: %s", species, e)
        data = get_json(POKEAPI_SPECIES_URL.format(get_json(POKEAPI_POKEMON_URL.format(species))["species"]["name"]))
    chain = int(re.search(r"/(\d+)/?$", data["evolution_chain"]["url"]).group(1))
    with _pokedex_lock:
        chains = _load_json(EVOLUTIONS)
        chains[species] = chain
        _save_json(EVOLUTIONS, chains)
    return chain


def _line_key(name: str) -> tuple[str, str | None]:
    """(species, region) of a list name: without the shiny and gender marks, 'Meowth-g*' -> ('meowth', 'galar')."""
    species, _ = split_gender(slug(name.rstrip("*")))
    return split_region(species)


def same_line(first: str, second: str) -> bool | None:
    """Whether two list names are the same Pokémon or of the same evolution line: Onix and Steelix are, Meowth-g and
    Meowth aren't (a regional form is another line). None if PokeAPI couldn't say (e.g. without internet)."""
    (species, region), (other, other_region) = _line_key(first), _line_key(second)
    if region != other_region:
        return False
    if species == other:
        return True
    try:
        return _chain(species) == _chain(other)
    except Exception as e:
        log.warning("Couldn't compare the evolution lines of %s and %s: %s", first, second, e)
        return None


def get_sprite(name: str) -> Image.Image | None:
    """Sprite of a Pokémon name from the list ("*" at the end = shiny), or None if it isn't there
    (download it first with prefetch_sprites)."""
    path = sprite_path(name.rstrip("*"), name.endswith("*"))
    return Image.open(path).convert("RGBA") if os.path.exists(path) else None


def _recoloured_sprite(name: str, path: str, effect: Callable[[Image.Image], Image.Image]) -> Image.Image | None:
    """get_sprite(name) with effect applied. It's made the first time and kept in path."""
    if not os.path.exists(path):
        sprite = get_sprite(name)
        if sprite is None:
            return None
        os.makedirs(os.path.dirname(path), exist_ok=True)
        save_whole(path, lambda temporary: effect(sprite).save(temporary, "PNG"))
    return Image.open(path).convert("RGBA")


def _file_name(name: str) -> str:
    return os.path.basename(sprite_path(name.rstrip("*"), name.endswith("*")))


def get_dead_sprite(name: str) -> Image.Image | None:
    """Greyscale version of get_sprite(name), kept in shared_sprites/cemetery."""
    return _recoloured_sprite(name, os.path.join(CEMETERY_SPRITES, _file_name(name)), greyscale)


def get_winner_sprite(name: str) -> Image.Image | None:
    """Golden version of get_sprite(name), kept in shared_sprites/winners."""
    file_name = WINNER_SPRITE.format(name=os.path.splitext(_file_name(name))[0])
    tones = [tuple(tone) for tone in STYLE["colors"]["gold_scale"]]
    return _recoloured_sprite(name, os.path.join(WINNER_SPRITES, file_name), lambda im: gold_scale(im, *tones))
