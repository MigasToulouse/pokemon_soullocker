"""The map of encounters mode: the game's regions slightly darkened, with the places that still have an encounter lit
up and numbered, and what each number is below."""
from __future__ import annotations

import math
import os
from typing import Any

from PIL import Image, ImageDraw, ImageEnhance

from ..core.files import retry_if_locked
from ..core.naming import game_key
from ..core.settings import GAMES
from ..core.static import map_image, region_maps
from ..imaging import Point
from ..run import run_config
from .background import grass_background
from .style import (
    CUT_YELLOW,
    DARK_GREEN,
    LEGEND_COLUMN_W,
    LEGEND_NOTE_H,
    LEGEND_ROW_H,
    LEGEND_SIZE,
    MAP_GREY_SHADE,
    MAP_MARGIN,
    MAP_MARKER,
    MAP_SHADE,
    MAP_W,
    TEXT_COLOR,
    TEXT_MARGIN,
)
from .text import Font, cached_font, draw_fitted_text
from .title import draw_title, title_height


def find_places(game: str, locations: list[str]) -> tuple[list[tuple[str, str, list[str]]], list[str]]:
    """([(map key, place, [locations])], [locations that aren't on any map]), in the order of the locations.
    Several locations can be in one place: a cave is where its entrance is."""
    maps = {key: region_maps()[key] for key in GAMES[game]["maps"]}
    changes = GAMES[game].get("map_places", {})

    def place_of(location: str) -> tuple[str, str] | None:
        wanted = game_key(location)
        for key, region in maps.items():
            names = {game_key(name): name for name in region["areas"]}
            names.update({game_key(name): place for name, place in {**region["inside"], **changes}.items()})
            if names.get(wanted) in region["areas"]:
                return key, names[wanted]
        return None

    found, missing = {}, []
    for location in dict.fromkeys(locations):
        place = place_of(location)
        if place:
            found.setdefault(place, []).append(location)
        else:
            missing.append(location)
    return [(key, place, names) for (key, place), names in found.items()], missing


def _corners(area: list[float]) -> list[Point]:
    """The corners of an area: a rectangle has only two, [left, top, right, bottom]."""
    if len(area) == 4:
        left, top, right, bottom = area
        return [(left, top), (right, top), (right, bottom), (left, bottom)]
    return list(zip(area[::2], area[1::2]))


def _mask(size: tuple[int, int], shapes: list[list[Point]]) -> Image.Image:
    """The inside of the areas, each one a list of corners."""
    mask = Image.new("L", size, 0)
    d = ImageDraw.Draw(mask)
    for corners in shapes:
        d.polygon(corners, fill=255)
    return mask


def _draw_map(region: dict[str, Any], places: list[tuple[int, str]], scale: int,
              greyed: list[str] | None) -> Image.Image | None:
    """The map of a region at that scale. places = [(number, place)] to light up. greyed = places that this game
    doesn't have, or None if it doesn't have the whole region."""
    path = map_image(region["image"])
    if path is None:
        return None
    image = Image.open(path).convert("RGB")
    left, top, right, bottom = region["crop"]
    size = ((right - left) * scale, (bottom - top) * scale)
    bright = image.crop(region["crop"]).resize(size, Image.LANCZOS if region.get("smooth") else Image.NEAREST)
    dark = ImageEnhance.Brightness(bright).enhance(1 - MAP_SHADE)

    def scaled(place: str) -> list[list[Point]]:
        return [[((x - left) * scale, (y - top) * scale) for x, y in _corners(area)] for area in region["areas"][place]]

    grey = ImageEnhance.Brightness(ImageEnhance.Color(bright).enhance(0)).enhance(1 - MAP_GREY_SHADE)
    if greyed is None:
        dark = grey
    else:
        dark.paste(grey, (0, 0), _mask(size, [corners for place in greyed for corners in scaled(place)]))
    shapes = [(number, scaled(place)) for number, place in places]
    dark.paste(bright, (0, 0), _mask(size, [corners for _, areas in shapes for corners in areas]))
    d = ImageDraw.Draw(dark)
    for _, areas in shapes:
        for corners in areas:
            d.line(corners + corners[:2], fill=CUT_YELLOW, width=max(3, scale // 2), joint="curve")
    taken = []
    for number, areas in sorted(shapes, key=lambda shape: max(map(_length, shape[1]))):    # the small ones can't move
        taken.append(_free_spot(areas, taken, size))
        draw_number(d, *taken[-1], number)
    return dark


def _length(corners: list[Point]) -> float:
    xs, ys = [x for x, _ in corners], [y for _, y in corners]
    return max(max(xs) - min(xs), max(ys) - min(ys))


def _centre(corners: list[Point]) -> Point:
    """The centre of gravity of an area: the average of its corners would lean to the side that has more."""
    cx = cy = total = 0
    for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1]):
        cross = x1 * y2 - x2 * y1
        cx, cy, total = cx + (x1 + x2) * cross, cy + (y1 + y2) * cross, total + cross
    return cx / (3 * total), cy / (3 * total)


