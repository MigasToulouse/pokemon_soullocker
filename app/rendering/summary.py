"""summary.png, made by end_run: every gym image of the run in one, in the order the leaders were fought, under the
name of the game, the players and the dates of the run. The first piece of the statistics of a run."""
from __future__ import annotations

import os
from datetime import date
from math import ceil

from PIL import Image, ImageDraw

from ..core import paths
from ..core.files import rel, retry_if_locked
from ..run import run_config
from ..run.run_config import Config
from .background import grass_background
from .style import (
    CUT_YELLOW,
    LEVEL_CAP_H,
    LEVEL_CAP_SIZE,
    SUMMARY_COLUMNS,
    SUMMARY_GAP,
    SUMMARY_H,
    TEXT_MARGIN,
    TITLE_H,
)
from .text import draw_fitted_text
from .title import draw_title


def gym_images(config: Config) -> list[str]:
    """The gym images of this run, in the order the leaders are fought: its defeats, then how each gym ended
    (gym_finish), or else its team (gym_start), if it wasn't finished. A leader without any is left out."""
    images = []
    for number, name in run_config.leader_order(config):
        images += paths.defeat_images(number, name)
        found = [path for path in (paths.gym_image(number, name, stage) for stage in (paths.END, paths.START))
                 if os.path.exists(path)]
        images += found[:1]
    return images


def run_line(config: Config, today: date | None = None) -> str:
    """The players and the dates of the run: the day init_run made it, and today."""
    players = " & ".join(player["name"] for player in config["players"])
    started = str(config.get("created") or "")[:10]         # runs of earlier versions may not have it
    ended = (today or date.today()).isoformat()
    return f"{players} · " + (f"Start {started} · " if started else "") + f"End {ended}"


def render_summary(config: Config, output: str) -> bool:
    """Makes the summary in output. False, and nothing made, if the run has no gym image."""
    originals = []
    for path in gym_images(config):
        with Image.open(path) as im:
            originals.append(im.convert("RGBA"))
    if not originals:
        return False
    scale = SUMMARY_H / max(im.height for im in originals)      # the same for all: a team of 3 is a shorter image
    images = [im.resize((round(im.width * scale), round(im.height * scale)), Image.LANCZOS) for im in originals]
    columns = min(len(images), SUMMARY_COLUMNS)
    rows = ceil(len(images) / columns)
    cell_w = max(im.width for im in images)
    top = TITLE_H + LEVEL_CAP_H
    width = columns * cell_w + (columns + 1) * SUMMARY_GAP
    img = grass_background(width, top + rows * SUMMARY_H + (rows + 1) * SUMMARY_GAP)
    draw_title(img, run_config.game_name(config))
    img.alpha_composite(Image.new("RGBA", (width, LEVEL_CAP_H), (12, 55, 35, 235)), (0, TITLE_H))
    draw_fitted_text(ImageDraw.Draw(img), width / 2, TITLE_H + LEVEL_CAP_H * 0.45, run_line(config), LEVEL_CAP_SIZE,
                     width - 4 * TEXT_MARGIN, LEVEL_CAP_H - 2 * TEXT_MARGIN, CUT_YELLOW)
    for row in range(rows):
        line = images[row * columns:(row + 1) * columns]
        left = (width - len(line) * cell_w - (len(line) - 1) * SUMMARY_GAP) // 2       # the last row, centred
        y = top + SUMMARY_GAP + row * (SUMMARY_H + SUMMARY_GAP)
        for i, im in enumerate(line):
            x = left + i * (cell_w + SUMMARY_GAP) + (cell_w - im.width) // 2          # at the top of their row
            img.alpha_composite(im, (x, y))
    final = img.convert("RGB")
    retry_if_locked(lambda: final.save(output), output)
    print(f"Made {rel(output)}, with {len(images)} gym images {img.size}")
    return True
