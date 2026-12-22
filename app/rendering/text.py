"""Fonts and text drawing."""
from __future__ import annotations

from typing import Union

from PIL import ImageDraw, ImageFont

from ..imaging import Color

Font = Union[ImageFont.FreeTypeFont, ImageFont.ImageFont]


def load_font(size: int, bold: bool = True) -> Font:
    """The first of the usual fonts of Windows, Linux and macOS that there is."""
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


_fonts: dict[tuple[int, bool], Font] = {}


def cached_font(size: int, bold: bool) -> Font:
    if (size, bold) not in _fonts:
        _fonts[(size, bold)] = load_font(size, bold)
    return _fonts[(size, bold)]


def draw_fitted_text(d: ImageDraw.ImageDraw, cx: float, cy: float, txt: str, max_size: int, max_w: float, max_h: float,
                     color: str | Color | list[Color], bold: bool = True,
                     anchor: str = "mm", separator: str = " ") -> None:
    """Draws txt centred on (cx, cy), or starting at cx with anchor "lm", without exceeding max_w x max_h.
    Uses the largest possible size (<= max_size); splits into 2 lines, at a separator, if that allows a bigger size.
    A list of colours paints the letters in turn (a rainbow), centred."""
    _, lines, f, line_h = fit_text(d, txt, max_size, max_w, max_h, bold, separator)
    y = cy - line_h * (len(lines) - 1) / 2
    for line in lines:
        if isinstance(color, list):
            x = cx - d.textlength(line, font=f) / 2
            for k, letter in enumerate(line):
                d.text((x, y), letter, font=f, fill=color[k % len(color)], anchor="lm")
                x += d.textlength(letter, font=f)
        else:
            d.text((cx, y), line, font=f, fill=color, anchor=anchor)
        y += line_h


def fit_text(d: ImageDraw.ImageDraw, txt: str, max_size: int, max_w: float, max_h: float, bold: bool = True,
             separator: str = " ") -> tuple[int, list[str], Font, int]:
    """The largest size (<= max_size) at which txt fits in max_w x max_h, in 1 line or 2 split at a separator:
    (size, lines, font, line height)."""
    words = [word for word in txt.split(separator) if word]
    options = [[txt]]
    for k in range(1, len(words)):
        options.append([separator.join(words[:k]) + separator.rstrip(), separator.join(words[k:])])
    best = None
    for lines in options:
        for size in range(max_size, 9, -1):
            f = cached_font(size, bold)
            line_h = int(size * 1.15)
            widths = [d.textlength(line, font=f) for line in lines]
            height = line_h * (len(lines) - 1) + size
            if max(widths) <= max_w and height <= max_h:
                # at equal size, a single line is preferred
                if best is None or size > best[0]:
                    best = (size, lines, f, line_h)
                break
    return best or (10, [txt], cached_font(10, bold), 12)


def draw_baseline_text(d: ImageDraw.ImageDraw, cx: float, baseline_y: float, txt: str, f: Font,
                       color: str | Color) -> None:
    """Text centred horizontally and sitting on baseline_y."""
    d.text((cx, baseline_y), txt, font=f, fill=color, anchor="ms")
