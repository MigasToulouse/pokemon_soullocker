"""The strip across the top of every image, with the name of the game and, below it, a line: the level cap in box and
gym_start, what's left until in encounters."""
from __future__ import annotations

from PIL import Image, ImageDraw

from .style import CUT_YELLOW, LEVEL_CAP_H, LEVEL_CAP_SIZE, TEXT_MARGIN, TITLE_H, TITLE_SIZE
from .text import draw_fitted_text


def title_height(line: str | None = None) -> int:
    """Height of the title, which grows for the line below the name."""
    return TITLE_H + (LEVEL_CAP_H if line else 0)


def draw_title(img: Image.Image, name: str, line: str | None = None) -> None:
    """Draws the name of the game, and the line below it if there's one, on top of the image."""
    layer = Image.new("RGBA", (img.width, title_height(line)), (12, 55, 35, 235))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    draw_fitted_text(d, img.width / 2, TITLE_H / 2, name, TITLE_SIZE, img.width - 4 * TEXT_MARGIN,
                     TITLE_H - 2 * TEXT_MARGIN, "white")
    if line:
        draw_fitted_text(d, img.width / 2, TITLE_H + LEVEL_CAP_H * 0.35, line, LEVEL_CAP_SIZE,
                         img.width - 4 * TEXT_MARGIN, LEVEL_CAP_H * 0.7, CUT_YELLOW)
