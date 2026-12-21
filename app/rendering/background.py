"""Tiled grass background."""
from __future__ import annotations

import random

from PIL import Image


def grass_tile(scale: int = 5) -> Image.Image:
    """Pixel grass tile (original pattern, 16x16 pixels scaled up)."""
    rnd = random.Random(7)     # noqa: S311 (the same pattern every time, not for security)
    base, dark, mid, light = (88, 168, 72), (56, 128, 56), (72, 150, 64), (128, 200, 96)
    t = Image.new("RGB", (16, 16), base)
    px = t.load()
    for _ in range(26):
        px[rnd.randrange(16), rnd.randrange(16)] = mid
    for cx, cy in ((3, 5), (11, 3), (7, 12), (14, 11)):
        for dx, dy, c in ((0, 0, dark), (-1, 1, dark), (1, 1, dark), (0, -1, light), (-2, 2, dark), (2, 2, dark)):
            px[(cx + dx) % 16, (cy + dy) % 16] = c
    return t.resize((16 * scale, 16 * scale), Image.NEAREST)


def grass_background(w: int, h: int) -> Image.Image:
    """Image of that size, filled with the grass tile."""
    t = grass_tile()
    bg = Image.new("RGBA", (w, h))
    for y in range(0, h, t.height):
        for x in range(0, w, t.width):
            bg.paste(t, (x, y))
    return bg
