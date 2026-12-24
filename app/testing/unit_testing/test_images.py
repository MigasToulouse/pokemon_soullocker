"""The images: drawn without errors, with the right size and showing what they should. They're compared with each other
and not with saved ones, as the fonts change from one computer to another."""

import pytest
from PIL import Image, ImageDraw

from app import imaging
from app.core import static
from app.downloads import pokemon
from app.rendering import region_map, render_map, style, table
from app.rendering.sparkles import add_sparkles

ONYX = ("Onix", "Onyx", "Machop", "Route 1")


# ---------- tables ----------
@pytest.mark.parametrize("pairs", [1, style.ROWS_PER_BLOCK, style.ROWS_PER_BLOCK + 1])
def test_size_of_the_table(draw, pairs):
    """Tables of several sizes: their width and height."""
    blocks = -(-pairs // style.ROWS_PER_BLOCK)
    image = draw([ONYX] * pairs)
    assert image.width == blocks * style.W + (blocks - 1) * style.BLOCK_GAP
    rows = min(pairs, style.ROWS_PER_BLOCK)
    assert image.height == style.TITLE_H + style.HEADER_H + rows * style.ROW_H + 30


def test_many_pairs_go_on_below(draw):
    """More pairs than fit across: they go on below."""
    image = draw([ONYX] * (style.ROWS_PER_BLOCK * style.BLOCKS_PER_ROW + 1))
    assert image.width == style.BLOCKS_PER_ROW * style.W + (style.BLOCKS_PER_ROW - 1) * style.BLOCK_GAP
    assert image.height > style.TITLE_H + 2 * style.HEADER_H + (style.ROWS_PER_BLOCK + 1) * style.ROW_H


def test_level_cap_and_leader_make_the_image_taller(draw):
    """A level cap and a leader: a taller image."""
    plain = draw([ONYX])
    assert draw([ONYX], level_cap=15).height == plain.height + style.LEVEL_CAP_H
    assert draw([ONYX], leader=(1, "Roxanne")).height == plain.height + style.VS_H


def test_tributed_pairs_are_golden_but_dead_goes_first(draw):
    """A # pair: gold; dead and #: grey."""
    dead = ("Onix", "Onyx+", "Machop", "Route 1")
    plain, tributed, gone = draw([ONYX]), draw([("Onix", "Onyx#", "Machop", "Route 1")]), draw([dead])
    assert tributed.tobytes() != plain.tobytes()
    assert gone.tobytes() != plain.tobytes()
    assert draw([("Onix", "Onyx#+", "Machop", "Route 1")]).tobytes() == gone.tobytes()


def test_soul_overdrive_pairs_have_their_image_dead_goes_first_and_a_tribute_is_nullified(draw):
    """A ^ pair: its image and line; dead wins; # nullified."""
    plain, overdrive = draw([ONYX]), draw([("Onix", "Onyx^", "Machop", "Route 1")])
    assert overdrive.tobytes() != plain.tobytes()
    top = style.TITLE_H + style.HEADER_H
    sprites = (0, top, style.COL_W[0] - 30, top + style.ROW_H)      # Pokémon 1 has a line around it
    assert overdrive.crop(sprites).tobytes() != plain.crop(sprites).tobytes()
    assert draw([("Onix", "Onyx^+", "Machop", "Route 1")]).tobytes() == draw([("Onix", "Onyx+", "Machop", "Route 1")]
                                                                            ).tobytes()
    assert draw([("Onix", "Onyx^#", "Machop", "Route 1")]).tobytes() == overdrive.tobytes()


def test_the_outline_of_soul_overdrive_can_be_turned_off(draw, monkeypatch):
    """The soul overdrive outline set to 0: no line."""
    monkeypatch.setattr(table, "OVERDRIVE_OUTLINE", 0)
    plain, overdrive = draw([ONYX]), draw([("Onix", "Onyx^", "Machop", "Route 1")])
    top = style.TITLE_H + style.HEADER_H
    sprites = (0, top, style.COL_W[0] - 30, top + style.ROW_H)      # the Pokémon are drawn as always
    assert overdrive.crop(sprites).tobytes() == plain.crop(sprites).tobytes()


def test_the_outline_goes_around_the_pokemon_and_not_its_shiny_stars(internet):
    """A shiny in soul overdrive: the line around the Pokémon, not the stars."""
    pokemon.prefetch_sprites(["Onix*"])
    blue = style.OUTLINE_COLORS[0]
    shiny = table.cell_image("Onix*", "Onyx^", line=blue)
    sprite = imaging.fit(pokemon.get_sprite("Onix*"), style.SPRITE_BOX, style.SPRITE_BOX)
    lined = imaging.outline(sprite, blue, style.OVERDRIVE_OUTLINE, style.OVERDRIVE_GLOW)
    assert shiny.tobytes() == add_sparkles(lined, style.COL_W[0] - 20, style.ROW_H - 20).tobytes()


def test_outline_is_a_line_of_its_colour_around_the_shape():
    """An outline: a line of its colour around the shape."""
    disc = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
    ImageDraw.Draw(disc).ellipse((0, 0, 39, 39), fill=(200, 40, 40, 255))
    lined = imaging.outline(disc, (70, 150, 255), 3, 0)
    assert lined.size == (46, 46) and lined.getpixel((23, 23)) == (200, 40, 40, 255)      # the shape, as it was
    r, g, b, a = lined.getpixel((23, 1))                                                   # just above it
    assert a == 255 and b > r and lined.getpixel((0, 0))[3] == 0


def test_unknown_pokemon_can_be_left_empty(draw):
    """Unknown Pokémon with draw_unknown off: left empty."""
    row = ("", "Onyx", "Machop", "Route 1")
    assert draw([row]).tobytes() == draw([("?", *row[1:])]).tobytes()
    assert draw([row]).tobytes() != draw([row], draw_unknown=False).tobytes()


# ---------- sprites ----------
def test_recoloured_sprites(internet):
    """Dead and tributed sprites: grey and gold; shinies downloaded."""
    pokemon.prefetch_sprites(["Onix", "Onix*"])
    r, g, b, _ = pokemon.get_dead_sprite("Onix").getpixel((32, 32))
    assert r == g == b
    r, g, b, _ = pokemon.get_winner_sprite("Onix").getpixel((32, 32))
    assert r > b
    assert any("/shiny/" in url for url in internet)


def test_sprites_are_only_downloaded_once(internet):
    """A sprite drawn twice: downloaded once."""
    pokemon.prefetch_sprites(["Onix", "Onix*"])
    asked = len(internet)
    pokemon.prefetch_sprites(["Onix", "Onix*"])
    assert asked and len(internet) == asked


def test_background_is_removed():
    """A sprite on a white background: the background removed."""
    im = Image.new("RGB", (60, 60), "white")
    ImageDraw.Draw(im).ellipse((15, 15, 45, 45), fill=(30, 60, 200))
    result = imaging.remove_background(im)
    assert result.getpixel((0, 0))[3] == 0 and result.getpixel((30, 30))[3] == 255


def test_fit_keeps_the_proportions():
    """An image fitted in a box: its proportions kept."""
    im = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
    im.paste((255, 0, 0, 255), (10, 10, 90, 50))        # 80 x 40
    assert imaging.fit(im, 40, 40).size == (40, 20)


# ---------- maps ----------
@pytest.mark.parametrize("key", ["red", "gold", "emerald", "black2", "sun", "sword", "scarlet"])
def test_map_with_every_location(game, tmp_path, key):
    """The map with every location: all drawn."""
    game(key)
    path = str(tmp_path / "map.png")
    render_map(static.locations(key), path)
    with Image.open(path) as image:
        assert style.MAP_W // 2 < image.width <= style.MAP_W and image.height > style.TITLE_H


def test_the_map_changes_with_the_places_left(game, tmp_path):
    """Fewer places left: the map changes."""
    game("emerald")
    images = []
    for number, places in enumerate((["Route 101"], ["Route 102"])):
        path = str(tmp_path / f"{number}.png")
        render_map(places, path)
        with Image.open(path) as image:
            images.append(image.convert("RGB").tobytes())
    assert images[0] != images[1]


def test_places_outside_the_map_are_named(game, tmp_path, monkeypatch):
    """Places not on the map: named below it."""
    game("emerald")
    notes = []
    monkeypatch.setattr(region_map, "_wrap", lambda notes_, *args: notes.append(notes_) or ["-"])
    render_map(["Route 101", "My House"], str(tmp_path / "map.png"))
    assert "Not on the map: My House" in str(notes)



# ---------- background removal with the AI model (the optional package rembg) ----------
REMBG = imaging.remove_background_ai        # the real one: the tests leave the model out


@pytest.fixture
def rembg(monkeypatch):
    """A pretend rembg, installed: it removes everything white, as its model would around a sprite."""
    import sys
    import types
    fake = types.ModuleType("rembg")
    fake.sessions = []

    def new_session(name):
        fake.sessions.append(name)
        return name

    def remove(im, session):
        if fake.fails:
            raise RuntimeError("couldn't download the model")
        out = im.convert("RGBA")
        px = out.load()
        for x in range(out.width):
            for y in range(out.height):
                if px[x, y][:3] == (255, 255, 255):
                    px[x, y] = (255, 255, 255, 0)
        return out

    fake.new_session, fake.remove, fake.fails = new_session, remove, False
    monkeypatch.setitem(sys.modules, "rembg", fake)
    monkeypatch.setattr(imaging, "remove_background_ai", REMBG)
    monkeypatch.setattr(imaging, "_rembg_session", None)
    return fake


def white_card():
    im = Image.new("RGB", (40, 40), "white")
    ImageDraw.Draw(im).ellipse((8, 8, 32, 32), fill=(200, 40, 40))
    return im


def test_the_ai_model_removes_the_background_when_it_is_installed(rembg, capsys):
    """With the AI model installed: it removes the background."""
    for _ in range(2):
        result = imaging.remove_background(white_card())
        assert result.getpixel((0, 0))[3] == 0 and result.getpixel((20, 20))[3] == 255
    assert len(rembg.sessions) == 1                                 # the model is loaded once
    assert capsys.readouterr().out.count("rembg is removing backgrounds") == 1


def test_if_the_ai_model_fails_the_simple_method_is_used(rembg, capsys):
    """The AI model fails: the simple method is used."""
    rembg.fails = True
    result = imaging.remove_background(white_card())
    assert result.getpixel((0, 0))[3] == 0 and result.getpixel((20, 20))[3] == 255
    assert "rembg failed, using the simple method" in capsys.readouterr().out


def test_without_the_ai_model_nothing_is_used(monkeypatch):
    """Without the AI model: it isn't tried."""
    import sys
    monkeypatch.setitem(sys.modules, "rembg", None)                 # not installed: import fails
    assert REMBG(white_card()) is None


def test_the_edge_of_an_image_on_white_has_no_halo():
    """A sprite drawn smooth on white (a screenshot or a JPEG) has pale pixels around it: they become see-through,
    and lose the white, instead of making a white line."""
    big = white_card().resize((400, 400), Image.NEAREST)
    im = big.resize((40, 40), Image.LANCZOS)                       # smooth edge, between red and white
    result = imaging.remove_background(im)
    alphas = {result.getpixel((x, 20))[3] for x in range(40)}
    assert 0 in alphas and 255 in alphas and any(0 < a < 255 for a in alphas)
    for x in range(40):
        r, g, b, a = result.getpixel((x, 20))
        if 0 < a < 255:
            before = im.getpixel((x, 20))
            assert g < before[1]                                    # less white than it was
            on_white = [round(c * a / 255 + 255 * (1 - a / 255)) for c in (r, g, b)]
            assert all(abs(c - o) <= 2 for c, o in zip(on_white, before))     # on white it looks the same


def test_a_small_pixel_art_image_is_enlarged_by_whole_steps():
    """A small pixel art image: enlarged by whole steps."""
    medal = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    ImageDraw.Draw(medal).rectangle((2, 2, 13, 13), fill=(220, 180, 40, 255))
    fitted = imaging.fit_sprite(medal, 100, 100)
    assert fitted.size == (96, 96)                                  # 12 pixels, 8 times
    colours = {fitted.getpixel((x, y)) for x in range(fitted.width) for y in range(fitted.height)}
    assert colours == {(220, 180, 40, 255)}                         # sharp: no mixed colours


# ---------- the map ----------
def test_a_long_note_below_the_map_is_split_after_commas():
    """A long note below the map: split after commas."""
    from app.rendering.text import cached_font
    font = cached_font(style.LEGEND_SIZE, False)
    text = "Not on the map: " + ", ".join(f"Secret Place {n}" for n in range(30))
    lines = region_map._wrap(text, font, 800)
    assert len(lines) > 1 and ", ".join(line.rstrip(",") for line in lines) == text
    assert all(font.getlength(line) <= 800 for line in lines)


def test_a_game_without_a_map_only_makes_the_list(game, monkeypatch, tmp_path, capsys):
    """A game just added to games.json, before its map: encounters mode still makes the list."""
    from app.core import settings
    game("emerald")
    monkeypatch.setitem(settings.GAMES, "emerald", {k: v for k, v in settings.GAMES["emerald"].items() if k != "maps"})
    render_map(["Route 101"], str(tmp_path / "map.png"))
    assert not (tmp_path / "map.png").exists() and "There's no map for Emerald" in capsys.readouterr().out


def test_a_big_image_is_made_smaller_smoothly():
    """A big image: made smaller smoothly."""
    medal = Image.new("RGBA", (300, 200), (0, 0, 0, 0))
    ImageDraw.Draw(medal).ellipse((0, 0, 299, 199), fill=(220, 180, 40, 255))
    fitted = imaging.fit_sprite(medal, 90, 90)
    assert fitted.size == (90, 60)
