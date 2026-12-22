"""Generic image operations: background removal, cropping and scaling."""
from __future__ import annotations

from collections import deque
from math import cos, radians, sin
from typing import Tuple

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

from .core.log import log

Color = Tuple[int, ...]                             # RGB or RGBA
Point = Tuple[float, float]
Placed = Tuple[Tuple[int, int], Tuple[int, int]]    # (size, top left corner)

_rembg_session = None


def check_image(path: str) -> None:
    """Raises if the downloaded file isn't an image (an error page, for example) or is too big to be a real one: an
    image made to fill the memory when it's opened (a decompression bomb)."""
    with Image.open(path) as im:            # Pillow itself refuses one more than twice the size
        if im.width * im.height > Image.MAX_IMAGE_PIXELS:
            raise ValueError(f"{im.width}x{im.height} pixels is too big for an image of the program")
        im.verify()


def remove_background_ai(im: Image.Image) -> Image.Image | None:
    """Background removal with the rembg AI model, if it's installed (install_dependencies offers it).
    Returns None if rembg isn't available."""
    global _rembg_session
    try:
        from rembg import new_session, remove
    except ImportError:
        return None
    try:
        if _rembg_session is None:
            print("\n  (rembg is removing backgrounds; the first time it downloads its model, which takes a while)")
            _rembg_session = new_session("isnet-general-use")
        return remove(im.convert("RGBA"), session=_rembg_session).convert("RGBA")
    except Exception as e:
        log.exception("rembg failed")
        print("  rembg failed, using the simple method:", e)
        return None


