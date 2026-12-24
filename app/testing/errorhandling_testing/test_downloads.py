"""Downloads that fail, or that aren't what they should, and images that are missing: the program goes on without them
and says what to do."""
import os

import pytest
from conftest import fill, png

from app.core import paths, settings, web
from app.downloads import leaders, medals, pokemon, static_data, trainers
from app.modes import box, gym_start, init_run
from app.rendering import region_map, render_map, style
from app.run import run_config


def test_init_run_without_internet_still_finishes(answers, monkeypatch, capsys):
    """init_run with every download failing: the run is made, and what's missing is named."""
    def offline(url):
        raise OSError("no internet")

    monkeypatch.setattr(web, "_open", offline)
    answers("Emerald", "", "1", "", "", "", "b", "Ana", "g", "Beto")
    init_run.run()
    assert run_config.load()["game"] == "emerald"
    shown = capsys.readouterr().out
    assert "Save your own images" in shown and "couldn't get the Pokédex" in shown


def test_a_pokemon_without_an_image_does_not_stop_it(draw, monkeypatch, capsys):
    """A Pokémon whose image can't be downloaded: the table is drawn with a slot instead."""
    def nothing(url):
        raise OSError("not found")

    monkeypatch.setattr(web, "_open", nothing)
    assert draw([("Agumon", "Nick", "Machop", "Route 1")]).width == style.W
    assert "Agumon" in capsys.readouterr().out


def test_a_sprite_that_is_not_an_image_does_not_stop_it(draw, internet, capsys):
    """A site answers with an error page: it isn't kept, the next source is tried, and the slot is left empty."""
    internet.answers["/sprites/pokemon/"] = b"<html>Too many requests</html>"
    assert draw([("Onix", "Onyx", "Machop", "Route 1")]).width == style.W
    assert "no sprite found for #" in capsys.readouterr().out
    assert not [name for name in os.listdir(settings.POKEMON_SPRITES) if name.endswith(".png")]
    for source in settings.POKEMON_SPRITE_URLS:                     # every source was tried
        assert any(url.startswith(source.split("{")[0]) for url in internet)


def test_a_leader_image_that_is_not_an_image_is_not_kept(new_run, internet, answers, capsys):
    """The leader's download isn't an image: it isn't saved."""
    internet.answers["sprites/trainers/"] = b"<html>Not found</html>"
    internet.answers["syncpairs/"] = b"<html>Not found</html>"
    new_run()
    assert "no image found" in capsys.readouterr().out
    assert os.listdir(paths.LEADER_SPRITES) == []


def test_a_leader_image_is_downloaded_again_for_gym(new_run, answers, internet):
    """A leader image deleted after init_run: gym_start downloads it again."""
    new_run()
    fill()
    for name in os.listdir(paths.LEADER_SPRITES):
        os.remove(os.path.join(paths.LEADER_SPRITES, name))
    os.remove(os.path.join(paths.MEDAL_SPRITES, os.listdir(paths.MEDAL_SPRITES)[0]))
    answers("1", "Onyx")
    gym_start.run()
    assert os.path.exists(leaders.leader_path(1, "Roxanne")) and os.listdir(paths.GYMS)


def test_gym_without_leader_image_or_medal_only_warns(new_run, answers, internet, capsys):
    """gym_start with no leader image and no medal: a warning, and the image is made."""
    new_run()
    fill()
    for folder in (paths.LEADER_SPRITES, paths.MEDAL_SPRITES):
        for name in os.listdir(folder):
            os.remove(os.path.join(folder, name))
    internet.answers[""] = OSError("no internet")
    answers("1", "Onyx")
    gym_start.run()
    shown = capsys.readouterr().out
    assert "couldn't download an image for Roxanne" in shown and "medal" in shown and os.listdir(paths.GYMS)


def test_elite_four_without_image_only_warns(new_run, answers, capsys):
    """The Elite Four with no image: a warning, and the image is made."""
    new_run()
    fill()
    os.remove(leaders.elite_four_path())
    answers("e", "Onyx")
    gym_start.run()
    assert "can't find" in capsys.readouterr().out and os.listdir(paths.GYMS)


def test_a_medal_that_is_not_an_image_is_not_kept(internet, tmp_path, monkeypatch):
    """The medal's download isn't an image: it isn't saved."""
    internet.answers["badges"] = b"not a png"
    monkeypatch.setattr(paths, "MEDAL_SPRITES", str(tmp_path))
    with pytest.raises(OSError):
        medals._download_medal("emerald", 1, str(tmp_path / "medal.png"))
    assert os.listdir(tmp_path) == []


def test_the_showdown_index_can_be_missing(internet, capsys):
    """Showdown's sprite index can't be downloaded: the trainers are tried by name."""
    internet.answers["sprites/trainers/"] = OSError("down")
    assert "misty" in trainers.showdown_candidates("Misty", [])
    assert "guessing the sprite names" in capsys.readouterr().out


@pytest.mark.parametrize("text", ["", "--1|Brock|\nonix|14|bind"])
def test_wrong_data_for_the_levels_is_an_error(text):
    """The source of the leaders' levels has wrong data: it says so."""
    with pytest.raises(ValueError, match="isn't in the data"):
        static_data.game_levels("red", text)


