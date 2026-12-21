"""The strip across the top of every image, with the name of the game and, in box and gym modes, the level cap."""
from __future__ import annotations

from PIL import Image, ImageDraw

from .style import CUT_YELLOW, LEVEL_CAP_H, LEVEL_CAP_SIZE, TEXT_MARGIN, TITLE_H, TITLE_SIZE
from .text import draw_fitted_text, load_font


def title_height(level_cap: int | None = None) -> int:
    """Height of the title, which has another line for the level cap."""
    return TITLE_H + (LEVEL_CAP_H if level_cap else 0)


def draw_title(img: Image.Image, name: str, level_cap: int | None = None) -> None:
    """Draws the name of the game, and the level cap if there's one, on top of the image."""
    layer = Image.new("RGBA", (img.width, title_height(level_cap)), (12, 55, 35, 235))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    draw_fitted_text(d, img.width / 2, TITLE_H / 2, name, TITLE_SIZE, img.width - 4 * TEXT_MARGIN,
                     TITLE_H - 2 * TEXT_MARGIN, "white")
    if level_cap:
        d.text((img.width / 2, TITLE_H + LEVEL_CAP_H * 0.35), f"Lvl cap {level_cap}", font=load_font(LEVEL_CAP_SIZE),
               fill=CUT_YELLOW, anchor="mm")
