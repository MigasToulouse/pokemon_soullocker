#!/usr/bin/env python3
"""
Builds the Soullocke table:  Pokémon 1 | Nickname | Pokémon 2 | Location
Run "python soullocke.py init" first: it creates everything below and box/gym need it.

Folder layout (created by init):
    soullocke.py
    resources/
        config.json        <- game and players chosen in init
        pokemon_list.xlsx  <- the Pokémon list (see below)
        static_im/         <- <game>_trainer_boy.png / <game>_trainer_girl.png, pokeball.png,
                              pokemon_center.png, tombstone.png, unown_exclamation.png,
                              hierba.png (optional background tile)
        sprites/           <- Pokémon sprites (downloaded automatically)
        leaders/           <- gym leader images (downloaded automatically)
    Gyms/                  <- gym images are saved here
    box.png                <- box image

pokemon_list.xlsx: first sheet, first row = headers, then one Pokémon pair per row with
the columns  Pokemon 1 | Nickname | Pokemon 2 | Location   ("*" after a name = shiny).
A nickname ending in "+" (e.g. "Kaladink+") means the pair is dead: both Pokémon are drawn as a
tombstone and the nickname is shown in blood red without the "+". In gym mode, type nicknames without the "+".
A nickname of exactly "MISSED" (in capitals) is a missed encounter: shown in grey, with Unown "!"
in both Pokémon cells. MISSED rows can't be picked in gym mode.

Usage:
    pip install pillow openpyxl
    pip install "rembg[cpu]"      (optional, recommended: much better background removal)
    python soullocke.py            -> asks which mode to use
    python soullocke.py init       -> asks the game and both players, downloads their trainers
    python soullocke.py box        -> every row in ROWS
    python soullocke.py gym        -> asks for 6 nicknames and the gym leader

Modes:
    init -> creates the folders (resources/, resources/static_im, resources/sprites,
            resources/leaders, Gyms/) and resources/pokemon_list.xlsx with only the headers,
            if they don't exist yet. Then asks which game will be played and, for each player, the gender (boy / girl) and
            name. Downloads that game's main character for each gender (transparent background,
            from Pokémon Showdown) into resources/static_im as "<game>_trainer_<gender>.png",
            and saves the choices in resources/config.json, used by box and gym.
            init must be run first: box and gym stop with a message until it has been run.
            Every location of the game is added to pokemon_list.xlsx (one row each, in play order,
            with the Pokémon and nickname empty), from the Nuzlocke Tracker data
            (github.com/domtronn/nuzlocke.data) or, if that fails, from PokeAPI. Locations already
            in the list are not repeated. Rows without a nickname aren't drawn; in a row with a
            nickname, an empty Pokémon cell is drawn as Unown "!".
            It also downloads the Poké Ball, the Pokémon Center, the tombstone and Unown "!" (Pokémon HOME)
            into resources/static_im, removing their backgrounds.
            An image that already exists is kept, so you can replace it with your own.
    box  -> renders every Pokémon in ROWS, saved as "box.png".
    gym  -> asks for 6 nicknames separated by ", " and the gym leader as "<number> <name>"
            (e.g. "5 Norman"). Renders those 6 rows in the order given, followed by a VS banner
            with the leader's image, saved as "Gyms/gym<number>_<name>.png" (e.g. "Gyms/gym5_Norman.png").
            The leader image is downloaded (transparent background) from Pokémon Showdown into
            resources/leaders the first time. To use your own image, save it as
            resources/leaders/<name>.png (e.g. resources/leaders/norman.png);
            white backgrounds are removed automatically.

To add a Pokémon, just add a row to pokemon_list.xlsx: its Pokédex number and sprite are looked up
automatically on PokeAPI by name (Pokémon HOME render) and cached in resources/sprites the first time.
If a sprite can't be downloaded, an empty slot with the name is drawn instead.
Option: --no-download  -> doesn't try to download anything (useful to preview the layout).
"""
import os, sys, json, time, unicodedata, urllib.request
from collections import deque
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
RESOURCES = os.path.join(HERE, "resources")
STATIC_IM = os.path.join(RESOURCES, "static_im")
SPRITES = os.path.join(RESOURCES, "sprites")
GYMS = os.path.join(HERE, "Gyms")
POKEMON_LIST = "pokemon_list.xlsx"
API = "https://pokeapi.co/api/v2/pokemon/{}"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) soullocke/1.0"}

