"""The stars around a shiny Pokémon, like the sparkle of the games when one appears."""
from __future__ import annotations

from functools import lru_cache
from math import cos, pi, radians, sin, sqrt
from typing import Sequence

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from .style import STAR_GAP, STAR_GOLD, STAR_SHADOW, STARS

SCALE = 4       # stars are drawn bigger and scaled down, so their edges are smooth
INNER = 0.56    # radius of the notches between the points, relative to the star's
LIGHT = (-0.42, -0.62, 0.66)        # towards the light: from the top left and the front, as in the sprites
HIGHLIGHT = (255, 244, 150)


def _mix(a: Sequence[float], b: Sequence[float], t: float) -> tuple[float, ...]:
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


@lru_cache(maxsize=None)
def star(radius: int) -> Image.Image:
    """Five-pointed star in the style of the Pokémon HOME sprites: a rounded, inflated shape with
    soft shading, a gentle shine and no drawn outline."""
    r = radius * SCALE
    size = 2 * r + 4 * SCALE
    c = size / 2
    corners = []
    for k in range(10):         # points and notches, starting at the top (the points lose length when rounded)
        a, d = pi / 2 + k * pi / 5, r * (1.14 if k % 2 == 0 else INNER)
        corners.append((c + d * cos(a), c - d * sin(a)))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).polygon(corners, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(r * 0.1)).point(lambda v: 255 if v > 127 else 0)    # round it

    # height of the inflated shape: blurring the mask leaves it high in the middle and low at the edge
    height = ImageChops.add(mask.filter(ImageFilter.GaussianBlur(r * 0.09)),
                            mask.filter(ImageFilter.GaussianBlur(r * 0.22)), scale=2)
    h, inside = height.load(), mask.load()
    im = Image.new("RGBA", (size, size), (*STAR_GOLD, 0))
    px = im.load()
    step = max(2, r // 18)
    slope = r / 255 * 1.5 / (2 * step)
    for y in range(step, size - step):
        for x in range(step, size - step):
            if not inside[x, y]:
                continue
            nx = (h[x - step, y] - h[x + step, y]) * slope
            ny = (h[x, y - step] - h[x, y + step]) * slope
            length = sqrt(nx * nx + ny * ny + 1)
            light = (nx * LIGHT[0] + ny * LIGHT[1] + LIGHT[2]) / length
            if light < 0.6:
                colour = _mix(STAR_GOLD, STAR_SHADOW, min(1, (0.6 - light) * 0.95))
            else:
                colour = _mix(STAR_GOLD, HIGHLIGHT, (light - 0.6) / 0.4 * 0.75)
            colour = _mix(colour, (255, 255, 255), max(0, light) ** 30 * 0.55)      # shine
            px[x, y] = (*(round(v) for v in colour), 255)
    im.putalpha(mask)
    return im.resize((round(size / SCALE),) * 2, Image.LANCZOS)


def add_sparkles(sprite: Image.Image, max_w: int, max_h: int) -> Image.Image:
    """The sprite centred on a max_w x max_h canvas, with the STARS around it. Each star goes
    outwards in its direction until it's STAR_GAP away from the sprite (or as far as the canvas allows)."""
    canvas = Image.new("RGBA", (max_w, max_h), (0, 0, 0, 0))
    canvas.alpha_composite(sprite, ((max_w - sprite.width) // 2, (max_h - sprite.height) // 2))
    solid = canvas.getchannel("A").point(lambda a: 255 if a > 40 else 0)
    stars = []
    for angle, radius in STARS:
        im = star(radius)
        dx, dy = cos(radians(angle)), -sin(radians(angle))
        best = None         # (sprite pixels too close to the star, position)
        for dist in range(0, max(max_w, max_h), 2):
            x = int(min(max(max_w / 2 + dx * dist - im.width / 2, 0), max_w - im.width))
            y = int(min(max(max_h / 2 + dy * dist - im.height / 2, 0), max_h - im.height))
            near = solid.crop((x - STAR_GAP, y - STAR_GAP, x + im.width + STAR_GAP, y + im.height + STAR_GAP))
            overlap = near.histogram()[255]
            if best is None or overlap < best[0]:
                best = (overlap, (x, y))
        stars.append((im, best[1]))
    for im, position in stars:
        canvas.alpha_composite(im, position)
    return canvas