def remove_background(im: Image.Image, tolerance: int = 10) -> Image.Image:
    """Makes the background transparent.

    Images whose border is already transparent are returned as they are. Otherwise the rembg
    AI model is used if installed: it tells the object apart from the background by its shape,
    so it also works for white objects on white backgrounds (like the Poké Ball) and removes
    shadows. Without rembg, a simple colour method is used: the colour that fills most of the
    border is removed from the edges inwards, and the edge of what's left is smoothed so no
    halo remains. That method can't separate parts of the object that have exactly the
    background colour."""
    im = im.convert("RGBA")
    w, h = im.size
    px = im.load()
    border = [(x, 0) for x in range(w)] + [(x, h - 1) for x in range(w)] + \
             [(0, y) for y in range(h)] + [(w - 1, y) for y in range(h)]
    if sum(px[p][3] < 20 for p in border) > len(border) // 2:
        return im

    ai = remove_background_ai(im)
    if ai is not None:
        return ai

    counts = {}
    for p in border:
        r, g, b, a = px[p]
        key = (r // 16, g // 16, b // 16)
        counts[key] = counts.get(key, 0) + 1
    q = max(counts, key=counts.get)
    picks = [px[p] for p in border if (px[p][0] // 16, px[p][1] // 16, px[p][2] // 16) == q]
    bg = tuple(sum(c[i] for c in picks) // len(picks) for i in range(3))

    def diff(c: Color) -> int:
        return max(abs(c[0] - bg[0]), abs(c[1] - bg[1]), abs(c[2] - bg[2]))

    removed = bytearray(w * h)
    queue = deque()
    for x, y in border:
        if px[x, y][3] < 20 or diff(px[x, y]) <= tolerance:
            removed[y * w + x] = 1
            queue.append((x, y))
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not removed[ny * w + nx]:
                n = px[nx, ny]
                if n[3] < 20 or diff(n) <= tolerance:
                    removed[ny * w + nx] = 1
                    queue.append((nx, ny))

    # smooth edge: pixels touching the removed area get partial transparency and the
    # background colour is taken out of them (no white/grey halo)
    soft = 4 * tolerance
    for y in range(h):
        for x in range(w):
            if removed[y * w + x]:
                px[x, y] = (0, 0, 0, 0)
    for y in range(h):
        for x in range(w):
            if removed[y * w + x]:
                continue
            if not any(0 <= nx < w and 0 <= ny < h and removed[ny * w + nx]
                       for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))):
                continue
            c = px[x, y]
            d = diff(c)
            if d >= soft:
                continue
            a = max(0.2, d / soft)
            px[x, y] = tuple(max(0, min(255, round((c[k] - (1 - a) * bg[k]) / a))) for k in range(3)) \
                + (round(255 * a),)
    return im


def trim(im: Image.Image) -> Image.Image:
    """Without the transparent margins."""
    bbox = im.getchannel("A").getbbox()
    return im.crop(bbox) if bbox else im


def greyscale(im: Image.Image) -> Image.Image:
    """Greyscale version that keeps the transparency."""
    return im.convert("RGBA").convert("LA").convert("RGBA")


def gold_scale(im: Image.Image, dark: Color, middle: Color, light: Color) -> Image.Image:
    """Version in shades of gold that keeps the transparency. The tones are RGB colours."""
    im = im.convert("RGBA")
    gold = ImageOps.colorize(im.convert("L"), dark, light, mid=middle).convert("RGBA")
    gold.putalpha(im.getchannel("A"))
    return gold


def outline(im: Image.Image, colour: Color, width: int, glow: int) -> Image.Image:
    """The image with a glowing line of colour around its shape, width pixels thick and glow pixels of glow around it,
    on a canvas grown to hold them."""
    pad = width + 2 * glow
    out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    out.alpha_composite(im, (pad, pad))
    shape = out.getchannel("A").point(lambda a: 255 if a > 60 else 0)
    ring = ImageChops.subtract(shape.filter(ImageFilter.MaxFilter(2 * width + 1)), shape)
    halo = ring.filter(ImageFilter.GaussianBlur(glow)).point(lambda a: min(255, a * 2)) if glow else ring
    lighter = tuple(min(255, c + 90) for c in colour[:3])
    result = Image.new("RGBA", out.size, tuple(colour[:3]) + (0,))
    result.putalpha(halo)
    line = Image.new("RGBA", out.size, lighter + (0,))
    line.putalpha(ring)
    result.alpha_composite(line)
    result.alpha_composite(out)
    return result


def fit(im: Image.Image, max_w: int, max_h: int) -> Image.Image:
    """As big as it fits in that space, without its transparent margins or changing its proportions."""
    im = trim(im)
    scale = min(max_w / im.width, max_h / im.height)
    return im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)


def fit_sprite(im: Image.Image, max_w: int, max_h: int) -> Image.Image:
    """Like fit(), but small pixel-art images are scaled by whole steps so they stay sharp."""
    im = trim(im)
    if im.width * 2 <= max_w and im.height * 2 <= max_h:
        k = int(min(max_w / im.width, max_h / im.height))
        return im.resize((im.width * k, im.height * k), Image.NEAREST)
    return fit(im, max_w, max_h)


def compose_row(images: list[Image.Image], height: int, gap: int = 20) -> Image.Image:
    """Puts the images side by side on a transparent canvas, all scaled to the same height."""
    parts = []
    for im in images:
        im = trim(im)
        method = Image.NEAREST if im.height < height else Image.LANCZOS    # pixel art stays sharp
        parts.append(im.resize((max(1, round(im.width * height / im.height)), height), method))
    canvas = Image.new("RGBA", (sum(p.width for p in parts) + gap * (len(parts) - 1), height), (0, 0, 0, 0))
    x = 0
    for p in parts:
        canvas.alpha_composite(p, (x, 0))
        x += p.width + gap
    return canvas


def vertical_gradient(w: int, h: int, top: Color, bottom: Color) -> Image.Image:
    g = Image.new("RGBA", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        g.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,))
    return g.resize((w, h))