def _free_spot(areas: list[list[Point]], taken: list[Point], size: tuple[int, int]) -> Point:
    """Where the number of a place goes: its centre or, if another number is there, the freest spot towards its
    sides."""
    r = MAP_MARKER / 2
    spots = []
    for corners in sorted(areas, key=_length, reverse=True):
        cx, cy = _centre(corners)
        spots.append((cx, cy))
        for part in (0.3, 0.6, 0.9):
            for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1]):
                spots.append((cx + ((x1 + x2) / 2 - cx) * part, cy + ((y1 + y2) / 2 - cy) * part))
    spots = [(min(max(x, r), size[0] - r), min(max(y, r), size[1] - r)) for x, y in spots]
    space = [min((math.dist(spot, other) for other in taken), default=MAP_MARKER) for spot in spots]
    return next((spot for spot, free in zip(spots, space) if free >= MAP_MARKER), spots[space.index(max(space))])


def _wrap(text: str, font: Font, width: float) -> list[str]:
    """The text in lines that fit the width, broken only after a comma."""
    lines = [""]
    for part in text.split(", "):
        longer = f"{lines[-1]}, {part}" if lines[-1] else part
        if lines[-1] and font.getlength(longer + ",") > width:
            lines[-1] += ","
            lines.append(part)
        else:
            lines[-1] = longer
    return lines


def draw_number(d: ImageDraw.ImageDraw, cx: float, cy: float, number: int) -> None:
    """The number of a place, in its circle. On the map and in the list below it."""
    r = MAP_MARKER / 2
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=DARK_GREEN, outline="white", width=3)
    d.text((cx, cy), str(number), font=cached_font(int(MAP_MARKER * 0.55), True), fill="white", anchor="mm")


