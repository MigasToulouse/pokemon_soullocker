"""The VS banner with the gym leader, drawn under the table by gym_start."""
from __future__ import annotations

import math

from PIL import Image, ImageDraw

from ..core.naming import ordinal
from ..imaging import fit_in_circle, fit_sprite, vertical_gradient
from .style import CUT_YELLOW, EMBLEM_COLORS, MEDAL_SIZE
from .text import load_font

EMBLEM = MEDAL_SIZE + 70       # diameter of the medal's emblem


def medal_emblem(medal: Image.Image) -> Image.Image:
    """The medal on a dark disc with the same white and yellow outline as the cut."""
    k = 4                       # drawn bigger and scaled down, so the edges are smooth
    size = EMBLEM * k
    disc = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(disc)
    for margin, colour in ((0, "white"), (4, CUT_YELLOW), (9, "white")):
        d.ellipse((margin * k, margin * k, size - 1 - margin * k, size - 1 - margin * k), fill=colour)
    inner = size - 2 * 13 * k
    mask = Image.new("L", (inner, inner), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, inner - 1, inner - 1), fill=255)
    disc.paste(vertical_gradient(inner, inner, *EMBLEM_COLORS), (13 * k, 13 * k), mask)
    disc = disc.resize((EMBLEM, EMBLEM), Image.LANCZOS)
    medal = fit_sprite(medal, MEDAL_SIZE, MEDAL_SIZE)
    disc.alpha_composite(medal, ((EMBLEM - medal.width) // 2, (EMBLEM - medal.height) // 2))
    return disc


def draw_vs_banner(img: Image.Image, x0: int, y0: int, w: int, h: int, leader_img: Image.Image | None, leader_name: str,
                   number: int | None, medal: Image.Image | None = None) -> None:
    """number = None for the Elite Four. medal = image drawn as an emblem on the cut between both sides, or None."""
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
    db.line(cut_pts, fill=CUT_YELLOW, width=5, joint="curve")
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

    if medal is not None:
        img.alpha_composite(medal_emblem(medal), (int(x0 + split - EMBLEM / 2), int(y0 + bh / 2 - EMBLEM / 2)))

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
        sp = fit_in_circle(leader_img, round(2 * r), whole=number is None)     # never crosses the circle
        img.alpha_composite(sp, (int(cx - sp.width / 2), int(gcy - sp.height / 2)))
    name_font, rank_font = load_font(56), load_font(40)
    # the Elite Four has no number: only its name, in the middle of the text area
    d.text((cx, y1 - 70 if number else y1 - 45), leader_name, font=name_font, fill="white", anchor="ms",
           stroke_width=4, stroke_fill=(10, 10, 30))
    if number:
        d.text((cx, y1 - 22), f"{ordinal(number)} leader", font=rank_font, fill=(255, 210, 60), anchor="ms",
               stroke_width=4, stroke_fill=(10, 10, 30))
