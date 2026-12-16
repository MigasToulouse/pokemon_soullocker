"""The Soullocke table: Pokémon 1 | Nickname | Pokémon 2 | Location (box and gym modes)."""
import os
import time

from PIL import Image, ImageDraw

from ..data.assets import get_leader_image, get_sprite, prefetch_sprites, static_image
from ..data import run_config
from ..imaging import fit, fit_sprite
from ..pairs import MISSED, clean_nick, is_dead
from ..settings import CENTER_IMG, POKEBALL_IMG, ROOT, TOMBSTONE_IMG, TRAINER_SPRITES
from .background import grass_background
from .style import (BLOCK_GAP, BLOOD_RED, COL_W, DARK_GREEN, HEADER_H, LOC_SIZE, MISSED_GREY, NICK_SIZE,
                    ROW_H, ROWS_PER_BLOCK, SPRITE_BOX, TEXT_COLOR, TEXT_MARGIN, VS_H, W)
from .text import cached_font, draw_baseline_text, draw_fitted_text, load_font
from .vs_banner import draw_vs_banner


def load_icon(filename):
    path = static_image(filename)
    if path is None:
        print(f"Missing resources/static/{filename} - that header will have no icon")
        return None
    im = Image.open(path).convert("RGBA")
    if im.width < 64:   # small pixel-art sprite: scale up without blurring
        k = max(1, 96 // im.width)
        im = im.resize((im.width * k, im.height * k), Image.NEAREST)
    return im


def draw_placeholder(d, cx, cy, name):
    s = SPRITE_BOX - 40
    d.rounded_rectangle((cx - s/2, cy - s/2, cx + s/2, cy + s/2), 24,
                        outline=(170, 200, 180), width=3, fill=(248, 252, 249))
    d.text((cx, cy), name.rstrip("*") + (" ★" if name.endswith("*") else ""),
           font=cached_font(24, True), fill=(120, 150, 130), anchor="mm")


def render(rows, output_name, leader=None):
    """Draws rows (blocks of ROWS_PER_BLOCK side by side) and saves them as output_name
    (relative to the project folder). leader = (number, name) adds the VS banner below."""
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
    run = run_config.load()
    players = run["players"]
    trainers = {}
    for col, player in ((0, players[0]), (2, players[1])):
        path = os.path.join(TRAINER_SPRITES, player["image"])
        if os.path.exists(path):
            im0 = Image.open(path).convert("RGBA")
            if im0.getpixel((0, 0))[3] == 255:          # opaque edges (e.g. a screenshot): trim the border
                im0 = im0.crop((4, 4, im0.width - 4, im0.height - 4))
            trainers[col] = fit_sprite(im0, COL_W[col] - 30, image_area[1] - image_area[0])
        else:
            print(f"Missing resources/sprites/trainers/{player['image']} - {player['name']} will have no image")
    icons = {1: load_icon(POKEBALL_IMG), 3: load_icon(CENTER_IMG)}
    icons = {c: fit(ic, 210, 170) for c, ic in icons.items() if ic is not None}
    prefetch_sprites(name for row in rows if row[1] != MISSED and not is_dead(row[1]) for name in (row[0], row[2]))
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
                        path = static_image(TOMBSTONE_IMG)
                        cache[name] = Image.open(path).convert("RGBA") if path else None
                    else:
                        cache[name] = get_sprite(name)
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
        draw_vs_banner(img, 0, rows_h, W, VS_H, get_leader_image(number, name, run), name, number)

    output = os.path.join(ROOT, output_name)
    os.makedirs(os.path.dirname(output), exist_ok=True)
    final = img.convert("RGB")
    try:
        final.save(output)
    except PermissionError:
        # the output file is open in another program (viewer, editor...) or is read-only
        stem, ext = os.path.splitext(output_name)
        output = os.path.join(ROOT, time.strftime(f"{stem}_%Y%m%d_%H%M%S{ext}"))
        print(f"{output_name} is locked (open in another program?). Saving as", os.path.basename(output))
        final.save(output)
    print("Done:", output, img.size)