# ---------- inside a circle (VS banner) ----------
def _largest_inside(im: Image.Image, area: Image.Image, spots: list[Point], max_h: float) -> Placed | None:
    """(size, top left corner) of im as big as possible (up to max_h high) with every visible pixel inside
    area (a mask) and its middle at one of spots, the first ones preferred. Worked out by trying."""
    alpha = im.getchannel("A").point(lambda a: 255 if a > 60 else 0)
    outside = ImageChops.invert(area)
    x0, y0, x1, y1 = area.getbbox()

    def place(scale: float) -> Placed | None:
        size = (max(1, round(im.width * scale)), max(1, round(im.height * scale)))
        shape = alpha.resize(size, Image.BILINEAR).point(lambda a: 255 if a > 60 else 0)
        for cx, cy in spots:
            x, y = round(cx - size[0] / 2), round(cy - size[1] / 2)
            if x < x0 or y < y0 or x + size[0] > x1 or y + size[1] > y1:
                continue
            if ImageChops.multiply(shape, outside.crop((x, y, x + size[0], y + size[1]))).getbbox() is None:
                return size, (x, y)
        return None

    low, high, best = 0, min((x1 - x0) / im.width, (y1 - y0) / im.height, max_h / im.height), None
    for _ in range(8):
        scale = (low + high) / 2
        found = place(scale)
        if found:
            low, best = scale, found
        else:
            high = scale
    return best