CONFIG = os.path.join(RESOURCES, "config.json")
TRAINER_URLS = [      # tried in order: {name} = character, {tag} = game version tag
    "https://play.pokemonshowdown.com/sprites/trainers/{name}-{tag}.png",
    "https://play.pokemonshowdown.com/sprites/trainers/{name}.png",
]
# game -> (boy character, girl character, version tags tried in order)
GAMES = {
    "red": ("red", "leaf", ["gen1", "gen1rb", "gen3"]),
    "blue": ("red", "leaf", ["gen1", "gen1rb", "gen3"]),
    "yellow": ("red", "leaf", ["gen1", "gen1rb", "gen3"]),
    "gold": ("ethan", "kris", ["gen2", "gen4"]),
    "silver": ("ethan", "kris", ["gen2", "gen4"]),
    "crystal": ("ethan", "kris", ["gen2", "gen4"]),
    "ruby": ("brendan", "may", ["gen3rs", "gen3"]),
    "sapphire": ("brendan", "may", ["gen3rs", "gen3"]),
    "emerald": ("brendan", "may", ["gen3", "gen3rs"]),
    "firered": ("red", "leaf", ["gen3"]),
    "leafgreen": ("red", "leaf", ["gen3"]),
    "diamond": ("lucas", "dawn", ["gen4dp", "gen4"]),
    "pearl": ("lucas", "dawn", ["gen4dp", "gen4"]),
    "platinum": ("lucas", "dawn", ["gen4pt", "gen4"]),
    "heartgold": ("ethan", "lyra", ["gen4", "gen4hgss"]),
    "soulsilver": ("ethan", "lyra", ["gen4", "gen4hgss"]),
    "black": ("hilbert", "hilda", ["gen5", "gen5bw"]),
    "white": ("hilbert", "hilda", ["gen5", "gen5bw"]),
    "black2": ("nate", "rosa", ["gen5", "gen5b2w2"]),
    "white2": ("nate", "rosa", ["gen5", "gen5b2w2"]),
    "x": ("calem", "serena", ["gen6", "gen6xy"]),
    "y": ("calem", "serena", ["gen6", "gen6xy"]),
    "omegaruby": ("brendan", "may", ["gen6", "gen6oras"]),
    "alphasapphire": ("brendan", "may", ["gen6", "gen6oras"]),
    "sun": ("elio", "selene", ["gen7", "gen7sm"]),
    "moon": ("elio", "selene", ["gen7", "gen7sm"]),
    "ultrasun": ("elio", "selene", ["gen7", "gen7usum"]),
    "ultramoon": ("elio", "selene", ["gen7", "gen7usum"]),
    "sword": ("victor", "gloria", ["gen8", "masters"]),
    "shield": ("victor", "gloria", ["gen8", "masters"]),
    "brilliantdiamond": ("lucas", "dawn", ["gen8bdsp", "gen4dp", "gen4"]),
    "shiningpearl": ("lucas", "dawn", ["gen8bdsp", "gen4dp", "gen4"]),
    "scarlet": ("florian", "juliana", ["gen9", "masters"]),
    "violet": ("florian", "juliana", ["gen9", "masters"]),
}

# Locations for the Excel list (filled in by "init"):
# 1st choice: route lists in play order from the Nuzlocke Tracker data (github.com/domtronn/nuzlocke.data)
ROUTES_URL = "https://raw.githubusercontent.com/domtronn/nuzlocke.data/main/routes/{}.txt"
ROUTE_FILES = {
    "red": "red", "blue": "blue", "yellow": "yel", "gold": "gold", "silver": "silv", "crystal": "crys",
    "ruby": "ruby", "sapphire": "saph", "emerald": "em", "firered": "fr", "leafgreen": "lg",
    "diamond": "d", "pearl": "p", "platinum": "pt", "heartgold": "hg", "soulsilver": "ss",
    "black": "bl", "white": "wh", "black2": "bl2", "white2": "wh2", "x": "x", "y": "y",
    "omegaruby": "or", "alphasapphire": "as", "sun": "sun", "moon": "moon",
    "ultrasun": "usun", "ultramoon": "umoon", "sword": "sw", "shield": "sh",
    "brilliantdiamond": "bd", "shiningpearl": "sp", "scarlet": "sc", "violet": "vi",
}
# 2nd choice (fallback): every location of the game's region(s) on PokeAPI (not in play order)
POKEAPI_VERSIONS = {"black2": "black-2", "white2": "white-2", "omegaruby": "omega-ruby",
                    "alphasapphire": "alpha-sapphire", "ultrasun": "ultra-sun", "ultramoon": "ultra-moon",
                    "brilliantdiamond": "brilliant-diamond", "shiningpearl": "shining-pearl"}
UNOWN_IMG = "unown_exclamation.png"
TOMBSTONE_IMG = "tombstone.png"        # drawn instead of both Pokémon when the pair is dead
POKEBALL_IMG = "pokeball.png"          # downloaded automatically (see STATIC_URLS)
CENTER_IMG = "pokemon_center.png"      # downloaded automatically (see STATIC_URLS)
GRASS_IMG = "hierba.png"               # optional: if present, used as the background tile
# Static images downloaded automatically (by init, or the first time they're needed).
# Their background is removed and they're saved as PNG in resources/static_im.
STATIC_URLS = {
    POKEBALL_IMG: ["https://e7.pngegg.com/pngimages/282/195/png-clipart-pokemon-pokeball-illustration-sphere-pokeball-games-pokemon.png"],
    CENTER_IMG: ["https://i.pinimg.com/originals/e7/d3/aa/e7d3aa7b576ec0234bd353ccacd58507.png"],
    TOMBSTONE_IMG: ["https://i.etsystatic.com/6574567/r/il/45fc20/7060887406/il_1588xN.7060887406_mrje.jpg"],
    UNOWN_IMG: [   # Unown "!" form, Pokémon HOME render (fallback: game sprite of that form)
        "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/other/home/201-exclamation.png",
        "https://raw.githubusercontent.com/PokeAPI/sprites/master/sprites/pokemon/201-exclamation.png",
    ],
}

OUTPUT_BOX = "box.png"
OUTPUT_GYM = os.path.join("Gyms", "gym{number}_{name}.png")
GYM_SIZE = 6
LEADERS = os.path.join(RESOURCES, "leaders")
LEADER_URLS = [   # tried in order until one works ({} = leader name in lowercase, no spaces/symbols)
    "https://play.pokemonshowdown.com/sprites/trainers/{}-gen3.png",
    "https://play.pokemonshowdown.com/sprites/trainers/{}.png",
    "https://play.pokemonshowdown.com/sprites/trainers/{}-gen3rs.png",
]
VS_H = 520             # height of the VS banner (gym mode)


