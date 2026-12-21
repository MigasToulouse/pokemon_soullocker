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
                     color: str | Color, bold: bool = True, anchor: str = "mm", separator: str = " ") -> None:
    """Draws txt centred on (cx, cy), or starting at cx with anchor "lm", without exceeding max_w x max_h.
    Uses the largest possible size (<= max_size); splits into 2 lines, at a separator, if that allows a bigger size."""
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
    if best is None:
        best = (10, [txt], cached_font(10, bold), 12)
    size, lines, f, line_h = best
    y = cy - line_h * (len(lines) - 1) / 2
    for line in lines:
        d.text((cx, y), line, font=f, fill=color, anchor=anchor)
        y += line_h


def draw_baseline_text(d: ImageDraw.ImageDraw, cx: float, baseline_y: float, txt: str, f: Font,
                       color: str | Color) -> None:
    """Text centred horizontally and sitting on baseline_y."""
    d.text((cx, baseline_y), txt, font=f, fill=color, anchor="ms")
