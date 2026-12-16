"""Tiled grass background."""
import os
import random

from PIL import Image

from ..settings import GRASS_IMG, STATIC


def grass_tile(scale=5):
    """Pixel grass tile (original pattern, 16x16 pixels scaled up)."""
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
    path = os.path.join(STATIC, GRASS_IMG)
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