def load_rows():
    """Reads the Pokémon list from pokemon_list.xlsx: (Pokémon 1, Nickname, Pokémon 2, Location).
    First row = headers. Rows without a nickname are skipped. "*" after a Pokémon name = shiny.
    In a row with a nickname, an empty Pokémon cell is drawn as Unown "!"."""
    try:
        import openpyxl
    except ImportError:
        sys.exit("openpyxl is needed to read the Excel file. Install it with:  pip install openpyxl")
    path = os.path.join(RESOURCES, POKEMON_LIST)
    if not os.path.exists(path):
        sys.exit(f"Can't find resources/{POKEMON_LIST}. Put the Pokémon list there.")
    try:
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    except PermissionError:
        sys.exit(f"Can't open {POKEMON_LIST}. Close it in Excel and try again.")
    ws = wb.worksheets[0]
    rows, pending = [], 0
    for values in ws.iter_rows(min_row=2, max_col=4, values_only=True):
        cells = ["" if v is None else str(v).strip() for v in values]
        cells += [""] * (4 - len(cells))
        if not any(cells):
            continue
        if not cells[1]:          # e.g. a location filled in by init with no catch yet
            pending += 1
            continue
        rows.append(tuple(cells))
    wb.close()
    if pending:
        print(f"{pending} rows without a nickname yet (not shown)")
    if not rows:
        sys.exit(f"{POKEMON_LIST} has no Pokémon rows (the first row is read as headers).")
    print(f"Read {len(rows)} rows from {POKEMON_LIST}")
    return rows


ROWS = []   # filled from pokemon_list.xlsx when the script runs

# ---------- style ----------
COL_W = [340, 300, 340, 300]
W = sum(COL_W)
ROW_H = 250            # row height (the sprite fits whole inside SPRITE_BOX)
SPRITE_BOX = 220
HEADER_H = 470
ROWS_PER_BLOCK = 10    # a new set of columns starts every this many rows
BLOCK_GAP = 40         # gap between sets of columns
NICK_SIZE = 60         # maximum nickname text size
LOC_SIZE = 60          # maximum location text size
TEXT_MARGIN = 16       # margin on each side of the text inside its column
DARK_GREEN = (20, 70, 48)
TEXT_COLOR = (30, 40, 35)
DEAD_MARK = "+"        # a nickname ending in "+" means the pair is dead
BLOOD_RED = (138, 3, 3)   # nickname colour of a dead pair
MISSED = "MISSED"          # nickname of a missed encounter (exact, in capitals)
MISSED_GREY = (125, 125, 125)


def is_dead(nick):
    return nick.rstrip().endswith(DEAD_MARK)


def clean_nick(nick):
    """Nickname as shown: without the dead mark at the end ('Kaladink+' -> 'Kaladink')."""
    return nick.rstrip().rstrip(DEAD_MARK).rstrip()


def load_font(size, bold=True):
    candidates = (["DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                   "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
                   "C:/Windows/Fonts/arialbd.ttf"] if bold else
                  ["DejaVuSans.ttf", "arial.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                   "/System/Library/Fonts/Supplemental/Arial.ttf",
                   "C:/Windows/Fonts/arial.ttf"])
    for c in candidates:
        try:
            return ImageFont.truetype(c, size)
        except OSError:
            pass
    return ImageFont.load_default()


_fonts = {}


def cached_font(size, bold):
    if (size, bold) not in _fonts:
        _fonts[(size, bold)] = load_font(size, bold)
    return _fonts[(size, bold)]


_rembg_session = None


def remove_background_ai(im):
    """Background removal with the rembg AI model, if it's installed (pip install "rembg[cpu]").
    Returns None if rembg isn't available."""
    global _rembg_session
    try:
        from rembg import remove, new_session
    except ImportError:
        return None
    try:
        if _rembg_session is None:
            print("  removing background with rembg (the first time it downloads its model)...")
            _rembg_session = new_session("isnet-general-use")
        return remove(im.convert("RGBA"), session=_rembg_session).convert("RGBA")
    except Exception as e:
        print("  rembg failed, using the simple method:", e)
        return None


