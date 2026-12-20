"""The images: drawn without errors, with the right size and showing what they should. They're compared with each other
and not with saved ones, as the fonts change from one computer to another."""

import pytest
from PIL import Image, ImageDraw

from app import imaging
from app.core import static
from app.downloads import pokemon
from app.rendering import region_map, render_map, style

ONYX = ("Onix", "Onyx", "Zubat", "Route 1")


# ---------- tables ----------
@pytest.mark.parametrize("pairs", [1, style.ROWS_PER_BLOCK, style.ROWS_PER_BLOCK + 1])
def test_size_of_the_table(draw, pairs):
    blocks = -(-pairs // style.ROWS_PER_BLOCK)
    image = draw([ONYX] * pairs)
    assert image.width == blocks * style.W + (blocks - 1) * style.BLOCK_GAP
    rows = min(pairs, style.ROWS_PER_BLOCK)
    assert image.height == style.TITLE_H + style.HEADER_H + rows * style.ROW_H + 30


def test_many_pairs_go_on_below(draw):
    image = draw([ONYX] * (style.ROWS_PER_BLOCK * style.BLOCKS_PER_ROW + 1))
    assert image.width == style.BLOCKS_PER_ROW * style.W + (style.BLOCKS_PER_ROW - 1) * style.BLOCK_GAP
    assert image.height > style.TITLE_H + 2 * style.HEADER_H + (style.ROWS_PER_BLOCK + 1) * style.ROW_H


def test_level_cap_and_leader_make_the_image_taller(draw):
    plain = draw([ONYX])
    assert draw([ONYX], level_cap=15).height == plain.height + style.LEVEL_CAP_H
    assert draw([ONYX], leader=(1, "Roxanne")).height == plain.height + style.VS_H


def test_winners_are_golden_but_dead_goes_first(draw):
    dead = ("Onix", "Onyx+", "Zubat", "Route 1")
    plain, winner, gone = draw([ONYX]), draw([ONYX], winners=["onyx"]), draw([dead])
    assert winner.tobytes() != plain.tobytes()
    assert gone.tobytes() != plain.tobytes()
    assert draw([dead], winners=["Onyx"]).tobytes() == gone.tobytes()


def test_unknown_pokemon_can_be_left_empty(draw):
    row = ("", "Onyx", "Zubat", "Route 1")
    assert draw([row]).tobytes() == draw([("?", *row[1:])]).tobytes()
    assert draw([row]).tobytes() != draw([row], draw_unknown=False).tobytes()


# ---------- sprites ----------
def test_recoloured_sprites(internet):
    pokemon.prefetch_sprites(["Onix", "Onix*"])
    r, g, b, _ = pokemon.get_dead_sprite("Onix").getpixel((32, 32))
    assert r == g == b
    r, g, b, _ = pokemon.get_winner_sprite("Onix").getpixel((32, 32))
    assert r > b
    assert any("/shiny/" in url for url in internet)


def test_sprites_are_only_downloaded_once(internet):
    pokemon.prefetch_sprites(["Onix", "Onix*"])
    asked = len(internet)
    pokemon.prefetch_sprites(["Onix", "Onix*"])
    assert asked and len(internet) == asked


def test_background_is_removed():
    im = Image.new("RGB", (60, 60), "white")
    ImageDraw.Draw(im).ellipse((15, 15, 45, 45), fill=(30, 60, 200))
    result = imaging.remove_background(im)
    assert result.getpixel((0, 0))[3] == 0 and result.getpixel((30, 30))[3] == 255


def test_fit_keeps_the_proportions():
    im = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
    im.paste((255, 0, 0, 255), (10, 10, 90, 50))        # 80 x 40
    assert imaging.fit(im, 40, 40).size == (40, 20)


# ---------- maps ----------
@pytest.mark.parametrize("key", ["red", "gold", "emerald", "black2", "sun", "sword", "scarlet"])
def test_map_with_every_location(game, tmp_path, key):
    game(key)
    path = str(tmp_path / "map.png")
    render_map(static.locations(key), path)
    with Image.open(path) as image:
        assert style.MAP_W // 2 < image.width <= style.MAP_W and image.height > style.TITLE_H


def test_the_map_changes_with_the_places_left(game, tmp_path):
    game("emerald")
    images = []
    for number, places in enumerate((["Route 101"], ["Route 102"])):
        path = str(tmp_path / f"{number}.png")
        render_map(places, path)
        with Image.open(path) as image:
            images.append(image.convert("RGB").tobytes())
    assert images[0] != images[1]


def test_places_outside_the_map_are_named(game, tmp_path, monkeypatch):
    game("emerald")
    notes = []
    monkeypatch.setattr(region_map, "_wrap", lambda notes_, *args: notes.append(notes_) or ["-"])
    render_map(["Route 101", "My House"], str(tmp_path / "map.png"))
    assert "Not on the map: My House" in str(notes)

