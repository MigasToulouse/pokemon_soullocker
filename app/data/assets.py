"""Images under resources/: Pokémon sprites, trainers, gym leaders, the Elite Four and static icons.
Single downloads raise an exception saying why they failed; the batch functions report their
progress on one line and list the failures at the end, without stopping."""
import json
import os
import re
import threading
from concurrent.futures import ThreadPoolExecutor

from PIL import Image

from ..imaging import compose_row, remove_background, trim
from ..naming import leader_slugs, safe_filename, slug
from ..progress import Progress
from ..settings import (ELITE_FOUR_SPRITE, GAMES, LEADER_SPRITE, LEADER_SPRITES, POKEAPI_POKEMON_URL,
                        POKEAPI_SPECIES_LIST_URL, POKEDEX, POKEMON_SPRITE_URLS, POKEMON_SPRITES, POKEMON_THREADS,
                        ROOT, SHOWDOWN_TRAINER_INDEX, SHOWDOWN_TRAINER_URL, STATIC, STATIC_URLS, STYLE, UNOWN_IMG)
from .web import download_url, get_json, get_text


def rel(path):
    return os.path.relpath(path, ROOT)


# ---------- Pokémon sprites (sprites/pokemon/<slug>[_shiny].png) ----------
_pokedex_lock = threading.Lock()


def _load_pokedex():
    if os.path.exists(POKEDEX):
        with open(POKEDEX, encoding="utf-8") as f:
            return json.load(f)
    return {}


def _save_pokedex(pokedex):
    with open(POKEDEX, "w", encoding="utf-8") as f:
        json.dump(pokedex, f, indent=1)


def pokemon_id(base):
    """Pokédex (or form) id of a Pokémon name, from pokedex.json or else PokeAPI (then cached)."""
    key = slug(base)
    with _pokedex_lock:
        pid = _load_pokedex().get(key)
    if pid is None:
        try:
            pid = get_json(POKEAPI_POKEMON_URL.format(key))["id"]
        except Exception as e:
            raise RuntimeError(f"not found on PokeAPI as '{key}' ({e})")
        with _pokedex_lock:
            pokedex = _load_pokedex()
            pokedex[key] = pid
            _save_pokedex(pokedex)
    return pid


def sprite_path(base, shiny=False):
    return os.path.join(POKEMON_SPRITES, f"{slug(base)}{'_shiny' if shiny else ''}.png")


def download_pokemon_sprite(pid, dest, shiny=False):
    """Tries each source in POKEMON_SPRITE_URLS (HOME render first)."""
    for url in POKEMON_SPRITE_URLS:
        try:
            download_url(url.format(id=pid, shiny="shiny/" if shiny else ""), dest)
            return
        except Exception:
            if os.path.exists(dest):
                os.remove(dest)
    raise RuntimeError(f"no {'shiny ' if shiny else ''}sprite found for #{pid}")


def _download_sprites(items, label, already=0):
    """items = [(shown name, job)] where job() downloads one sprite or raises. Runs them in parallel."""
    progress = Progress(label, already + len(items), done=already)

    def run(item):
        name, job = item
        try:
            job()
            progress.success()
        except Exception as e:
            progress.fail(name, e)

    with ThreadPoolExecutor(POKEMON_THREADS) as pool:
        list(pool.map(run, items))
    progress.finish()


def download_all_pokemon(total):
    """Downloads the sprites of Pokédex #1..total (the ones already there are kept) and
    writes their names and numbers to pokedex.json."""
    os.makedirs(POKEMON_SPRITES, exist_ok=True)
    try:
        species = get_json(POKEAPI_SPECIES_LIST_URL.format(total))["results"]
    except Exception as e:
        print(f"WARNING: couldn't get the Pokédex from PokeAPI ({e}). "
              "Sprites will be downloaded when they're first drawn.")
        return
    with _pokedex_lock:
        pokedex = _load_pokedex()
        for s in species:
            pokedex[s["name"]] = int(re.search(r"/(\d+)/?$", s["url"]).group(1))
        _save_pokedex(pokedex)

    todo = [s["name"] for s in species if not os.path.exists(os.path.join(POKEMON_SPRITES, s["name"] + ".png"))]
    jobs = [(name.capitalize(), lambda name=name: download_pokemon_sprite(
             pokedex[name], os.path.join(POKEMON_SPRITES, name + ".png"))) for name in todo]
    _download_sprites(jobs, "Pokémon sprites", already=len(species) - len(todo))


