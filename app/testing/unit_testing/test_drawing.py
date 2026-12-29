"""The parts of the images, function by function: groups of leaders, the Elite Four's wheel, the stars of a shiny
Pokémon, the empty slot of a Pokémon without an image and the words of the VS banner."""
from math import hypot

from PIL import Image, ImageDraw

from app import imaging
from app.rendering import sparkles, style, table, vs_banner, wiped


def sprite(size=(40, 60), colour=(200, 40, 40, 255)):
    im = Image.new("RGBA", (size[0] + 10, size[1] + 10), (0, 0, 0, 0))
    ImageDraw.Draw(im).rectangle((5, 5, size[0] + 4, size[1] + 4), fill=colour)
    return im


# ---------- leaders ----------
def test_compose_row_puts_them_side_by_side_at_one_height():
    """Leader images of different sizes: side by side, at one height."""
    row = imaging.compose_row([sprite((40, 60)), sprite((30, 30)), sprite((90, 120))], 300, gap=20)
    assert row.height == 300 and row.width == 200 + 300 + 225 + 2 * 20
    assert row.getpixel((100, 150))[3] == 255 and row.getpixel((210, 150))[3] == 0       # a gap between them


def test_zigzag_goes_from_one_radius_to_the_other():
    """The zigzag of the banner: between its two radiuses."""
    points = imaging._zigzag(120, 0, 50, 110)
    assert len(points) == 5 and points[0] == (170, 120) and points[-1] == (230, 120)
    assert points[1][1] != 120                                     # the middle ones zigzag


def test_the_wheel_has_the_champion_in_the_middle_and_the_rest_around():
    """The Elite Four wheel: the champion in the middle, the rest around."""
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
    """The Elite Four wheel without a champion image: still drawn."""
    wheel = imaging.compose_wheel([sprite(), sprite()], None, 240, (255, 210, 60), (255, 255, 255),
                                  [(40, 50, 110), (15, 20, 50)])
    assert wheel.size == (240, 240)


# ---------- shiny ----------
def test_mix_goes_from_one_colour_to_the_other():
    """Mixing two colours: from one to the other."""
    assert sparkles._mix((0, 100, 200), (100, 100, 0), 0.25) == (25, 100, 150)


