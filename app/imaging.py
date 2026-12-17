"""Generic image operations: background removal, cropping and scaling."""
from collections import deque
from PIL import Image

_rembg_session = None


def remove_background_ai(im):
    """Background removal with the rembg AI model, if it's installed (pip install "rembg[cpu]").
    Returns None if rembg isn't available."""
    global _rembg_session
    try:
        from rembg import remove, new_session
    except ImportError:
        return None
    try:
        if _rembg_session is None:
            print("\n  (rembg is removing backgrounds; the first time it downloads its model, which takes a while)")
            _rembg_session = new_session("isnet-general-use")
        return remove(im.convert("RGBA"), session=_rembg_session).convert("RGBA")
    except Exception as e:
        print("  rembg failed, using the simple method:", e)
        return None


def remove_background(im, tolerance=10):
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

    def diff(c):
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


def trim(im):
    bbox = im.getchannel("A").getbbox()
    return im.crop(bbox) if bbox else im


def greyscale(im):
    """Greyscale version that keeps the transparency."""
    return im.convert("RGBA").convert("LA").convert("RGBA")


def fit(im, max_w, max_h):
    im = trim(im)
    scale = min(max_w / im.width, max_h / im.height)
    return im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.LANCZOS)


def fit_sprite(im, max_w, max_h):
    """Like fit(), but small pixel-art images are scaled by whole steps so they stay sharp."""
    im = trim(im)
    if im.width * 2 <= max_w and im.height * 2 <= max_h:
        k = int(min(max_w / im.width, max_h / im.height))
        return im.resize((im.width * k, im.height * k), Image.NEAREST)
    return fit(im, max_w, max_h)


def compose_row(images, height, gap=20):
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


def vertical_gradient(w, h, top, bottom):
    g = Image.new("RGBA", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        g.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (255,))
    return g.resize((w, h))
