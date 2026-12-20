"""Downloads that fail, or that aren't what they should, and images that are missing: the program goes on without them
and says what to do."""
import os

import pytest
from conftest import fill, png

from app.core import paths, settings, web
from app.downloads import leaders, medals, static_data, trainers
from app.modes import box, gym, init_run
from app.rendering import region_map, render_map, style
from app.run import run_config


def test_init_run_without_internet_still_finishes(answers, monkeypatch, capsys):
    def offline(url):
        raise OSError("no internet")

    monkeypatch.setattr(web, "_open", offline)
    answers("Emerald", "", "1", "", "", "b", "Ana", "g", "Beto")
    init_run.run()
    assert run_config.load()["game"] == "emerald"
    shown = capsys.readouterr().out
    assert "Save your own images" in shown and "couldn't get the Pokédex" in shown


def test_a_pokemon_without_an_image_does_not_stop_it(draw, monkeypatch, capsys):
    def nothing(url):
        raise OSError("not found")

    monkeypatch.setattr(web, "_open", nothing)
    assert draw([("Agumon", "Nick", "Zubat", "Route 1")]).width == style.W
    assert "Agumon" in capsys.readouterr().out


@pytest.mark.xfail(strict=True, reason="Finding: a download that isn't an image (an error page, for example) is saved "
                                       "as the sprite, and then the program fails with an error it doesn't explain")
def test_a_sprite_that_is_not_an_image_does_not_stop_it(draw, internet):
    internet.answers["/sprites/pokemon/"] = b"<html>Too many requests</html>"
    assert draw([("Onix", "Onyx", "Zubat", "Route 1")]).width == style.W


def test_a_leader_image_that_is_not_an_image_is_not_kept(new_run, internet, answers, capsys):
    internet.answers["sprites/trainers/"] = b"<html>Not found</html>"
    internet.answers["syncpairs/"] = b"<html>Not found</html>"
    new_run()
    assert "no image found" in capsys.readouterr().out
    assert os.listdir(paths.LEADER_SPRITES) == []


def test_a_leader_image_is_downloaded_again_for_gym(new_run, answers, internet):
    new_run()
    fill()
    for name in os.listdir(paths.LEADER_SPRITES):
        os.remove(os.path.join(paths.LEADER_SPRITES, name))
    os.remove(os.path.join(paths.MEDAL_SPRITES, os.listdir(paths.MEDAL_SPRITES)[0]))
    answers("1", "Onyx")
    gym.run()
    assert os.path.exists(leaders.leader_path(1, "Roxanne")) and os.listdir(paths.GYMS)


def test_gym_without_leader_image_or_medal_only_warns(new_run, answers, internet, capsys):
    new_run()
    fill()
    for folder in (paths.LEADER_SPRITES, paths.MEDAL_SPRITES):
        for name in os.listdir(folder):
            os.remove(os.path.join(folder, name))
    internet.answers[""] = OSError("no internet")
    answers("1", "Onyx")
    gym.run()
    shown = capsys.readouterr().out
    assert "couldn't download an image for Roxanne" in shown and "medal" in shown and os.listdir(paths.GYMS)


def test_elite_four_without_image_only_warns(new_run, answers, capsys):
    new_run()
    fill()
    os.remove(leaders.elite_four_path())
    answers("e", "Onyx")
    gym.run()
    assert "can't find" in capsys.readouterr().out and os.listdir(paths.GYMS)


def test_a_medal_that_is_not_an_image_is_not_kept(internet, tmp_path, monkeypatch):
    internet.answers["badges"] = b"not a png"
    monkeypatch.setattr(paths, "MEDAL_SPRITES", str(tmp_path))
    with pytest.raises(OSError):
        medals._download_medal("emerald", 1, str(tmp_path / "medal.png"))
    assert os.listdir(tmp_path) == []


def test_the_showdown_index_can_be_missing(internet, capsys):
    internet.answers["sprites/trainers/"] = OSError("down")
    assert "misty" in trainers.showdown_candidates("Misty", [])
    assert "guessing the sprite names" in capsys.readouterr().out


@pytest.mark.parametrize("text", ["", "--1|Brock|\nonix|14|bind"])
def test_wrong_data_for_the_levels_is_an_error(text):
    with pytest.raises(ValueError, match="isn't in the data"):
        static_data.game_levels("red", text)


def test_a_missing_map_image_only_warns(game, tmp_path, monkeypatch):
    game("emerald")
    monkeypatch.setattr(region_map, "map_image", lambda image: None)
    path = str(tmp_path / "map.png")
    render_map(["Route 101"], path)
    assert not os.path.exists(path)


def test_a_huge_image_is_made_smaller(draw, internet):
    internet.answers["/sprites/pokemon/"] = png((3000, 3000))
    assert draw([("Onix", "Onyx", "Zubat", "Route 1")]).width == style.W


def test_box_with_every_download_failing(new_run, answers, internet):
    new_run()
    fill()
    for folder in (settings.POKEMON_SPRITES, settings.SHINY_SPRITES, settings.CEMETERY_SPRITES):
        for name in os.listdir(folder):
            os.remove(os.path.join(folder, name))
    internet.answers[""] = OSError("no internet")
    answers("")
    box.run()
    assert os.path.exists(paths.BOX_IMAGE)
