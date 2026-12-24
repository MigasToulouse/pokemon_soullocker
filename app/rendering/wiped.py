"""The "Wiped! Game over" stamp, drawn by gym_finish over the VS banner when no pair can fight any more."""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageFilter

from ..imaging import greyscale
from .style import WIPED_INK, WIPED_OPACITY, WIPED_OUTLINE, WIPED_SHADOW, WIPED_TILT
from .text import cached_font

TEXTS = ("WIPED!", "GAME OVER")


def stamp(w: int, h: int) -> Image.Image:
    """A white see-through plate with a double red border and both lines in red, as big as fits in w x h."""
    plate = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(plate)
    border = max(4, h // 20)
    d.rounded_rectangle((0, 0, w - 1, h - 1), border * 3 // 2, fill=(255, 255, 255, WIPED_OPACITY),
                        outline=WIPED_INK, width=border)
    inner = border * 2
    d.rounded_rectangle((inner, inner, w - 1 - inner, h - 1 - inner), border, outline=WIPED_INK,
                        width=max(2, border // 3))
    for text, share, y in ((TEXTS[0], 0.42, 0.40), (TEXTS[1], 0.24, 0.74)):
        size = int(h * share)
        font = cached_font(size, True)
        while size > 10 and d.textlength(text, font=font) > w - 4 * inner:
            size -= 4
            font = cached_font(size, True)
        d.text((w / 2, h * y), text, font=font, fill=WIPED_INK, anchor="mm", stroke_width=max(2, size // 50),
               stroke_fill=WIPED_OUTLINE)
    return plate


def draw_wiped(img: Image.Image, x0: int, y0: int, w: int, h: int) -> None:
    """Greys the box (the VS banner) and puts the stamp across it, leaning, with a soft shadow below."""
    box = (x0, y0, x0 + w, y0 + h)
    img.paste(greyscale(img.crop(box)), box[:2])
    plate = stamp(int(w * 0.9), int(h * 0.8))
    pad = h // 8
    shadow = Image.new("L", (plate.width + 2 * pad, plate.height + 2 * pad), 0)
    shadow.paste(plate.getchannel("A").point(lambda a: 200 if a else 0), (pad + h // 30, pad + h // 25))
    layer = Image.new("RGBA", shadow.size, WIPED_SHADOW + (0,))
    layer.putalpha(shadow.filter(ImageFilter.GaussianBlur(h // 30)))
    layer.alpha_composite(plate, (pad, pad))
    layer = layer.rotate(WIPED_TILT, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(layer, (max(0, x0 + (w - layer.width) // 2), max(0, y0 + (h - layer.height) // 2)))