def prefetch_sprites(names):
    """Downloads the missing sprites of these list names ("*" at the end = shiny). Silent if none is missing."""
    missing = {}
    for name in names:
        base, shiny = name.rstrip("*"), name.endswith("*")
        if base and base != "Unown" and not os.path.exists(sprite_path(base, shiny)):
            missing[(slug(base), shiny)] = (base, shiny)
    if not missing:
        return
    os.makedirs(POKEMON_SPRITES, exist_ok=True)
    jobs = [(base + (" (shiny)" if shiny else ""),
             lambda base=base, shiny=shiny: download_pokemon_sprite(pokemon_id(base), sprite_path(base, shiny), shiny))
            for base, shiny in missing.values()]
    _download_sprites(jobs, "Pokémon sprites")


def get_sprite(name):
    """Sprite of a Pokémon name from the list ("*" at the end = shiny), or None if it isn't there
    (download it first with prefetch_sprites)."""
    base = name.rstrip("*")
    if base == "Unown":                                  # always the "!" form
        path = static_image(UNOWN_IMG)
        return remove_background(Image.open(path)) if path else None
    path = sprite_path(base, name.endswith("*"))
    return Image.open(path).convert("RGBA") if os.path.exists(path) else None


# ---------- static images (resources/static) ----------
def download_static(filename):
    """Downloads one of STATIC_URLS, removes its background and saves it as PNG."""
    os.makedirs(STATIC, exist_ok=True)
    dest = os.path.join(STATIC, filename)
    tmp = dest + ".download"
    errors = []
    for url in STATIC_URLS.get(filename, []):
        try:
            download_url(url, tmp)
            trim(remove_background(Image.open(tmp))).save(dest, "PNG")
            return
        except Exception as e:
            errors.append(str(e))
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
    raise RuntimeError("; ".join(errors) or "no download source in config.json")


def download_static_images():
    """Downloads the static images that are missing (existing ones are kept)."""
    missing = [f for f in STATIC_URLS if not os.path.exists(os.path.join(STATIC, f))]
    progress = Progress("Static images", len(STATIC_URLS), done=len(STATIC_URLS) - len(missing))
    for filename in missing:
        try:
            download_static(filename)
            progress.success()
        except Exception as e:
            progress.fail(filename, e)
    progress.finish(hint=f"Save your own images with those names in {rel(STATIC)}.")


def static_image(filename):
    """Path of a static image, downloading it first if it's missing (None if unavailable)."""
    path = os.path.join(STATIC, filename)
    if not os.path.exists(path) and filename in STATIC_URLS:
        try:
            download_static(filename)
        except Exception as e:
            print(f"WARNING: couldn't download {filename}: {e}")
    return path if os.path.exists(path) else None


# ---------- Showdown trainer sprites (players and leaders) ----------
_showdown_index = None


def showdown_index():
    """Names of every trainer sprite on Pokémon Showdown (empty set if the index can't be read)."""
    global _showdown_index
    if _showdown_index is None:
        try:
            _showdown_index = set(re.findall(r'href="([^"/]+)\.png"', get_text(SHOWDOWN_TRAINER_INDEX)))
        except Exception as e:
            print(f"WARNING: couldn't read the Showdown sprite index ({e}); guessing the sprite names instead.")
            _showdown_index = set()
    return _showdown_index


def showdown_candidates(name, tags):
    """Sprite names to try for a trainer, best first: the game's version tags, the plain name,
    then any other version of that trainer listed on Showdown."""
    slugs = leader_slugs(name)
    candidates = [f"{s}-{t}" for s in slugs for t in tags] + slugs
    index = showdown_index()
    if index:
        candidates = [c for c in candidates if c in index] + \
                     sorted(c for s in slugs for c in index if c.startswith(s + "-"))
    return list(dict.fromkeys(candidates))


def download_showdown(name, tags, dest):
    """Downloads the best Showdown sprite of a trainer to dest."""
    for c in showdown_candidates(name, tags):
        try:
            download_url(SHOWDOWN_TRAINER_URL.format(c), dest)
            Image.open(dest).verify()
            return
        except Exception:
            if os.path.exists(dest):
                os.remove(dest)
    raise RuntimeError("no sprite found on Pokémon Showdown")


