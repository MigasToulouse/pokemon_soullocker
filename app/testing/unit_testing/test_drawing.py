"""The parts of the images, function by function: groups of leaders, the Elite Four's wheel, the stars of a shiny
Pokémon and the empty slot of a Pokémon without an image."""
from math import hypot

from PIL import Image, ImageDraw

from app import imaging
from app.rendering import sparkles, style, table


def sprite(size=(40, 60), colour=(200, 40, 40, 255)):
    im = Image.new("RGBA", (size[0] + 10, size[1] + 10), (0, 0, 0, 0))
    ImageDraw.Draw(im).rectangle((5, 5, size[0] + 4, size[1] + 4), fill=colour)
    return im


# ---------- leaders ----------
def test_compose_row_puts_them_side_by_side_at_one_height():
    row = imaging.compose_row([sprite((40, 60)), sprite((30, 30)), sprite((90, 120))], 300, gap=20)
    assert row.height == 300 and row.width == 200 + 300 + 225 + 2 * 20
    assert row.getpixel((100, 150))[3] == 255 and row.getpixel((210, 150))[3] == 0       # a gap between them


def test_zigzag_goes_from_one_radius_to_the_other():
    points = imaging._zigzag(120, 0, 50, 110)
    assert len(points) == 5 and points[0] == (170, 120) and points[-1] == (230, 120)
    assert points[1][1] != 120                                     # the middle ones zigzag


def test_the_wheel_has_the_champion_in_the_middle_and_the_rest_around():
    members = [sprite(colour=(0, 0, 255, 255)) for _ in range(4)]
    champion = sprite(colour=(0, 255, 0, 255))
    wheel = imaging.compose_wheel(members, champion, 480, (255, 210, 60), (255, 255, 255),
                                  [(40, 50, 110), (15, 20, 50)])
    assert wheel.size == (480, 480)
    assert wheel.getpixel((0, 0))[3] == 0                          # outside the circle

    def colours(near):
        return {wheel.getpixel((x, y))[:3] for x in range(480) for y in range(480)
                if wheel.getpixel((x, y))[3] == 255 and hypot(x - 240, y - 240) < near}

    assert (0, 255, 0) in colours(80)                              # the champion, in the inner circle
    top = {wheel.getpixel((240, y))[:3] for y in range(20, 120)}
    assert (0, 0, 255) in top                                      # the first member, at the top


def test_the_wheel_without_a_champion_is_drawn_too():
    wheel = imaging.compose_wheel([sprite(), sprite()], None, 240, (255, 210, 60), (255, 255, 255),
                                  [(40, 50, 110), (15, 20, 50)])
    assert wheel.size == (240, 240)


# ---------- shiny ----------
def test_mix_goes_from_one_colour_to_the_other():
    assert sparkles._mix((0, 100, 200), (100, 100, 0), 0.25) == (25, 100, 150)


def test_a_star_is_gold_and_see_through_around_it():
    star = sparkles.star(20)
    assert star.width == star.height
    assert star.getpixel((0, 0))[3] == 0
    r, g, b, a = star.getpixel((star.width // 2, star.height // 2))
    assert a == 255 and r > b and g > b                            # a yellow, not white or grey


def test_add_sparkles_keeps_the_sprite_in_the_middle_with_stars_around():
    pokemon = sprite((60, 60), (60, 60, 200, 255))
    canvas = sparkles.add_sparkles(pokemon, 200, 160)
    assert canvas.size == (200, 160)
    assert canvas.getpixel((100, 80)) == (60, 60, 200, 255)
    stars = {(x, y) for x in range(200) for y in range(160)
             if canvas.getpixel((x, y))[3] > 200 and canvas.getpixel((x, y))[:3] != (60, 60, 200)}
    assert len(stars) > 50 and len(style.STARS) > 0


# ---------- a Pokémon without an image ----------
def test_draw_placeholder_is_a_slot_with_the_name():
    im = Image.new("RGB", (400, 300), "black")
    table.draw_placeholder(ImageDraw.Draw(im), 200, 150, "Mew")
    s = style.SPRITE_BOX - 40
    assert im.getpixel((200 - s // 2 + 20, 150)) == (248, 252, 249)        # the slot
    assert im.getpixel((5, 5)) == (0, 0, 0)                                # nothing outside it
    assert (120, 150, 130) in {im.getpixel((x, 150)) for x in range(150, 250)}    # the name


def test_a_screenshot_saved_as_a_players_image_loses_its_border(draw, monkeypatch):
    """When a trainer can't be downloaded, the player saves an image of their own: a screenshot has an opaque border,
    which is cut."""
    import os

    from app.core import paths
    os.makedirs(paths.TRAINER_SPRITES)
    screenshot = Image.new("RGBA", (120, 160), (0, 0, 0, 255))
    ImageDraw.Draw(screenshot).rectangle((4, 4, 115, 155), fill=(40, 90, 200, 255))
    screenshot.save(os.path.join(paths.TRAINER_SPRITES, "none.png"))     # the image of both players in draw
    fitted = []
    real = table.fit_sprite
    monkeypatch.setattr(table, "fit_sprite", lambda im, *a: fitted.append(im) or real(im, *a))
    draw([("Onix", "Onyx", "Zubat", "Route 1")])
    players = [im for im in fitted if im.size == (112, 152)]
    assert len(players) == 2 and all(im.getpixel((0, 0)) == (40, 90, 200, 255) for im in players)