def test_a_star_is_gold_and_see_through_around_it():
    """A shiny star: gold, and see-through around it."""
    star = sparkles.star(20)
    assert star.width == star.height
    assert star.getpixel((0, 0))[3] == 0
    r, g, b, a = star.getpixel((star.width // 2, star.height // 2))
    assert a == 255 and r > b and g > b                            # a yellow, not white or grey


def test_add_sparkles_keeps_the_sprite_in_the_middle_with_stars_around():
    """A shiny sprite: in the middle, with stars around."""
    pokemon = sprite((60, 60), (60, 60, 200, 255))
    canvas = sparkles.add_sparkles(pokemon, 200, 160)
    assert canvas.size == (200, 160)
    assert canvas.getpixel((100, 80)) == (60, 60, 200, 255)
    stars = {(x, y) for x in range(200) for y in range(160)
             if canvas.getpixel((x, y))[3] > 200 and canvas.getpixel((x, y))[:3] != (60, 60, 200)}
    assert len(stars) > 50 and len(style.STARS) > 0


# ---------- a Pokémon without an image ----------
def test_draw_placeholder_is_a_slot_with_the_name():
    """A missing image: a slot with the name."""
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
    draw([("Onix", "Onyx", "Machop", "Route 1")])
    players = [im for im in fitted if im.size == (112, 152)]
    assert len(players) == 2 and all(im.getpixel((0, 0)) == (40, 90, 200, 255) for im in players)


# ---------- VS banner ----------
def test_a_gym_table_always_has_six_rows(draw):
    """A team of one is as tall as a full one: the other rows are left empty."""
    pair = ("Onix", "Onyx", "Machop", "Route 1")
    one, six = draw([pair], slots=6), draw([pair] * 6, slots=6)
    assert one.size == six.size and draw([pair]).height < one.height
    row = style.HEADER_H + style.TITLE_H + style.ROW_H * 5 // 2        # in the middle of the third row
    assert one.getpixel((style.COL_W[0] // 2, row)) != six.getpixel((style.COL_W[0] // 2, row))


def test_power_text_is_slanted_letters_with_an_outline():
    """The VS text: slanted letters with an outline."""
    solid = vs_banner.power_text("Victory!", 80, (255, 205, 40), (255, 205, 40))
    colours = {colour for _, colour in solid.getcolors(100000)}
    assert (255, 205, 40, 255) in colours and (25, 15, 40, 255) in colours                 # the fill and the outline
    assert vs_banner.power_text("VS", 230, *vs_banner.VS_GRADIENT, box=(600, 360)).size == (600, 360)


def test_fitted_power_text_fits_the_width():
    """A long VS text: made smaller to fit the width."""
    letters = vs_banner.fitted_power_text("Get Ready!", 96, 300, *vs_banner.VS_GRADIENT)
    left, _, right, _ = letters.getbbox()
    assert right - left <= 300
    tiny = vs_banner.fitted_power_text("Get Ready!", 96, 5, *vs_banner.VS_GRADIENT)       # the smallest there is
    assert tiny.getbbox()[2] - tiny.getbbox()[0] > 5


def banner(won, number=1, medal=None, defeat=False):
    img = Image.new("RGBA", (1280, 520), (0, 0, 0, 255))
    vs_banner.draw_vs_banner(img, 0, 0, 1280, 520, sprite((200, 200), (200, 40, 40, 255)), "Falkner", number,
                             medal=medal, won=won, defeat=defeat)
    return img


def test_a_gym_lost_has_defeat_the_broken_ball_and_the_laurel():
    """gym_finish's banner of a gym lost: the leader in colour, and the laurel and the broken ball over it."""
    before, lost = banner(False), banner(False, defeat=True)
    colours = {colour for _, colour in lost.getcolors(1000000)}
    assert (200, 40, 40, 255) in colours                                                    # the leader in colour
    for part in ((0, 380, 480, 500), (520, 150, 700, 330), (700, 0, 1280, 400)):     # Defeat!, the ball, the laurel
        assert before.crop(part).tobytes() != lost.crop(part).tobytes()


def test_a_gym_lost_without_its_images_is_drawn_without_them(monkeypatch):
    """The broken ball and the laurel missing from app/static/images: a warning, and the banner without them."""
    monkeypatch.setattr(vs_banner, "static_image", lambda name: None)
    lost = banner(False, defeat=True)
    assert lost.size == (1280, 520)


def test_before_the_gym_the_banner_says_get_ready():
    """gym_start's banner: Get Ready!."""
    before, after = banner(False), banner(True)
    bottom_left = (0, 380, 480, 500)
    assert before.crop(bottom_left).tobytes() != after.crop(bottom_left).tobytes()          # Get Ready! is there
    assert (200, 40, 40, 255) in {colour for _, colour in before.getcolors(1000000)}       # the leader in colour


def test_after_the_gym_the_leader_is_grey_with_victory_across_it():
    """gym_finish's banner: the leader grey, with Victory! across."""
    colours = {colour for _, colour in banner(True).getcolors(1000000)}
    assert (200, 40, 40, 255) not in colours                                               # in greyscale
    assert vs_banner.VICTORY_FILL + (255,) in colours


def test_the_pokeball_cover_is_red_above_and_white_below():
    """The Poké Ball cover: red above, white below."""
    ball = vs_banner.pokeball_cover()
    middle = ball.width // 2
    assert ball.size == (vs_banner.EMBLEM, vs_banner.EMBLEM)
    assert ball.getpixel((middle, middle // 2)) == (220, 30, 40, 255)                     # the red half
    assert ball.getpixel((middle, middle * 3 // 2)) == (245, 245, 245, 255)               # the white half
    assert ball.getpixel((0, 0))[3] == 0                                                  # round


def test_the_medal_is_covered_by_a_pokeball_until_the_gym_is_won():
    """The medal: covered by a Poké Ball until the gym is won."""
    medal = sprite((60, 60), (40, 200, 40, 255))
    centre = (8 + int(1264 * 0.48), 8 + 504 // 2)
    assert banner(False, medal=medal).getpixel(centre) == (210, 210, 210, 255)            # the ball's button
    assert banner(True, medal=medal).getpixel(centre) == (40, 200, 40, 255)               # the medal
    covers = [banner(False, number).getpixel((centre[0], centre[1] - 50)) for number in (1, None)]
    assert covers[0] == (220, 30, 40, 255) and covers[1] != covers[0]                    # none for the Elite Four


def test_the_wiped_stamp_greys_the_banner_and_crosses_it_in_red():
    """A red banner wiped: grey around the stamp, its red ink across the middle, inside the box."""
    img = Image.new("RGBA", (1200, 400), (200, 40, 40, 255))
    wiped.draw_wiped(img, 0, 0, 1200, 400)
    r, g, b, _ = img.getpixel((5, 5))
    assert r == g == b                                              # the corner, outside the stamp
    inks = [img.getpixel((x, 200)) for x in range(300, 900)]
    assert any(p[0] > 150 and p[1] < 60 for p in inks)              # the letters, in red


def test_the_words_of_the_stamp_fit_a_narrow_one():
    """A stamp much wider than high and one much narrower: the words are made smaller to fit inside the border."""
    for w, h in ((1200, 300), (300, 300)):
        plate = wiped.stamp(w, h)
        inner = 2 * max(4, h // 20)                                 # where the inner border is
        word = [plate.getpixel((x, int(h * 0.4)))[1] < 60 for x in range(w)]     # red: little green
        gap = range(inner + 8, 2 * inner)                           # between the inner border and the words
        assert plate.size == (w, h) and any(word[2 * inner:w - 2 * inner])
        assert not any(word[x] for x in gap) and not any(word[w - 1 - x] for x in gap)
