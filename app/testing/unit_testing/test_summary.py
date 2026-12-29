"""summary.png of end_run, function by function: which gym images go in it, the line with the players and the dates,
and how they're laid out."""
import os
from datetime import date

from PIL import Image

from app.core import paths
from app.rendering import style, summary

CONFIG = {"game": "emerald", "romhack_name": None, "created": "2026-11-02T18:30:00",
          "players": [{"name": "Ana"}, {"name": "Beto"}],
          "leaders": [{"number": n, "name": name} for n, name in ((1, "Roxanne"), (2, "Brawly"), (3, "Wattson"))]
          + [{"number": None, "name": "Elite Four"}]}


def gym(number, name, colour, stage=paths.END):
    os.makedirs(paths.GYMS, exist_ok=True)
    Image.new("RGB", (1280, 1700), colour).save(paths.gym_image(number, name, stage))


def test_gym_images_are_the_ones_made_in_the_order_they_are_fought():
    """The summary: each gym's defeats, then its image, in the order fought."""
    paths.use("Emerald")
    gym(1, "Roxanne", "grey", "defeat")
    gym(1, "Roxanne", "grey", "defeat2")
    gym(None, "Elite Four", "red")
    gym(2, "Brawly", "blue", paths.START)                   # started, not finished
    gym(1, "Roxanne", "green", paths.START)
    gym(1, "Roxanne", "green")
    assert summary.gym_images(CONFIG) == [paths.gym_image(1, "Roxanne", "defeat"),
                                          paths.gym_image(1, "Roxanne", "defeat2"),
                                          paths.gym_image(1, "Roxanne", paths.END),       # how it ended, only
                                          paths.gym_image(2, "Brawly", paths.START),
                                          paths.gym_image(None, "Elite Four", paths.END)]  # Wattson has none


def test_run_line_has_the_players_and_the_dates():
    """The summary's line: the players and the dates."""
    assert summary.run_line(CONFIG, date(2026, 12, 21)) == "Ana & Beto · Start 2026-11-02 · End 2026-12-21"
    assert summary.run_line(CONFIG, date(2026, 11, 2)) == "Ana & Beto · Start 2026-11-02 · End 2026-11-02"
    older = {key: value for key, value in CONFIG.items() if key != "created"}          # a run of an earlier version
    assert summary.run_line(older, date(2026, 12, 21)) == "Ana & Beto · End 2026-12-21"


def test_the_gyms_are_in_rows_with_the_last_one_centred(tmp_path):
    """The summary: the gyms in rows, the last centred."""
    paths.use("Emerald")
    colours = ["green", "blue", "yellow", "purple", "orange", "cyan", "red"]
    config = {**CONFIG, "leaders": [{"number": n, "name": f"Leader{n}"} for n in range(1, 8)]}
    for n, colour in enumerate(colours, 1):
        gym(n, f"Leader{n}", colour)
    output = str(tmp_path / "summary.png")
    assert summary.render_summary(config, output)
    with Image.open(output) as im:
        cell_w = round(1280 * style.SUMMARY_H / 1700)
        gap = style.SUMMARY_GAP
        assert im.width == style.SUMMARY_COLUMNS * cell_w + (style.SUMMARY_COLUMNS + 1) * gap
        top = style.TITLE_H + style.LEVEL_CAP_H
        assert im.height == top + 2 * style.SUMMARY_H + 3 * gap
        first_row = top + gap + style.SUMMARY_H // 2
        assert im.getpixel((gap + cell_w // 2, first_row)) == (0, 128, 0)              # green: Leader1, first
        second_row = first_row + style.SUMMARY_H + gap
        left = (im.width - 2 * cell_w - gap) // 2                                       # 2 left: centred
        assert im.getpixel((left + cell_w // 2, second_row)) == (0, 255, 255)           # cyan: Leader6
        assert im.getpixel((gap // 2, second_row)) != (0, 255, 255)                     # grass on the side


def test_a_run_without_gym_images_has_no_summary(tmp_path):
    """No gym images: no summary."""
    paths.use("Emerald")
    output = str(tmp_path / "summary.png")
    assert not summary.render_summary(CONFIG, output) and not os.path.exists(output)


def test_a_smaller_team_stays_smaller(tmp_path):
    """Gym images of 3 pairs are shorter than those of 6: all are scaled by the same factor."""
    paths.use("Emerald")
    os.makedirs(paths.GYMS)
    Image.new("RGB", (1280, 1000), "green").save(paths.gym_image(1, "Roxanne", paths.END))     # 3 pairs
    Image.new("RGB", (1280, 1700), "blue").save(paths.gym_image(2, "Brawly", paths.END))       # 6 pairs
    output = str(tmp_path / "summary.png")
    summary.render_summary(CONFIG, output)
    scale = style.SUMMARY_H / 1700
    top = style.TITLE_H + style.LEVEL_CAP_H + style.SUMMARY_GAP
    x = style.SUMMARY_GAP + round(1280 * scale) // 2
    with Image.open(output) as im:
        assert im.getpixel((x, top + round(1000 * scale) - 5)) == (0, 128, 0)      # Roxanne's, to its own height
        assert im.getpixel((x, top + round(1000 * scale) + 5)) != (0, 128, 0)      # then the grass
        assert im.height == top + style.SUMMARY_H + style.SUMMARY_GAP
