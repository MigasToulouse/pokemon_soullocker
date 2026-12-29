"""The Soullocke table: Pokémon 1 | Nickname | Pokémon 2 | Location (box, gym_start and encounters)."""
from __future__ import annotations

import os

from PIL import Image, ImageDraw

from ..core import paths
from ..core.files import retry_if_locked
from ..core.pairs import (
    MISSED,
    Row,
    clean_nick,
    is_dead,
    is_overdrive,
    is_shiny,
    is_static,
    is_tribute,
    is_unknown,
)
from ..core.settings import (
    CENTER_IMG,
    MISSED_IMG,
    OVERDRIVE_IMG,
    POKEBALL_IMG,
    TOMBSTONE_IMG,
    UNOWN_IMG,
    WINNER_IMG,
)
from ..core.static import static_image
from ..downloads.leaders import get_leader_image
from ..downloads.medals import get_medal
from ..downloads.pokemon import get_dead_sprite, get_sprite, get_winner_sprite, prefetch_sprites
from ..imaging import Color, fit, fit_sprite, greyscale, outline
from ..run import run_config
from ..run.run_config import Leader
from .background import grass_background
from .sparkles import add_sparkles
from .style import (
    BLOCK_GAP,
    BLOCKS_PER_ROW,
    BLOOD_RED,
    COL_W,
    DARK_GREEN,
    HEADER_H,
    LOC_SIZE,
    MISSED_GREY,
    NICK_SIZE,
    NOTE_H,
    NOTE_SIZE,
    OUTLINE_COLORS,
    OVERDRIVE_GLOW,
    OVERDRIVE_H,
    OVERDRIVE_OUTLINE,
    OVERDRIVE_VIOLET,
    OVERDRIVE_W,
    PLATE_BORDER,
    PLATE_BOTTOM,
    PLATE_OPACITY,
    PLATE_TOP,
    ROW_H,
    ROWS_PER_BLOCK,
    SCREW_EDGE,
    SCREW_HEAD,
    SCREW_SHINE,
    SCREW_SLOT,
    SHINY_RAINBOW,
    SPRITE_BOX,
    TEXT_COLOR,
    TEXT_MARGIN,
    TOMBSTONE_H,
    VS_H,
    WINNER_GOLD,
    WINNER_H,
    W,
)
from .text import cached_font, draw_baseline_text, draw_fitted_text, fit_text, load_font
from .title import draw_title, title_height
from .vs_banner import draw_vs_banner
from .wiped import draw_wiped


def load_icon(filename: str) -> Image.Image | None:
    """An image that comes with the program. None if it's missing."""
    path = static_image(filename)
    return None if path is None else Image.open(path).convert("RGBA")


def load_static(filename: str) -> Image.Image | None:
    """An image that comes with the program, as it is. None if it's missing."""
    path = static_image(filename)
    return Image.open(path).convert("RGBA") if path else None


def cell_image(name: str, nick: str, winner: bool = False, line: Color | None = None) -> Image.Image | None:
    """Image of a Pokémon cell, fitted to SPRITE_BOX (None if there isn't one). Shinies get stars around them.
    line = the colour of the outline around the Pokémon (soul overdrive), drawn before the stars, which have none."""
    if nick == MISSED:
        im = load_static(MISSED_IMG)
    elif is_unknown(name):
        im = load_static(UNOWN_IMG)
    else:
        im = (get_dead_sprite if is_dead(nick) else get_winner_sprite if winner else get_sprite)(name)
    if im is None:
        return None
    im = fit(im, SPRITE_BOX, SPRITE_BOX)
    if line and OVERDRIVE_OUTLINE > 0:
        im = outline(im, line, OVERDRIVE_OUTLINE, OVERDRIVE_GLOW)
    if nick != MISSED and name.endswith("*"):
        im = add_sparkles(im, COL_W[0] - 20, ROW_H - 20)
        if is_dead(nick):
            im = greyscale(im)      # the stars too
    return im


PLATE_PAD_X, PLATE_PAD_Y = 40, 8       # around the nickname of a static encounter, with room for the screws