def download_trainers(game, players, folder):
    """Downloads each player's trainer sprite into folder (each image once), replacing any previous one."""
    g = GAMES[game]
    images = {p["image"]: p["gender"] for p in players}
    progress = Progress("Trainer sprites", len(images))
    for image, gender in images.items():
        character = g["boy"] if gender == "boy" else g["girl"]
        try:
            download_showdown(character, g["trainer_tags"], os.path.join(folder, image))
            progress.success()
        except Exception as e:
            progress.fail(f"{image} ({character})", e)
    progress.finish(hint=f"Save your own images with those names in {rel(folder)}.")


# ---------- gym leaders and Elite Four (sprites/leaders) ----------
def leader_path(number, name):
    return os.path.join(LEADER_SPRITES, LEADER_SPRITE.format(number=number, name=safe_filename(name).lower()))


def elite_four_path():
    return os.path.join(LEADER_SPRITES, ELITE_FOUR_SPRITE)


def gym_entries(game):
    """[(number, name, [sprite names])] of the game's gyms, in order."""
    entries = []
    for number, gym in enumerate(GAMES[game]["gyms"], 1):
        if isinstance(gym, dict):
            entries.append((number, gym["name"], gym["sprites"]))
        else:
            entries.append((number, gym, [gym]))
    return entries


def _download_group(names, tags, dest, label, progress):
    """Downloads several trainers and saves them side by side in one image (e.g. the Elite Four +
    champion). Missing trainers are reported to progress and left out of the image."""
    images = []
    for n in names:
        tmp = dest + f".{slug(n)}.download"
        try:
            download_showdown(n, tags, tmp)
            images.append(remove_background(Image.open(tmp)))
            progress.success()
        except Exception as e:
            progress.fail(f"{label}: {n}", e)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
    if images:
        compose_row(images, STYLE["elite_four_height"]).save(dest, "PNG")


def download_leaders(game):
    """Downloads every gym leader (gym<n>_<name>.png) and composes the Elite Four + champion
    (elite_four.png). Returns what was saved, for run_config.json."""
    os.makedirs(LEADER_SPRITES, exist_ok=True)
    g = GAMES[game]
    tags = g["trainer_tags"]
    entries = gym_entries(game)
    members = g["elite_four"] + [g["champion"]]
    progress = Progress("Gym leaders and Elite Four", sum(len(s) for _, _, s in entries) + len(members))
    leaders = []
    for number, name, sprites in entries:
        dest = leader_path(number, name)
        if len(sprites) == 1:
            try:
                download_showdown(sprites[0], tags, dest)
                progress.success()
            except Exception as e:
                progress.fail(f"gym {number}: {name}", e)
        else:
            _download_group(sprites, tags, dest, f"gym {number}", progress)
        leaders.append({"number": number, "name": name, "image": os.path.basename(dest)})
    _download_group(members, tags, elite_four_path(), "Elite Four", progress)
    progress.finish(hint=f"Save your own images in {rel(LEADER_SPRITES)} as "
                         f"{LEADER_SPRITE.format(number='<n>', name='<name>')} or {ELITE_FOUR_SPRITE}.")
    elite_four = {"members": g["elite_four"], "champion": g["champion"], "image": ELITE_FOUR_SPRITE}
    return leaders, elite_four


def get_leader_image(number, name, run):
    """The leader image of a gym: sprites/leaders/gym<number>_<name>.png, else the image init saved
    for that gym number (run = run_config), or elite_four.png when the name is "Elite Four".
    If none exists it's downloaded by name. White backgrounds are removed."""
    os.makedirs(LEADER_SPRITES, exist_ok=True)
    if slug(name).replace("-", "") in ("elitefour", "elite4", "league"):
        paths = [elite_four_path()]
    else:
        paths = [leader_path(number, name)] + [os.path.join(LEADER_SPRITES, l["image"])
                                               for l in run.get("leaders", []) if l["number"] == number]
    for path in paths:
        if os.path.exists(path):
            return remove_background(Image.open(path))
    dest = leader_path(number, name)
    try:
        download_showdown(name, GAMES[run["game"]]["trainer_tags"], dest)
        return remove_background(Image.open(dest))
    except Exception as e:
        print(f"WARNING: couldn't download an image for {name} ({e}). Save one as {rel(dest)} and run again.")
        return None