def fit_in_circle(im: Image.Image, diameter: int, whole: bool = False) -> Image.Image:
    """Transparent square of that diameter with im as big as possible and no visible pixel outside the circle.
    It's moved a little off the centre if that lets it be bigger. whole = im is already drawn for the circle
    (the Elite Four's wheel): it's only resized, unless it crosses it."""
    work = 240                              # the size and position are worked out on a small mask
    if whole and im.width == im.height:
        outside = Image.new("L", (work, work), 255)
        ImageDraw.Draw(outside).ellipse((-1, -1, work, work), fill=0)      # its lines end right at the edge
        shape = im.getchannel("A").resize((work, work), Image.BILINEAR).point(lambda a: 255 if a > 60 else 0)
        if ImageChops.multiply(shape, outside).getbbox() is None:
            return im.resize((diameter, diameter), Image.LANCZOS)
    im = trim(im)
    area = Image.new("L", (work, work), 0)
    ImageDraw.Draw(area).ellipse((4, 4, work - 5, work - 5), fill=255)     # a little space to the edge
    middle, shift = work / 2, range(-20, 21, 2)
    spots = sorted(((middle + x, middle + y) for x in shift for y in shift),
                   key=lambda p: (p[0] - middle) ** 2 + (p[1] - middle) ** 2)
    canvas = Image.new("RGBA", (diameter, diameter), (0, 0, 0, 0))
    found = _largest_inside(im, area, spots, work)
    if found:
        k = diameter / work
        (w, h), (x, y) = found
        size = (max(1, round(w * k)), max(1, round(h * k)))
        if size[0] > im.width:              # pixel art: enlarged by whole steps first, so it stays sharp
            step = -(-size[0] // im.width)
            im = im.resize((im.width * step, im.height * step), Image.NEAREST)
        canvas.alpha_composite(im.resize(size, Image.LANCZOS), (round(x * k), round(y * k)))
    return canvas


# ---------- wheel (Elite Four) ----------
WHEEL_INNER = 0.42          # radius of the centre circle, relative to the wheel's
WHEEL_MAX_H = 0.68          # highest image around it, also relative, so they're all similar in size
WHEEL_ZIGZAG = 4.0          # how far the lines between sectors zigzag (the wheel is 240 wide)
WHEEL_LINE = 3.6            # their width
WHEEL_OUTLINE = 0.8         # width of their black outline


def _zigzag(middle: float, angle: float, start: float, end: float) -> list[Point]:
    """Points of a zigzag line from radius start to end, like the cut of the VS banner."""
    along, across = (cos(radians(angle)), sin(radians(angle))), (-sin(radians(angle)), cos(radians(angle)))
    points = []
    steps = 4
    for n in range(steps + 1):
        radius = start + (end - start) * n / steps
        zig = (WHEEL_ZIGZAG if n % 2 else -WHEEL_ZIGZAG) if 0 < n < steps else 0
        points.append((middle + radius * along[0] + zig * across[0], middle + radius * along[1] + zig * across[1]))
    return points


def compose_wheel(images: list[Image.Image], centre: Image.Image | None, size: int, line: Color, edge: Color,
                  fill: list[Color]) -> Image.Image:
    """Square image of a wheel: centre in the inner circle and the images around it, each in an equal sector,
    clockwise from the top, with zigzag lines between them. line and edge = colours of the lines and of
    their outline. fill = colours at the top and bottom of the inner circle. The outer circle isn't drawn:
    it's the one in the VS banner. centre can be None."""
    work = 240                              # sizes and positions are worked out on a small mask
    r, k = work / 2, size / work
    count = max(1, len(images))
    gap = 5                                 # space between the sprites and the centre circle

    def point(angle: float, radius: float) -> Point:
        return r + radius * cos(radians(angle)), r + radius * sin(radians(angle))

    def disc(draw: ImageDraw.ImageDraw, radius: float, fill: int) -> None:
        draw.ellipse((r - radius, r - radius, r + radius, r + radius), fill=fill)

    cuts = [-90 + (n + 0.5) * 360 / count for n in range(count)] if count > 1 else []
    inner = r * WHEEL_INNER
    jobs = []
    for n, im in enumerate(images):
        area = Image.new("L", (work, work), 0)
        d = ImageDraw.Draw(area)
        middle = -90 + n * 360 / count
        d.pieslice((1, 1, work - 1, work - 1), middle - 180 / count, middle + 180 / count, fill=255)
        for angle in cuts:
            d.line(_zigzag(r, angle, inner, r + 4), fill=0, width=round(WHEEL_LINE) + 4, joint="curve")
        disc(d, inner + gap, 0)
        # along the middle line of the sector, starting halfway between both circles
        radii = sorted(range(round(inner), round(r)), key=lambda radius: abs(radius - (inner + r) / 2))
        jobs.append((im, area, [point(middle, radius) for radius in radii], r * WHEEL_MAX_H))
    if centre is not None:
        area = Image.new("L", (work, work), 0)
        disc(ImageDraw.Draw(area), inner - gap, 255)
        jobs.append((centre, area, [(r, r + dy) for dy in (0, -2, 2, -4, 4, -6, 6)], work))

    # zigzag lines and centre circle, drawn bigger and scaled down so they're smooth
    s = 2 * size
    unit = s / work
    canvas = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(canvas)
    c = s / 2
    yellow = WHEEL_LINE * 5 / 12            # same proportions as the cut of the VS banner
    # from the widest to the thinnest, lines and ring together, so they join cleanly
    for colour, width in (("black", WHEEL_LINE + 2 * WHEEL_OUTLINE), (edge, WHEEL_LINE), (line, yellow)):
        for angle in cuts:
            points = [(x * unit, y * unit) for x, y in _zigzag(r, angle, inner, r + 4)]
            d.line(points, fill=colour, width=round(width * unit), joint="curve")
        radius = (inner + width / 2) * unit
        d.ellipse((c - radius, c - radius, c + radius, c + radius), outline=colour, width=round(width * unit))
    circle = Image.new("L", (s, s), 0)      # the lines end exactly at the outer circle
    ImageDraw.Draw(circle).ellipse((0, 0, s - 1, s - 1), fill=255)
    canvas.putalpha(ImageChops.multiply(canvas.getchannel("A"), circle))
    side = round(2 * (inner - WHEEL_LINE / 2 - WHEEL_OUTLINE) * unit)
    mask = Image.new("L", (side, side), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, side - 1, side - 1), fill=255)
    canvas.paste(vertical_gradient(side, side, *fill), ((s - side) // 2,) * 2, mask)
    canvas = canvas.resize((size, size), Image.LANCZOS)

    for im, area, spots, max_h in jobs:
        im = trim(im)
        found = _largest_inside(im, area, spots, max_h)
        if found:
            (w, h), (x, y) = found
            im = im.resize((round(w * k), round(h * k)), Image.NEAREST if w * k > im.width else Image.LANCZOS)
            canvas.alpha_composite(im, (round(x * k), round(y * k)))
    return canvas