def draw_plate(img: Image.Image, cx: float, cy: float, w: float, h: float) -> None:
    """A silver plate centred on (cx, cy): a see-through metallic gradient with a light line along its top, and a
    solid border with a screw in each corner."""
    w, h = int(w), int(h)
    plate = Image.new("RGBA", (w, h))
    pd = ImageDraw.Draw(plate)
    for y in range(h):
        t = abs(y / max(h - 1, 1) - 0.4) / 0.6          # the shine at 40% of the height, darker at the bottom
        pd.line((0, y, w, y), fill=tuple(round(a + (b - a) * t) for a, b in zip(PLATE_TOP, PLATE_BOTTOM)))
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), h // 4, fill=255)
    plate.putalpha(mask)
    pd.line((h // 4, 4, w - h // 4, 4), fill=(255, 255, 255, 200), width=2)
    plate.putalpha(plate.getchannel("A").point(lambda alpha: alpha * PLATE_OPACITY // 255))
    pd.rounded_rectangle((0, 0, w - 1, h - 1), h // 4, outline=PLATE_BORDER, width=3)
    r = max(4, h // 11)
    for x, y in ((r + 7, r + 7), (w - r - 8, r + 7), (r + 7, h - r - 8), (w - r - 8, h - r - 8)):
        pd.ellipse((x - r, y - r, x + r, y + r), fill=SCREW_HEAD, outline=SCREW_EDGE, width=2)
        pd.ellipse((x - r + 2, y - r + 2, x - 1, y - 1), fill=SCREW_SHINE)
        pd.line((x - r + 2, y + r - 2, x + r - 2, y - r + 2), fill=SCREW_SLOT, width=2)
    img.alpha_composite(plate, (int(cx - w / 2), int(cy - h / 2)))


def as_shiny(name: str) -> str:
    """The Pokémon of a shiny kept apart (~), always drawn shiny: 'Eevee' -> 'Eevee*'.
    An empty cell stays empty."""
    return name if is_unknown(name) or name.endswith("*") else name + "*"


def draw_placeholder(d: ImageDraw.ImageDraw, cx: float, cy: float, name: str) -> None:
    """An empty slot with the name, for a Pokémon without an image."""
    s = SPRITE_BOX - 40
    d.rounded_rectangle((cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), 24,
                        outline=(170, 200, 180), width=3, fill=(248, 252, 249))
    d.text((cx, cy), name,
           font=cached_font(24, True), fill=(120, 150, 130), anchor="mm")


def render(rows: list[Row], output_name: str, leader: Leader | None = None, draw_unknown: bool = True,
           level_cap: int | None = None, notes: list[str] | None = None, won: bool = False,
           heading: str | None = None, slots: int = 0, wiped: bool = False, defeat: bool = False) -> None:
    """Draws rows in blocks of ROWS_PER_BLOCK, BLOCKS_PER_ROW blocks side by side and then a new
    row of blocks below, and saves them as output_name.
    leader = (number, name) adds the VS banner below. The Elite Four has no number (None).
    draw_unknown=False leaves the unknown Pokémon cells empty instead of drawing Unown "?".
    A nickname with the tribute mark (#) is drawn in gold, unless it's dead too. One with the soul overdrive mark (^)
    has its image above the nickname and a line around its Pokémon (OVERDRIVE_OUTLINE), unless it's dead: soul
    overdrive nullifies the tribute, so it wins over #.
    A strip across the top, above every block, has the name of the game and, below it, the level_cap or heading.
    notes = lines in a band at the bottom, one each, the first one an underlined heading (gym_finish: the tributes).
    won = the gym was won (gym_finish): the banner says "Victory!" instead of "Get Ready!".
    slots = the least rows the table has: the ones without a pair are left empty (the gyms: always GYM_SIZE).
    wiped = no pair can fight any more (gym_finish): every image in grey, and the VS banner grey, without
    "Get Ready!" and with the wiped stamp across it.
    defeat = the gym was lost (gym_finish): the banner says "Defeat!", with a broken Poké Ball over the medal and
    the laurel of the winner around the leader."""
    run = run_config.load()
    line = heading or (f"Lvl cap {level_cap}" if level_cap else None)
    places = list(rows) + [None] * (slots - len(rows))     # None = an empty row
    blocks = [places[k:k + ROWS_PER_BLOCK] for k in range(0, len(places), ROWS_PER_BLOCK)] or [[]]
    across = min(len(blocks), BLOCKS_PER_ROW)
    total_w = across * W + (across - 1) * BLOCK_GAP
    # every row of blocks is full height, except the last one if all its blocks are shorter
    block_row_h = HEADER_H + ROW_H * ROWS_PER_BLOCK + BLOCK_GAP
    last_row = (len(blocks) - 1) // BLOCKS_PER_ROW
    top = title_height(line)
    rows_h = top + last_row * block_row_h + HEADER_H + ROW_H * len(blocks[last_row * BLOCKS_PER_ROW])
    origins = [(b % BLOCKS_PER_ROW * (W + BLOCK_GAP), top + b // BLOCKS_PER_ROW * block_row_h)
               for b in range(len(blocks))]
    notes = notes or []
    notes_y = rows_h + (VS_H if leader else 0) + (BLOCK_GAP if notes else 0)
    total_h = notes_y + NOTE_H * len(notes) + (NOTE_H // 3 if notes else 0) + 30
    img = grass_background(total_w, total_h)

    # ---- translucent layers (header and cards of each block) ----
    layer = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))
    dl = ImageDraw.Draw(layer)
    for (ox, oy), block in zip(origins, blocks):
        dl.rectangle((ox, oy, ox + W, oy + HEADER_H), fill=(20, 90, 55, 205))
        for i in range(len(block)):
            y0 = oy + HEADER_H + i * ROW_H
            m = 8
            dl.rounded_rectangle((ox + m, y0 + m, ox + W - m, y0 + ROW_H - m), 22,
                                 fill=(255, 255, 255, 185 if i % 2 == 0 else 165))
    img.alpha_composite(layer)
    draw_title(img, run_config.game_name(run), line)
    d = ImageDraw.Draw(img)
    xs = [sum(COL_W[:i]) for i in range(4)]
    base_cxs = [xs[i] + COL_W[i] / 2 for i in range(4)]

    # ---- shared resources ----
    header_font = load_font(46)
    header_baseline = HEADER_H - 30                 # common baseline of the header texts
    text_h = header_font.getbbox("ÉPg")[3] - header_font.getbbox("ÉPg")[1]
    image_area = (15, header_baseline - text_h - 20)  # space for the images above the text
    players = run["players"]
    trainers = {}
    for col, player in ((0, players[0]), (2, players[1])):
        path = os.path.join(paths.TRAINER_SPRITES, player["image"])
        if os.path.exists(path):
            im0 = Image.open(path).convert("RGBA")
            if im0.getpixel((0, 0))[3] == 255:          # opaque edges (e.g. a screenshot): trim the border
                im0 = im0.crop((4, 4, im0.width - 4, im0.height - 4))
            trainers[col] = fit_sprite(greyscale(im0) if wiped else im0, COL_W[col] - 30, image_area[1] - image_area[0])
        else:
            print(f"Missing resources/sprites/trainers/{player['image']} - {player['name']} will have no image")
    icons = {1: load_icon(POKEBALL_IMG), 3: load_icon(CENTER_IMG)}
    icons = {c: fit(greyscale(ic) if wiped else ic, 210, 170) for c, ic in icons.items() if ic is not None}
    tombstone = load_static(TOMBSTONE_IMG) if any(is_dead(row[1]) for row in rows) else None
    if tombstone:
        tombstone = fit(tombstone, COL_W[1] - 2 * TEXT_MARGIN, TOMBSTONE_H)
    golden = {row[1] for row in rows if row[1] != MISSED and is_tribute(row[1]) and not is_dead(row[1])}
    trophy = load_static(WINNER_IMG) if golden else None
    if trophy:
        trophy = fit(greyscale(trophy) if wiped else trophy, COL_W[1] - 2 * TEXT_MARGIN, WINNER_H)
    max_h = ROW_H - 2 * TEXT_MARGIN - 16            # of the nickname, and what's above it
    overdriven = {row[1] for row in rows if row[1] != MISSED and is_overdrive(row[1]) and not is_dead(row[1])}
    spark = load_static(OVERDRIVE_IMG) if overdriven else None
    if spark:
        spark = fit(greyscale(spark) if wiped else spark, OVERDRIVE_W, OVERDRIVE_H)
    prefetch_sprites(as_shiny(name) if is_shiny(row[1]) else name
                     for row in rows if row[1] != MISSED for name in (row[0], row[2]) if not is_unknown(name))
    cache = {}

    for (ox, oy), block in zip(origins, blocks):
        cxs = [ox + c for c in base_cxs]

        # ---- header ----
        for col, name in ((0, players[0]["name"]), (2, players[1]["name"])):
            trainer = trainers.get(col)
            if trainer is not None:
                img.alpha_composite(trainer, (int(cxs[col] - trainer.width / 2),
                                              int(oy + image_area[1] - trainer.height)))
            draw_baseline_text(d, cxs[col], oy + header_baseline, name, header_font, "white")
        for col, txt in ((1, "Nickname"), (3, "Location")):
            ic = icons.get(col)
            if ic is not None:
                center_y = oy + (image_area[0] + image_area[1]) / 2
                img.alpha_composite(ic, (int(cxs[col] - ic.width / 2), int(center_y - ic.height / 2)))
            draw_baseline_text(d, cxs[col], oy + header_baseline, txt, header_font, "white")

        # ---- rows ----
        for i, row in enumerate(block):
            if row is None:
                continue
            p1, nick, p2, loc = row[:4]
            cy = oy + HEADER_H + i * ROW_H + ROW_H / 2
            missed = nick == MISSED
            shiny = is_shiny(nick)
            if shiny:                   # a shiny kept apart: its Pokémon (one or both) as shinies, blank if empty
                p1, p2 = as_shiny(p1), as_shiny(p2)
            dead, winner, overdrive = is_dead(nick), nick in golden, nick in overdriven
            for col, name in ((0, p1), (2, p2)):
                if (not draw_unknown or shiny) and not missed and is_unknown(name):
                    continue
                line = OUTLINE_COLORS[col // 2] if overdrive else None      # col 0: Pokémon 1, col 2: Pokémon 2
                key = (name, missed, dead, winner, line)
                if key not in cache:
                    cache[key] = cell_image(name, nick, winner, line)
                    if wiped and cache[key] is not None:
                        cache[key] = greyscale(cache[key])
                sp = cache[key]
                if sp is None:
                    draw_placeholder(d, cxs[col], cy, MISSED if missed else name or "?")
                else:
                    img.alpha_composite(sp, (int(cxs[col] - sp.width / 2), int(cy - sp.height / 2)))
            nick_cy, nick_h = cy, max_h
            above = tombstone if dead else trophy if winner else spark if overdrive else None
            if above:                           # the nickname goes below it
                top = cy - max_h / 2
                img.alpha_composite(above, (int(cxs[1] - above.width / 2), int(top)))
                nick_h = max_h - above.height - 10
                nick_cy = top + max_h - nick_h / 2
            nick_color = (MISSED_GREY if missed else BLOOD_RED if dead else SHINY_RAINBOW if shiny
                          else WINNER_GOLD if winner else OVERDRIVE_VIOLET if overdrive else DARK_GREEN)
            nick_w = COL_W[1] - 2 * TEXT_MARGIN
            if is_static(nick):                 # the nickname on a silver plate
                nick_w, nick_h = nick_w - 2 * PLATE_PAD_X, nick_h - 2 * PLATE_PAD_Y
                _, lines, f, line_h = fit_text(d, clean_nick(nick), NICK_SIZE, nick_w, nick_h)
                text_w = max(d.textlength(line, font=f) for line in lines)
                draw_plate(img, cxs[1], nick_cy, text_w + 2 * PLATE_PAD_X,
                           line_h * (len(lines) - 1) + f.size * 1.2 + 2 * PLATE_PAD_Y)
            draw_fitted_text(d, cxs[1], nick_cy, clean_nick(nick), NICK_SIZE, nick_w, nick_h, nick_color, bold=True)
            draw_fitted_text(d, cxs[3], cy, loc, LOC_SIZE, COL_W[3] - 2 * TEXT_MARGIN, max_h,
                             TEXT_COLOR, bold=False)

    if leader:
        number, name = leader
        draw_vs_banner(img, 0, rows_h, W, VS_H, get_leader_image(number, name, run), name, number,
                       get_medal(run["game"], number, name), won=won and not wiped, ready=not wiped,
                       defeat=defeat)
        if wiped:
            draw_wiped(img, 0, rows_h, W, VS_H)
    if notes:
        band = Image.new("RGBA", (total_w, total_h), (0, 0, 0, 0))
        ImageDraw.Draw(band).rectangle((0, notes_y, total_w, notes_y + NOTE_H * len(notes) + NOTE_H // 3),
                                       fill=(20, 90, 55, 205))
        img.alpha_composite(band)
        d = ImageDraw.Draw(img)
        heading_y = notes_y + NOTE_H // 6 + NOTE_H / 2
        font = cached_font(NOTE_SIZE, True)
        d.text((total_w / 2, heading_y), notes[0], font=font, fill="white", anchor="mm")
        half = d.textlength(notes[0], font=font) / 2
        line_y = heading_y + NOTE_SIZE * 0.6
        d.line((total_w / 2 - half, line_y, total_w / 2 + half, line_y), fill="white", width=max(2, NOTE_SIZE // 14))
        for k, note in enumerate(notes[1:], 1):
            draw_fitted_text(d, total_w / 2, heading_y + NOTE_H * k, note, NOTE_SIZE, total_w - 2 * TEXT_MARGIN,
                             NOTE_H - 10, "white", bold=False)

    output = output_name
    os.makedirs(os.path.dirname(output), exist_ok=True)
    final = img.convert("RGB")
    retry_if_locked(lambda: final.save(output), output)
    print("\nDone:", output, img.size)