def render_map(locations: list[str], output: str, heading: str | None = None) -> None:
    """Saves the map with these locations lit up as output, unless the game has no map or its image is missing.
    heading = a line below the name of the game."""
    run = run_config.load()
    if not GAMES[run["game"]].get("maps"):
        print(f"There's no map for {GAMES[run['game']]['name']}, so only the list was made.")
        return
    places, missing = find_places(run["game"], locations)
    numbered = [(number, *place) for number, place in enumerate(places, 1)]
    regions = [(key, region_maps()[key]) for key in GAMES[run["game"]]["maps"]]
    greyed = GAMES[run["game"]].get("map_grey")
    grey_places = greyed["places"] if greyed else []        # places, or whole maps
    # the maps are side by side, except the ones that go below the previous one
    columns = []                                        # [[position in regions]]
    for i, (_, region) in enumerate(regions):
        if region.get("below"):
            columns[-1].append(i)
        else:
            columns.append([i])
    widths = [max(regions[i][1]["crop"][2] - regions[i][1]["crop"][0] for i in column) for column in columns]
    scale = max(1, (MAP_W - MAP_MARGIN * (len(columns) + 1)) // sum(widths))
    images = [_draw_map(region, [(number, place) for number, k, place, _ in numbered if k == key], scale,
                        None if key in grey_places else [place for place in region["areas"] if place in grey_places])
              for key, region in regions]
    if None in images:
        return

    # ---- size ----
    total_w = sum(widths) * scale + MAP_MARGIN * (len(columns) + 1)
    legend_columns = max(1, (total_w - MAP_MARGIN) // LEGEND_COLUMN_W)
    column_w = (total_w - 2 * MAP_MARGIN) / legend_columns
    numbers_rows = -(-len(numbered) // legend_columns)
    heights = [sum(images[i].height for i in column) + MAP_MARGIN * (len(column) - 1) for column in columns]
    map_h = max(heights)
    top = title_height(heading)
    legend_top = top + MAP_MARGIN + map_h + MAP_MARGIN
    font = cached_font(LEGEND_SIZE, False)
    notes = [f"{name}: {region['hints'][name]}" for _, region in regions for name in region.get("hints", {})
             if any(name in names for *_, names in numbered)]
    if greyed:
        names = [GAMES[game]["name"] for game in greyed["only_in"]]
        names = " and ".join(filter(None, [", ".join(names[:-1]), names[-1]]))
        notes.append(f"Grey: locations only available in {names}")
    if missing:
        notes.append("Not on the map: " + ", ".join(missing))
    lines = [line for note in notes for line in _wrap(note, font, total_w - 2 * (MAP_MARGIN + TEXT_MARGIN))]
    notes_h = len(lines) * LEGEND_NOTE_H
    legend_h = numbers_rows * LEGEND_ROW_H + notes_h + 2 * TEXT_MARGIN
    img = grass_background(total_w, legend_top + legend_h + MAP_MARGIN)

    # ---- title and maps ----
    draw_title(img, run_config.game_name(run), heading)
    x = MAP_MARGIN
    for column, width, height in zip(columns, widths, heights):
        y = top + MAP_MARGIN + (map_h - height) // 2
        for i in column:
            img.paste(images[i], (x + (width * scale - images[i].width) // 2, y))
            y += images[i].height + MAP_MARGIN
        x += width * scale + MAP_MARGIN

    # ---- legend ----
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle((MAP_MARGIN, legend_top, total_w - MAP_MARGIN, legend_top + legend_h), 22,
                                            fill=(255, 255, 255, 195))
    img.alpha_composite(layer)
    d = ImageDraw.Draw(img)
    for i, (number, _, _, names) in enumerate(numbered):     # down each column, as the list is read
        column, row = divmod(i, numbers_rows)
        x = MAP_MARGIN + column * column_w + TEXT_MARGIN + MAP_MARKER / 2
        y = legend_top + TEXT_MARGIN + (row + 0.5) * LEGEND_ROW_H
        draw_number(d, x, y, number)
        x += MAP_MARKER / 2 + TEXT_MARGIN
        draw_fitted_text(d, x, y, ", ".join(names), LEGEND_SIZE, column_w - MAP_MARKER - 3 * TEXT_MARGIN,
                         LEGEND_ROW_H - 6, TEXT_COLOR, bold=False, anchor="lm", separator=", ")
    notes_top = legend_top + legend_h - TEXT_MARGIN - notes_h
    for i, line in enumerate(lines):
        d.text((MAP_MARGIN + TEXT_MARGIN, notes_top + (i + 0.5) * LEGEND_NOTE_H), line,
               font=font, fill=TEXT_COLOR, anchor="lm")

    os.makedirs(os.path.dirname(output), exist_ok=True)
    final = img.convert("RGB")
    retry_if_locked(lambda: final.save(output), output)
    print("\nDone:", output, img.size)