def test_a_missing_map_image_only_warns(game, tmp_path, monkeypatch):
    """The region map of encounters is missing: a warning, and the table is still made."""
    game("emerald")
    monkeypatch.setattr(region_map, "map_image", lambda image: None)
    path = str(tmp_path / "map.png")
    render_map(["Route 101"], path)
    assert not os.path.exists(path)


def test_a_huge_image_is_made_smaller(draw, internet):
    """A downloaded image far too big: it's made smaller before it's used."""
    internet.answers["/sprites/pokemon/"] = png((3000, 3000))
    assert draw([("Onix", "Onyx", "Machop", "Route 1")]).width == style.W


def test_box_with_every_download_failing(new_run, answers, internet):
    """box without internet: the table is drawn with slots for the missing images."""
    new_run()
    fill()
    for folder in (settings.POKEMON_SPRITES, settings.SHINY_SPRITES, settings.CEMETERY_SPRITES):
        for name in os.listdir(folder):
            os.remove(os.path.join(folder, name))
    internet.answers[""] = OSError("no internet")
    answers("")
    box.run()
    assert os.path.exists(paths.BOX_IMAGE)


def test_a_sprite_missing_from_the_first_source_comes_from_the_next(internet, tmp_path):
    """The first sprite source doesn't have it: the next one is used."""
    from app.downloads import pokemon
    first, second = (url.split("{")[0] for url in settings.POKEMON_SPRITE_URLS[:2])
    internet.answers[first] = OSError("HTTP Error 404: Not Found")         # Pokémon HOME has no image of it
    pokemon.download_pokemon_sprite(151, str(tmp_path / "mew.png"))
    assert [url.split("151")[0] for url in internet] == [first, second]


def test_a_sprite_missing_from_every_source_says_so(internet, tmp_path):
    """No source has the sprite: the Pokémon is named as missing."""
    from app.downloads import pokemon
    for url in settings.POKEMON_SPRITE_URLS:
        internet.answers[url.split("{")[0]] = OSError("HTTP Error 404: Not Found")
    with pytest.raises(RuntimeError, match="no shiny sprite found for #151"):
        pokemon.download_pokemon_sprite(151, str(tmp_path / "mew.png"), shiny=True)


def test_a_computer_without_the_usual_fonts_still_draws(draw, monkeypatch):
    """No usual fonts on the computer: the images are drawn with Pillow's own."""
    from PIL import ImageFont

    from app.rendering import text

    installed = ImageFont.truetype

    def missing(font, *args, **kwargs):
        if isinstance(font, str):                           # a font of the computer: there's none
            raise OSError("cannot open resource")
        return installed(font, *args, **kwargs)             # the one inside Pillow is still there

    monkeypatch.setattr(ImageFont, "truetype", missing)     # e.g. a Linux without DejaVu
    monkeypatch.setattr(text, "_fonts", {})
    assert draw([("Onix", "Onyx", "Machop", "Route 1")]).size[0] > 0


def test_a_name_too_long_for_its_column_is_drawn_small(draw):
    """A nickname or location too long for its column: smaller letters."""
    image = draw([("Onix", "Supercalifragilistic" * 4, "Machop", "Route" * 30)])
    assert image.size[0] > 0


def test_a_leader_missing_from_the_source_is_an_error():
    """The Nuzlocke Tracker files change: if a gym leader isn't in them any more, the levels aren't made up."""
    from conftest import nuzlocke_files
    leagues, _ = nuzlocke_files()
    text = leagues[settings.GAMES["emerald"]["league_file"]].replace("|Roxanne|", "|Someone Else|")
    with pytest.raises(ValueError, match="Roxanne isn't in the data"):
        static_data.game_levels("emerald", text)


def test_a_game_without_locations_in_the_source_stops_init_run(internet, monkeypatch, tmp_path):
    """The source has no locations for the game: init_run stops and says why."""
    from conftest import nuzlocke_files
    _, routes = nuzlocke_files()
    for name, text in routes.items():
        internet.answers[settings.ROUTES_URL.format(name)] = text.encode()
    internet.answers[settings.ROUTES_URL.format(settings.GAMES["emerald"]["route_file"])] = b"# moved somewhere else"
    monkeypatch.setattr(static_data, "LOCATION_ENCOUNTERS", str(tmp_path / "location_encounters.json"))
    with pytest.raises(SystemExit, match="Couldn't create .*no locations for emerald"):
        static_data.restore_missing()
    assert not (tmp_path / "location_encounters.json").exists()


@pytest.mark.parametrize("name, number", [("Aegislash", 681), ("Meowstic", 678), ("Pyroar", 668)])
def test_a_pokemon_with_forms_outside_the_generations_gets_its_image(draw, internet, capsys, name, number):
    """What PokeAPI really answers: the name of the species isn't a Pokémon of /pokemon/, but it is a species."""
    from urllib.error import HTTPError
    internet.answers[f"/pokemon/{name.lower()}"] = HTTPError("", 404, "Not Found", None, None)
    internet.answers[f"/pokemon-species/{name.lower()}"] = f'{{"id": {number}}}'.encode()
    draw([(name, "Blade", "Machop", "Route 1")])
    assert "not found on PokeAPI" not in capsys.readouterr().out
    assert os.path.exists(pokemon.sprite_path(name))