def remove_background(im, tolerance=10):
    """Makes the background transparent.

    Images whose border is already transparent are returned as they are. Otherwise the rembg
    AI model is used if installed: it tells the object apart from the background by its shape,
    so it also works for white objects on white backgrounds (like the Poké Ball) and removes
    shadows. Without rembg, a simple colour method is used: the colour that fills most of the
    border is removed from the edges inwards, and the edge of what's left is smoothed so no
    halo remains. That method can't separate parts of the object that have exactly the
    background colour."""
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()
    border = [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)] + \
             [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
    if sum(px[p][3] < 20 for p in border) > len(border) // 2:
        return im

    ai = remove_background_ai(im)
    if ai is not None:
        return ai

    counts = {}
    for p in border:
        r, g, b, a = px[p]
        key = (r // 16, g // 16, b // 16)
        counts[key] = counts.get(key, 0) + 1
    q = max(counts, key=counts.get)
    picks = [px[p] for p in border if (px[p][0] // 16, px[p][1] // 16, px[p][2] // 16) == q]
    bg = tuple(sum(c[i] for c in picks) // len(picks) for i in range(3))

    def diff(c):
        return max(abs(c[0] - bg[0]), abs(c[1] - bg[1]), abs(c[2] - bg[2]))

    removed = bytearray(w * h)
    queue = deque()
    for x, y in border:
        if px[x, y][3] < 20 or diff(px[x, y]) <= tolerance:
            removed[y * w + x] = 1
            queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not removed[ny * w + nx]:
                n = px[nx, ny]
                if n[3] < 20 or diff(n) <= tolerance:
                    removed[ny * w + nx] = 1
                    queue.append((nx, ny))

    # smooth edge: pixels touching the removed area get partial transparency and the
    # background colour is taken out of them (no white/grey halo)
    soft = 4 * tolerance
    for y in range(h):
        for x in range(w):
            if removed[y * w + x]:
                px[x, y] = (0, 0, 0, 0)
    for y in range(h):
        for x in range(w):
            if removed[y * w + x]:
                continue
            if not any(0 <= nx < w and 0 <= ny < h and removed[ny * w + nx]
                       for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
                continue
            c = px[x, y]
            d = diff(c)
            if d >= soft:
                continue
            a = max(0.2, d / soft)
            px[x, y] = tuple(max(0, min(255, round((c[k] - (1 - a) * bg[k]) / a))) for k in range(3)) \
                + (round(255 * a),)
    return im


def trim(im):
    bbox = im.getchannel("A").getbbox()
    return im.crop(bbox) if bbox else im


def fit(im, max_w, max_h):
    im = trim(im)
    scale = min(max_w / im.width, max_h / im.height)
    return im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)


def download_url(url, dest):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r, open(dest, "wb") as f:
        f.write(r.read())


def slug(name):
    """'Mr. Mime' -> 'mr-mime', 'Nidoran♀' -> 'nidoran-f', 'Farfetch'd' -> 'farfetchd'."""
    n = name.strip().lower().replace("♀", "-f").replace("♂", "-m")
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode()
    n = n.replace(". ", "-").replace(" ", "-")
    n = "".join(c for c in n if c.isalnum() or c == "-")
    while "--" in n:
        n = n.replace("--", "-")
    return n.strip("-")


def sprite_url(base, shiny):
    """Looks up the Pokédex number and render URL on PokeAPI (cached in sprites/pokeapi.json)."""
    cache_file = os.path.join(SPRITES, "pokeapi.json")
    cache = json.load(open(cache_file, encoding="utf-8")) if os.path.exists(cache_file) else {}
    key = slug(base)
    if key not in cache:
        req = urllib.request.Request(API.format(key), headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            data = json.load(r)
        home = data["sprites"]["other"]["home"]
        art = data["sprites"]["other"]["official-artwork"]
        cache[key] = {
            "id": data["id"],
            "normal": home.get("front_default") or art.get("front_default") or data["sprites"]["front_default"],
            "shiny": home.get("front_shiny") or art.get("front_shiny") or data["sprites"]["front_shiny"],
        }
        json.dump(cache, open(cache_file, "w", encoding="utf-8"), indent=1)
        print(f"  {base}: #{data['id']}")
    return cache[key]["shiny" if shiny else "normal"]


def get_sprite(name, download):
    shiny = name.endswith("*")
    base = name.rstrip("*")
    if base == "Unown":                                  # always the "!" form
        path = static_image(UNOWN_IMG, download)
        if path:
            return remove_background(Image.open(path))
        return None
    os.makedirs(SPRITES, exist_ok=True)
    path = os.path.join(SPRITES, f"{slug(base)}{'_shiny' if shiny else ''}.png")
    if not os.path.exists(path) and download:
        try:
            print("Downloading", base, "(shiny)" if shiny else "")
            url = sprite_url(base, shiny)
            if not url:
                raise ValueError("PokeAPI has no sprite for it")
            download_url(url, path)
        except Exception as e:
            print("  couldn't download:", e)
    if os.path.exists(path):
        return Image.open(path).convert("RGBA")
    return None


def grass_tile(scale=5):
    """Pixel grass tile (original pattern, 16x16 pixels scaled up)."""
    import random
    rnd = random.Random(7)
    base, dark, mid, light = (88, 168, 72), (56, 128, 56), (72, 150, 64), (128, 200, 96)
    t = Image.new("RGB", (16, 16), base)
    px = t.load()
    for _ in range(26):
        px[rnd.randrange(16), rnd.randrange(16)] = mid
    for cx, cy in ((3, 5), (11, 3), (7, 12), (14, 11)):
        for dx, dy, c in ((0, 0, dark), (-1, 1, dark), (1, 1, dark), (0, -1, light), (-2, 2, dark), (2, 2, dark)):
            px[(cx + dx) % 16, (cy + dy) % 16] = c
    return t.resize((16 * scale, 16 * scale), Image.NEAREST)


def grass_background(w, h):
    path = os.path.join(STATIC_IM, GRASS_IMG)
    if os.path.exists(path):
        t = Image.open(path).convert("RGB")
        if t.width < 64:
            t = t.resize((t.width * 4, t.height * 4), Image.NEAREST)
    else:
        t = grass_tile()
    bg = Image.new("RGBA", (w, h))
    for y in range(0, h, t.height):
        for x in range(0, w, t.width):
            bg.paste(t, (x, y))
    return bg


def download_static(filename):
    """Downloads one of STATIC_URLS, removes its background and saves it as PNG in static_im."""
    os.makedirs(STATIC_IM, exist_ok=True)
    dest = os.path.join(STATIC_IM, filename)
    tmp = dest + ".download"
    for url in STATIC_URLS.get(filename, []):
        try:
            print("Downloading", filename, "from", url)
            download_url(url, tmp)
            im = remove_background(Image.open(tmp))
            trim(im).save(dest, "PNG")
            return True
        except Exception as e:
            print("  couldn't download:", e)
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
    return False


def static_image(filename, download):
    """Path of a static image, downloading it first if it's missing (None if unavailable)."""
    path = os.path.join(STATIC_IM, filename)
    if not os.path.exists(path) and download and filename in STATIC_URLS:
        download_static(filename)
    return path if os.path.exists(path) else None


def load_icon(filename, download):
    path = static_image(filename, download)
    if path is None:
        print(f"Missing resources/static_im/{filename} - that header will have no icon")
        return None
    im = Image.open(path).convert("RGBA")
    if im.width < 64:   # small pixel-art sprite: scale up without blurring
        k = max(1, 96 // im.width)
        im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    return im


def draw_fitted_text(d, cx, cy, txt, max_size, max_w, max_h, color, bold=True):
    """Draws txt centred on (cx, cy) without exceeding max_w x max_h.
    Uses the largest possible size (<= max_size); splits into 2 lines if that allows a bigger size."""
    words = txt.split()
    options = [[txt]]
    for k in range(1, len(words)):
        options.append([" ".join(words[:k]), " ".join(words[k:])])
    best = None
    for lines in options:
        for size in range(max_size, 9, -1):
            f = cached_font(size, bold)
            line_h = int(size * 1.15)
            widths = [d.textlength(l, font=f) for l in lines]
            height = line_h * (len(lines) - 1) + size
            if max(widths) <= max_w and height <= max_h:
                # at equal size, a single line is preferred
                if best is None or size > best[0]:
                    best = (size, lines, f, line_h)
                break
    if best is None:
        best = (10, [txt], cached_font(10, bold), 12)
    size, lines, f, line_h = best
    y = cy - line_h * (len(lines) - 1) / 2
    for l in lines:
        d.text((cx, y), l, font=f, fill=color, anchor="mm")
        y += line_h


def draw_baseline_text(d, cx, baseline_y, txt, f, color):
    """Text centred horizontally and sitting on baseline_y."""
    d.text((cx, baseline_y), txt, font=f, fill=color, anchor="ms")


def draw_placeholder(d, cx, cy, name):
    s = SPRITE_BOX - 40
    d.rounded_rectangle((cx - s/2, cy - s/2, cx + s/2, cy + s/2), 24,
                        outline=(170, 200, 180), width=3, fill=(248, 252, 249))
    d.text((cx, cy), name.rstrip("*") + (" ★" if name.endswith("*") else ""),
           font=cached_font(24, True), fill=(120, 150, 130), anchor="mm")


# ---------- gym leader ----------
def ordinal(n):
    if 10 <= n % 100 <= 20:
        return f"{n}th"
    return f"{n}{ {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th') }"


def leader_slugs(name):
    """'Tate & Liza' -> ['tateandliza', 'tate-liza', 'tate'], 'Norman' -> ['norman']."""
    base = slug(name.replace("&", " and "))
    options = [base.replace("-", ""), base.replace("-and-", "-"), base.split("-")[0]]
    return list(dict.fromkeys(o for o in options if o))


def get_leader_image(name, download):
    os.makedirs(LEADERS, exist_ok=True)
    slugs = leader_slugs(name)
    for s in slugs:                                    # your own image (or one already downloaded)
        path = os.path.join(LEADERS, s + ".png")
        if os.path.exists(path):
            return remove_background(Image.open(path))
    if download:
        dest = os.path.join(LEADERS, slugs[0] + ".png")
        for s in slugs:
            for url in LEADER_URLS:
                try:
                    download_url(url.format(s), dest)
                    Image.open(dest).verify()
                    print("Downloaded leader image:", url.format(s))
                    return remove_background(Image.open(dest))
                except Exception:
                    if os.path.exists(dest):
                        os.remove(dest)
    print(f"Couldn't find an image for {name}. Save one as resources/leaders/{slugs[0]}.png and run again.")
    return None


def fit_sprite(im, max_w, max_h):
    """Like fit(), but small pixel-art images are scaled by whole steps so they stay sharp."""
    im = trim(im)
    if im.width * 2 <= max_w and im.height * 2 <= max_h:
        k = int(min(max_w / im.width, max_h / im.height))
        return im.resize((im.width * k, im.height * k), Image.NEAREST)
    return fit(im, max_w, max_h)


def vertical_gradient(w, h, top, bottom):
    g = Image.new("RGBA", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        g.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,))
    return g.resize((w, h))


def draw_vs_banner(img, x0, y0, w, h, leader_img, leader_name, number):
    m = 8
    x1, y1 = x0 + w - m, y0 + h - m
    x0, y0 = x0 + m, y0 + m
    bw, bh = x1 - x0, y1 - y0
    split = int(bw * 0.48)          # where the diagonal cut sits (top edge)
    slant = 110                     # how much the cut leans

    # --- two-tone background split by a lightning-shaped cut ---
    mask = Image.new("L", (bw, bh), 0)                   # rounded banner shape
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, bw - 1, bh - 1), 26, fill=255)
    import math
    steps = 7
    cut_pts = []
    for i in range(steps + 1):
        t = i / steps
        zig = (22 if i % 2 else -22) if 0 < i < steps else 0
        cut_pts.append((split + slant - 2 * slant * t + zig, bh * t))
    cut = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(cut).polygon([(0, 0)] + cut_pts + [(0, bh)], fill=255)

    left = vertical_gradient(bw, bh, (255, 140, 40), (200, 30, 40))
    vs_cx, vs_cy = split // 2 + 10, bh // 2
    lines = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
    dl = ImageDraw.Draw(lines)
    for k in range(28):                                  # speed lines behind the VS
        a = k * (2 * math.pi / 28)
        r0, r1 = 150, 900
        dl.line((vs_cx + r0 * math.cos(a), vs_cy + r0 * math.sin(a),
                 vs_cx + r1 * math.cos(a), vs_cy + r1 * math.sin(a)),
                fill=(255, 235, 160, 80), width=10 if k % 2 else 4)
    left.alpha_composite(lines)
    banner = vertical_gradient(bw, bh, (40, 50, 110), (15, 20, 50))
    banner.paste(left, (0, 0), cut)
    db = ImageDraw.Draw(banner)
    db.line(cut_pts, fill=(255, 255, 255, 255), width=12, joint="curve")   # lightning edge
    db.line(cut_pts, fill=(255, 220, 60, 255), width=5, joint="curve")
    banner.putalpha(mask)
    img.alpha_composite(banner, (x0, y0))

    # --- the "VS" letters: slanted, gradient fill, outline and shadow ---
    vs_font = load_font(230)
    tw, th = 600, 360
    txt_mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(txt_mask).text((tw // 2, th // 2), "VS", font=vs_font, fill=255, anchor="mm")
    outline = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(outline).text((tw // 2, th // 2), "VS", font=vs_font, fill=255, anchor="mm",
                                 stroke_width=14, stroke_fill=255)
    shear = (1, 0.22, -0.22 * th / 2, 0, 1, 0)
    txt_mask = txt_mask.transform((tw, th), Image.AFFINE, shear, Image.BICUBIC)
    outline = outline.transform((tw, th), Image.AFFINE, shear, Image.BICUBIC)
    vs = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    vs.paste((0, 0, 0, 110), (16, 16), outline)                       # drop shadow
    shadow_only = vs.copy()
    vs = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    vs.alpha_composite(shadow_only)
    vs.paste((25, 15, 40, 255), (0, 0), outline)                      # dark outline
    vs.paste(vertical_gradient(tw, th, (255, 250, 170), (255, 150, 20)), (0, 0), txt_mask)
    img.alpha_composite(vs, (int(x0 + vs_cx - tw / 2), int(y0 + vs_cy - th / 2)))

    # --- leader image + texts on the right ---
    right_x0 = x0 + split + slant
    right_w = x1 - right_x0
    text_area = 130
    cx = right_x0 + right_w / 2
    d = ImageDraw.Draw(img)
    if leader_img is not None:
        glow = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        r = min(right_w, bh - text_area) / 2 - 10
        gcy = y0 + (bh - text_area) / 2 + 10
        ImageDraw.Draw(glow).ellipse((cx - x0 - r, gcy - y0 - r, cx - x0 + r, gcy - y0 + r),
                                     fill=(255, 255, 255, 45))
        img.alpha_composite(glow, (x0, y0))
        sp = fit_sprite(leader_img, right_w - 40, bh - text_area - 20)
        img.alpha_composite(sp, (int(cx - sp.width / 2), int(y0 + bh - text_area - sp.height)))
    name_font, rank_font = load_font(56), load_font(40)
    d.text((cx, y1 - 70), leader_name, font=name_font, fill="white", anchor="ms",
           stroke_width=4, stroke_fill=(10, 10, 30))
    d.text((cx, y1 - 22), f"{ordinal(number)} leader", font=rank_font, fill=(255, 210, 60), anchor="ms",
           stroke_width=4, stroke_fill=(10, 10, 30))


# ---------- players / init ----------
def load_players():
    """Players saved by "init" in resources/config.json. Stops the script if init hasn't been run."""
    if not os.path.exists(CONFIG):
        sys.exit('The project isn\'t set up yet. Run "python soullocke.py init" first.')
    try:
        with open(CONFIG, encoding="utf-8") as f:
            players = json.load(f)["players"]
        if len(players) != 2:
            raise ValueError("it must have exactly 2 players")
        return players
    except Exception as e:
        sys.exit(f'resources/config.json is not valid ({e}). Run "python soullocke.py init" again.')


def game_key(text):
    t = slug(text).replace("-", "")
    return t[len("pokemon"):] if t.startswith("pokemon") else t


def ask_game():
    names = ", ".join(GAMES)
    while True:
        typed = input("Which Pokémon game will be played? (e.g. Emerald): ").strip()
        key = game_key(typed)
        if key in GAMES:
            return key
        print(f"  Unknown game. Supported: {names}")


def ask_player(n):
    while True:
        gender = input(f"Player {n} gender (boy / girl): ").strip().lower()
        if gender in ("boy", "girl"):
            break
        print("  Please type 'boy' or 'girl'.")
    while True:
        name = input(f"Player {n} name: ").strip()
        if name:
            return gender, name
        print("  The name can't be empty.")


def download_trainer(game, gender, dest):
    boy, girl, tags = GAMES[game]
    character = boy if gender == "boy" else girl
    tried = []
    for tag in tags:
        for url in TRAINER_URLS:
            u = url.format(name=character, tag=tag)
            if u in tried:
                continue
            tried.append(u)
            try:
                download_url(u, dest)
                Image.open(dest).verify()
                print(f"  Downloaded {character}: {u}")
                return True
            except Exception:
                if os.path.exists(dest):
                    os.remove(dest)
    return False


LIST_HEADERS = ["Pokemon 1", "Nickname", "Pokemon 2", "Location"]


def create_structure():
    """Creates the folders and an empty pokemon_list.xlsx (headers only). Nothing existing is overwritten."""
    for folder in (RESOURCES, STATIC_IM, SPRITES, LEADERS, os.path.join(HERE, "Gyms")):
        if not os.path.isdir(folder):
            os.makedirs(folder)
            print("Created folder", os.path.relpath(folder, HERE))
    path = os.path.join(RESOURCES, POKEMON_LIST)
    if os.path.exists(path):
        print(f"resources/{POKEMON_LIST} already exists, keeping it.")
        return
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill, Alignment
    except ImportError:
        print(f"openpyxl isn't installed, so resources/{POKEMON_LIST} wasn't created. "
              "Install it with:  pip install openpyxl  and run init again.")
        return
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(LIST_HEADERS)
    for cell in ws[1]:
        cell.font = Font(name="Arial", bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="225A37")
        cell.alignment = Alignment(horizontal="center")
    for col, width in zip("ABCD", (16, 16, 16, 18)):
        ws.column_dimensions[col].width = width
    ws.freeze_panes = "A2"
    ws["F1"] = "* after a Pokémon name = shiny"
    ws["F1"].font = Font(name="Arial", italic=True, color="666666")
    wb.save(path)
    print(f"Created resources/{POKEMON_LIST} (headers only)")


def tidy_location(slug_name, region):
    """'hoenn-route-101' -> 'Route 101', 'petalburg-woods' -> 'Petalburg Woods'."""
    n = slug_name[len(region) + 1:] if slug_name.startswith(region + "-") else slug_name
    return " ".join(w if w.isdigit() else w.capitalize() for w in n.split("-"))


def locations_from_nuzlocke_data(game):
    file_id = ROUTE_FILES.get(game)
    if not file_id:
        return []
    req = urllib.request.Request(ROUTES_URL.format(file_id), headers=UA)
    with urllib.request.urlopen(req, timeout=30) as r:
        text = r.read().decode("utf-8")
    # Each line is "Location|encounter1,encounter2,..." (wild, gift and trade Pokémon).
    # "--..." lines are boss battles and "#..." lines are comments. Locations listed without
    # any Pokémon (e.g. the Battle Frontier) are skipped: there's nothing to catch there.
    names = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("--", "#")):
            continue
        name, _, encounters = line.partition("|")
        if encounters.strip(" ,"):
            names.append(name.strip())
    return names


def locations_from_pokeapi(game):
    def get(url):
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)
    version = get(f"https://pokeapi.co/api/v2/version/{POKEAPI_VERSIONS.get(game, game)}")
    group = get(version["version_group"]["url"])
    names = []
    for region in group["regions"]:
        data = get(region["url"])
        names += [tidy_location(loc["name"], data["name"]) for loc in data["locations"]]
    return names


def fetch_locations(game):
    """All the locations of the game, in play order when possible. [] if nothing could be fetched."""
    for label, fetch in (("Nuzlocke Tracker data", locations_from_nuzlocke_data),
                         ("PokeAPI", locations_from_pokeapi)):
        try:
            names = list(dict.fromkeys(n for n in fetch(game) if n))      # no duplicates, order kept
        except Exception as e:
            print(f"  couldn't get the locations from {label}: {e}")
            continue
        if names:
            print(f"Found {len(names)} locations ({label})")
            return names
    return []


def add_locations_to_list(game, download):
    """Adds every location of the game to pokemon_list.xlsx (one row each, Pokémon and nickname empty).
    Locations already in the list are not repeated, and existing rows are never changed."""
    path = os.path.join(RESOURCES, POKEMON_LIST)
    if not download or not os.path.exists(path):
        return
    try:
        import openpyxl
        from openpyxl.styles import Font
    except ImportError:
        return
    names = fetch_locations(game)
    if not names:
        print("No locations added to the list.")
        return
    try:
        wb = openpyxl.load_workbook(path)
    except PermissionError:
        print(f"Can't open {POKEMON_LIST} to add the locations. Close it in Excel and run init again.")
        return
    ws = wb.worksheets[0]
    present = {str(c.value).strip().lower() for c in ws["D"][1:] if c.value is not None}
    last = max((c.row for col in ("A", "B", "C", "D") for c in ws[col] if c.value not in (None, "")), default=1)
    added = 0
    for name in names:
        if name.lower() in present:
            continue
        last += 1
        cell = ws.cell(row=last, column=4, value=name)
        cell.font = Font(name="Arial")
        added += 1
    try:
        wb.save(path)
    except PermissionError:
        print(f"Can't save {POKEMON_LIST}. Close it in Excel and run init again.")
        return
    skipped = len(names) - added
    print(f"Added {added} locations to resources/{POKEMON_LIST}"
          + (f" ({skipped} were already in the list)" if skipped else ""))


def init_mode(download):
    create_structure()
    game = ask_game()
    players = []
    for n in (1, 2):
        gender, name = ask_player(n)
        players.append({"name": name, "gender": gender, "image": f"{game}_trainer_{gender}.png"})

    os.makedirs(STATIC_IM, exist_ok=True)
    for image in dict.fromkeys(p["image"] for p in players):     # each image only once
        dest = os.path.join(STATIC_IM, image)
        gender = image.rsplit("_", 1)[1][:-4]
        if os.path.exists(dest):
            print(f"resources/static_im/{image} already exists, keeping it.")
        elif not download or not download_trainer(game, gender, dest):
            print(f"Couldn't download the {gender} trainer. Save an image as resources/static_im/{image}.")

    for filename in STATIC_URLS:                              # Poké Ball, Pokémon Center, tombstone, Unown "!"
        if os.path.exists(os.path.join(STATIC_IM, filename)):
            print(f"resources/static_im/{filename} already exists, keeping it.")
        elif not download or not download_static(filename):
            print(f"Couldn't get resources/static_im/{filename}. Save the image there yourself.")

    add_locations_to_list(game, download)

    with open(CONFIG, "w", encoding="utf-8") as f:
        json.dump({"game": game, "players": players}, f, indent=2, ensure_ascii=False)
    print("Saved resources/config.json:",
          " / ".join(f"{p['name']} ({p['gender']})" for p in players), "-", game)


# ---------- modes ----------
def ask_mode():
    while True:
        mode = input("Mode (init / box / gym): ").strip().lower()
        if mode in ("init", "box", "gym"):
            return mode
        print("Please type 'init', 'box' or 'gym'.")


def ask_gym_rows():
    """Asks for GYM_SIZE nicknames separated by ', ' and returns their rows in that order."""
    by_nick = {clean_nick(row[1]).lower(): row for row in ROWS if row[1] != MISSED}
    chosen = []
    while len(chosen) < GYM_SIZE:
        missing = GYM_SIZE - len(chosen)
        if not chosen:
            prompt = f"Enter {GYM_SIZE} nicknames separated by ', ': "
        else:
            print("So far:", ", ".join(clean_nick(r[1]) for r in chosen))
            prompt = f"{missing} missing. Enter {missing} more nickname{'s' if missing > 1 else ''}: "
        typed = [n.strip() for n in input(prompt).split(",") if n.strip()]
        for nick in typed:
            row = by_nick.get(clean_nick(nick).lower())
            if row is None:
                print(f"  '{nick}' isn't in the list, skipped.")
            elif row in chosen:
                print(f"  '{clean_nick(row[1])}' is already chosen, skipped.")
            elif len(chosen) >= GYM_SIZE:
                print(f"  '{clean_nick(row[1])}' ignored: you already have {GYM_SIZE}.")
            else:
                chosen.append(row)
    return chosen


def ask_leader():
    """Asks for the gym leader as '<number> <name>' (e.g. '5 Norman')."""
    while True:
        parts = input("Gym leader (number and name, e.g. '5 Norman'): ").strip().split(maxsplit=1)
        if len(parts) == 2 and parts[0].isdigit() and int(parts[0]) > 0:
            return int(parts[0]), parts[1].strip()
        print("Please type the gym number followed by the leader's name, e.g. '5 Norman'.")


def safe_filename(text):
    keep = "".join(c if c.isalnum() or c in "-_" else "_" for c in text.replace("&", "and").replace(" ", "_"))
    return "_".join(p for p in keep.split("_") if p)


def render(rows, output_name, download, leader=None):
    blocks = [rows[k:k + ROWS_PER_BLOCK] for k in range(0, len(rows), ROWS_PER_BLOCK)] or [[]]
    total_w = len(blocks) * W + (len(blocks) - 1) * BLOCK_GAP
    rows_h = HEADER_H + ROW_H * max(len(b) for b in blocks)
    H = rows_h + (VS_H if leader else 0) + 30
    img = grass_background(total_w, H)

    # ---- translucent layers (header and cards of each block) ----
    layer = Image.new("RGBA", (total_w, H), (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    for b, block in enumerate(blocks):
        ox = b * (W + BLOCK_GAP)
        dl.rectangle((ox, 0, ox + W, HEADER_H), fill=(20, 90, 55, 205))
        for i in range(len(block)):
            y0 = HEADER_H + i * ROW_H
            m = 8
            dl.rounded_rectangle((ox + m, y0 + m, ox + W - m, y0 + ROW_H - m), 22,
                                 fill=(255, 255, 255, 185 if i % 2 == 0 else 165))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    xs = [sum(COL_W[:i]) for i in range(4)]
    base_cxs = [xs[i] + COL_W[i] / 2 for i in range(4)]

    # ---- shared resources ----
    header_font = load_font(46)
    header_baseline = HEADER_H - 30                 # common baseline of the header texts
    text_h = header_font.getbbox("ÉPg")[3] - header_font.getbbox("ÉPg")[1]
    image_area = (15, header_baseline - text_h - 20)  # space for the images above the text
    players = load_players()
    trainers = {}
    for col, player in ((0, players[0]), (2, players[1])):
        path = os.path.join(STATIC_IM, player["image"])
        if os.path.exists(path):
            im0 = Image.open(path).convert("RGBA")
            if im0.getpixel((0, 0))[3] == 255:          # opaque edges (e.g. a screenshot): trim the border
                im0 = im0.crop((4, 4, im0.width - 4, im0.height - 4))
            trainers[col] = fit_sprite(im0, COL_W[col] - 30, image_area[1] - image_area[0])
        else:
            print(f"Missing resources/static_im/{player['image']} - {player['name']} will have no image")
    icons = {1: load_icon(POKEBALL_IMG, download), 3: load_icon(CENTER_IMG, download)}
    icons = {c: fit(ic, 210, 170) for c, ic in icons.items() if ic is not None}
    cache = {}

    for b, block in enumerate(blocks):
        ox = b * (W + BLOCK_GAP)
        cxs = [ox + c for c in base_cxs]

        # ---- header ----
        for col, name in ((0, players[0]["name"]), (2, players[1]["name"])):
            trainer = trainers.get(col)
            if trainer is not None:
                img.alpha_composite(trainer, (int(cxs[col] - trainer.width / 2), int(image_area[1] - trainer.height)))
            draw_baseline_text(d, cxs[col], header_baseline, name, header_font, "white")
        for col, txt in ((1, "Nickname"), (3, "Location")):
            ic = icons.get(col)
            if ic is not None:
                center_y = (image_area[0] + image_area[1]) / 2
                img.alpha_composite(ic, (int(cxs[col] - ic.width / 2), int(center_y - ic.height / 2)))
            draw_baseline_text(d, cxs[col], header_baseline, txt, header_font, "white")

        # ---- rows ----
        for i, (p1, nick, p2, loc) in enumerate(block):
            cy = HEADER_H + i * ROW_H + ROW_H / 2
            missed = nick == MISSED
            dead = not missed and is_dead(nick)
            for col, name in ((0, p1), (2, p2)):
                if dead:
                    name = "Tombstone"      # dead pair: tombstone instead of both Pokémon
                elif missed or not name:
                    name = "Unown"          # missed encounter, or no Pokémon yet: Unown "!"
                if name not in cache:
                    if dead:
                        path = static_image(TOMBSTONE_IMG, download)
                        cache[name] = Image.open(path).convert("RGBA") if path else None
                    else:
                        cache[name] = get_sprite(name, download)
                sp = cache[name]
                if sp is None:
                    draw_placeholder(d, cxs[col], cy, name)
                else:
                    sp = fit(sp, SPRITE_BOX, SPRITE_BOX)
                    img.alpha_composite(sp, (int(cxs[col] - sp.width / 2), int(cy - sp.height / 2)))
            max_h = ROW_H - 2 * TEXT_MARGIN - 16
            draw_fitted_text(d, cxs[1], cy, clean_nick(nick), NICK_SIZE, COL_W[1] - 2 * TEXT_MARGIN, max_h,
                             MISSED_GREY if missed else BLOOD_RED if dead else DARK_GREEN, bold=True)
            draw_fitted_text(d, cxs[3], cy, loc, LOC_SIZE, COL_W[3] - 2 * TEXT_MARGIN, max_h,
                             TEXT_COLOR, bold=False)

    if leader:
        number, name = leader
        draw_vs_banner(img, 0, rows_h, W, VS_H, get_leader_image(name, download), name, number)

    output = os.path.join(HERE, output_name)
    os.makedirs(os.path.dirname(output), exist_ok=True)
    final = img.convert("RGB")
    try:
        final.save(output)
    except PermissionError:
        # the output file is open in another program (viewer, editor...) or is read-only
        stem, ext = os.path.splitext(output_name)
        output = os.path.join(HERE, time.strftime(f"{stem}_%Y%m%d_%H%M%S{ext}"))
        print(f"{output_name} is locked (open in another program?). Saving as", os.path.basename(output))
        final.save(output)
    print("Done:", output, img.size)


def main():
    args = [a.lower() for a in sys.argv[1:]]
    download = "--no-download" not in args
    mode = next((a for a in args if a in ("init", "box", "gym")), None) or ask_mode()
    if mode == "init":
        init_mode(download)
        return
    load_players()          # every other mode needs init to have been run first
    ROWS[:] = load_rows()
    if mode == "box":
        render(ROWS, OUTPUT_BOX, download)
    else:
        rows = ask_gym_rows()
        number, name = ask_leader()
        render(rows, OUTPUT_GYM.format(number=number, name=safe_filename(name)), download, (number, name))


if __name__ == "__main__":
    main()
