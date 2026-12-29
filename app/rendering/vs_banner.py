"""The VS banner with the gym leader, drawn under the table by gym_start ("Get Ready!" under the VS) and gym_finish
(the leader in greyscale, with "Victory!" across it)."""
from __future__ import annotations

import math

from PIL import Image, ImageDraw

from ..core.naming import ordinal
from ..core.settings import CRACKED_IMG, LAUREL_IMG
from ..core.static import static_image
from ..imaging import Color, fit, fit_in_circle, fit_sprite, greyscale, vertical_gradient
from .style import CUT_YELLOW, EMBLEM_COLORS, MEDAL_SIZE
from .text import load_font

EMBLEM = MEDAL_SIZE + 70       # diameter of the medal's emblem
GET_READY, VICTORY, DEFEAT = "Get Ready!", "Victory!", "Defeat!"
DEFEAT_SILVER = (255, 255, 255), (140, 150, 170)     # "Defeat!", top and bottom
VS_GRADIENT = ((255, 250, 170), (255, 150, 20))
VICTORY_FILL = (255, 205, 40)  # solid, so it reads well over the leader
SHEAR = 0.22                   # how much the power letters lean


def power_text(text: str, size: int, top: Color, bottom: Color, box: tuple[int, int] | None = None,
               stroke: int = 14) -> Image.Image:
    """Slanted letters filled from top to bottom colour (the same for a solid fill), with a dark outline and a drop
    shadow, like the VS. box = the size of the image, or else just what the text needs."""
    font = load_font(size)
    if box is None:
        width = font.getlength(text)
        box = (int(width + SHEAR * size * 1.6 + 2 * stroke + 40), int(size * 1.6))
    tw, th = box
    txt_mask = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(txt_mask).text((tw // 2, th // 2), text, font=font, fill=255, anchor="mm")
    outline = Image.new("L", (tw, th), 0)
    ImageDraw.Draw(outline).text((tw // 2, th // 2), text, font=font, fill=255, anchor="mm",
                                 stroke_width=stroke, stroke_fill=255)
    shear = (1, SHEAR, -SHEAR * th / 2, 0, 1, 0)
    txt_mask = txt_mask.transform((tw, th), Image.AFFINE, shear, Image.BICUBIC)
    outline = outline.transform((tw, th), Image.AFFINE, shear, Image.BICUBIC)
    shadow = round(stroke * 8 / 7)
    letters = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    letters.paste((0, 0, 0, 110), (shadow, shadow), outline)            # drop shadow
    letters.paste((25, 15, 40, 255), (0, 0), outline)                   # dark outline
    letters.paste(vertical_gradient(tw, th, top, bottom), (0, 0), txt_mask)
    return letters


def fitted_power_text(text: str, max_size: int, max_w: float, top: Color, bottom: Color) -> Image.Image:
    """power_text at the largest size up to max_size whose letters fit in max_w."""
    for size in range(max_size, 20, -4):
        letters = power_text(text, size, top, bottom, stroke=max(6, size // 10))
        if letters.getbbox()[2] - letters.getbbox()[0] <= max_w:
            return letters
    return letters


def _ring(k: int) -> Image.Image:
    """The white and yellow outline of the emblem, like the cut's, drawn k times bigger."""
    size = EMBLEM * k
    disc = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(disc)
    for margin, colour in ((0, "white"), (4, CUT_YELLOW), (9, "white")):
        d.ellipse((margin * k, margin * k, size - 1 - margin * k, size - 1 - margin * k), fill=colour)
    return disc


def pokeball_cover() -> Image.Image:
    """A plain Poké Ball in the emblem's ring, covering the medal before the gym (gym_start): once it's won
    (gym_finish), the medal is there instead."""
    k = 4                       # drawn bigger and scaled down, so the edges are smooth
    disc = _ring(k)
    size = disc.width
    inner = size - 2 * 13 * k
    ball = Image.new("RGBA", (inner, inner), (0, 0, 0, 0))
    d = ImageDraw.Draw(ball)
    d.ellipse((0, 0, inner - 1, inner - 1), fill=(25, 25, 30))                      # the black edge
    edge = 5 * k
    d.pieslice((edge, edge, inner - 1 - edge, inner - 1 - edge), 180, 360, fill=(220, 30, 40))
    d.pieslice((edge, edge, inner - 1 - edge, inner - 1 - edge), 0, 180, fill=(245, 245, 245))
    band, c = 7 * k, inner / 2
    d.rectangle((0, c - band, inner, c + band), fill=(25, 25, 30))                    # the band across
    button = ((0.2, (25, 25, 30)), (0.14, (245, 245, 245)), (0.08, (210, 210, 210)))
    for share, colour in button:
        radius = inner * share
        d.ellipse((c - radius, c - radius, c + radius, c + radius), fill=colour)        # the button
    mask = Image.new("L", (inner, inner), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, inner - 1, inner - 1), fill=255)
    disc.paste(ball, (13 * k, 13 * k), mask)
    return disc.resize((EMBLEM, EMBLEM), Image.LANCZOS)


def static_picture(name: str, max_w: int, max_h: int) -> Image.Image | None:
    """An image of app/static/images as big as fits in max_w x max_h, or None if it's missing."""
    path = static_image(name)
    if not path:
        return None
    with Image.open(path) as im:
        return fit(im.convert("RGBA"), max_w, max_h)


def medal_emblem(medal: Image.Image) -> Image.Image:
    """The medal on a dark disc with the same white and yellow outline as the cut."""
    k = 4                       # drawn bigger and scaled down, so the edges are smooth
    disc = _ring(k)
    size = disc.width
    inner = size - 2 * 13 * k
    mask = Image.new("L", (inner, inner), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, inner - 1, inner - 1), fill=255)
    disc.paste(vertical_gradient(inner, inner, *EMBLEM_COLORS), (13 * k, 13 * k), mask)
    disc = disc.resize((EMBLEM, EMBLEM), Image.LANCZOS)
    medal = fit_sprite(medal, MEDAL_SIZE, MEDAL_SIZE)
    disc.alpha_composite(medal, ((EMBLEM - medal.width) // 2, (EMBLEM - medal.height) // 2))
    return disc


def draw_vs_banner(img: Image.Image, x0: int, y0: int, w: int, h: int, leader_img: Image.Image | None, leader_name: str,
                   number: int | None, medal: Image.Image | None = None, won: bool = False,
                   ready: bool = True, defeat: bool = False) -> None:
    """number = None for the Elite Four. medal = image drawn as an emblem on the cut between both sides, or None.
    won = after the gym (gym_finish): the leader in greyscale with "Victory!" across it; before it, "Get Ready!"
    under the VS. ready=False leaves "Get Ready!" out (gym_finish, when the run is wiped).
    defeat = the gym was lost (gym_finish): "Defeat!" under the VS, a broken Poké Ball over the medal and the laurel
    of the winner around the leader."""
    m = 8
    x1, y1 = x0 + w - m, y0 + h - m
    x0, y0 = x0 + m, y0 + m
    bw, bh = x1 - x0, y1 - y0
    split = int(bw * 0.48)          # where the diagonal cut sits (top edge)
    slant = 110                     # how much the cut leans

    # --- two-tone background split by a lightning-shaped cut ---
    mask = Image.new("L", (bw, bh), 0)                   # rounded banner shape
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, bw - 1, bh - 1), 26, fill=255)
    steps = 7
    cut_pts = []
    for i in range(steps + 1):
        t = i / steps
        zig = (22 if i % 2 else -22) if 0 < i < steps else 0
        cut_pts.append((split + slant - 2 * slant * t + zig, bh * t))
    cut = Image.new("L", (bw, bh), 0)
    ImageDraw.Draw(cut).polygon([(0, 0)] + cut_pts + [(0, bh)], fill=255)

    left = vertical_gradient(bw, bh, (255, 140, 40), (200, 30, 40))
    vs_cx, vs_cy = split // 2 + 10, bh // 2 - (0 if won else 50)       # up, to leave room for "Get Ready!"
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
    db.line(cut_pts, fill=CUT_YELLOW, width=5, joint="curve")
    banner.putalpha(mask)
    img.alpha_composite(banner, (x0, y0))


    # --- the "VS" letters: slanted, gradient fill, outline and shadow ---
    vs = power_text("VS", 230, *VS_GRADIENT, box=(600, 360))
    img.alpha_composite(vs, (int(x0 + vs_cx - vs.width / 2), int(y0 + vs_cy - vs.height / 2)))
    if ready and not won:           # under the VS, in the part left of the cut at the bottom
        bottom_cut = split - slant
        ready = fitted_power_text(DEFEAT, 96, bottom_cut - 50, *DEFEAT_SILVER) if defeat else \
            fitted_power_text(GET_READY, 96, bottom_cut - 50, *VS_GRADIENT)
        box = ready.getbbox()
        img.alpha_composite(ready, (int(x0 + bottom_cut / 2 - (box[0] + box[2]) / 2),
                                    int(y1 - 30 - box[3])))

    # on the cut: the medal won, or before the gym a Poké Ball covering it (the Elite Four has no medal)
    emblem = (medal_emblem(medal) if medal is not None else None) if won else \
        (static_picture(CRACKED_IMG, EMBLEM, EMBLEM) if defeat else pokeball_cover()) if number is not None else None
    if emblem is not None:
        img.alpha_composite(emblem, (int(x0 + split - EMBLEM / 2), int(y0 + bh / 2 - EMBLEM / 2)))

    # --- leader image + texts on the right ---
    right_x0 = x0 + split + slant
    right_w = x1 - right_x0
    text_area = 130
    cx = right_x0 + right_w / 2
    d = ImageDraw.Draw(img)
    r = min(right_w, bh - text_area) / 2 - 10
    gcy = y0 + (bh - text_area) / 2 + 10
    if leader_img is not None:
        glow = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse((cx - x0 - r, gcy - y0 - r, cx - x0 + r, gcy - y0 + r),
                                     fill=(255, 255, 255, 45))
        img.alpha_composite(glow, (x0, y0))
        sp = fit_in_circle(leader_img, round(2 * r), whole=number is None)     # never crosses the circle
        if won:
            sp = greyscale(sp)
        img.alpha_composite(sp, (int(cx - sp.width / 2), int(gcy - sp.height / 2)))
    if defeat:                      # the winner's laurel, from the top of the circle down to the name
        laurel = static_picture(LAUREL_IMG, right_w, bh - 120)
        if laurel is not None:
            img.alpha_composite(laurel, (int(cx - laurel.width / 2), int(gcy - r - 10)))
    if won:                         # across the leader, readable over the image
        victory = fitted_power_text(VICTORY, 150, right_w - 30, VICTORY_FILL, VICTORY_FILL)
        box = victory.getbbox()
        img.alpha_composite(victory, (int(cx - (box[0] + box[2]) / 2), int(gcy - (box[1] + box[3]) / 2)))
    name_font, rank_font = load_font(56), load_font(40)
    # the Elite Four has no number: only its name, in the middle of the text area
    d.text((cx, y1 - 70 if number else y1 - 45), leader_name, font=name_font, fill="white", anchor="ms",
           stroke_width=4, stroke_fill=(10, 10, 30))
    if number:
        d.text((cx, y1 - 22), f"{ordinal(number)} leader", font=rank_font, fill=(255, 210, 60), anchor="ms",
               stroke_width=4, stroke_fill=(10, 10, 30))
