"""What the program does outside the project: the only places it may download from, the settings of the terminal,
which it only changes when the player says yes, and the files downloaded, which could be made to harm it."""
import os
from urllib.parse import urlparse

import pytest
from conftest import fill, png

from app.core import settings, terminal
from app.modes import box

HOSTS = {urlparse(url.split("{")[0]).netloc for url in [
    settings.POKEAPI_POKEMON_URL, settings.POKEAPI_SPECIES_LIST_URL, *settings.POKEMON_SPRITE_URLS,
    settings.TRAINER_RENDER_URL, settings.SHOWDOWN_TRAINER_INDEX, settings.SHOWDOWN_TRAINER_URL, settings.MEDAL_URL,
    settings.ROUTES_URL, settings.LEAGUES_URL]}


# ---------- internet ----------
def test_it_only_downloads_from_its_sources(new_run, internet, answers):
    new_run("Sword")
    fill([("Onix*", "Onyx+", "Mew")])
    answers("")
    box.run()
    assert internet and {urlparse(url).netloc for url in internet} <= HOSTS
    assert all(url.startswith("https://") for url in internet)


def test_every_source_is_https():
    assert all(urlparse(url).scheme == "https" for url in [
        settings.POKEAPI_POKEMON_URL, *settings.POKEMON_SPRITE_URLS, settings.TRAINER_RENDER_URL,
        settings.SHOWDOWN_TRAINER_URL, settings.MEDAL_URL, settings.ROUTES_URL, settings.LEAGUES_URL])


@pytest.mark.xfail(strict=True, reason="Finding: a downloaded image made to be huge when opened (a decompression bomb) "
                                       "makes the program fail instead of being left out")
def test_a_decompression_bomb_is_left_out(draw, internet):
    internet.answers["/sprites/pokemon/"] = png((14000, 14000), mode="1")
    draw([("Onix", "Onyx", "Zubat", "Route 1")])


# ---------- the settings of the terminal ----------
@pytest.fixture
def profile(tmp_path, monkeypatch):
    """A pretend settings file of the terminal, with something of the user's in it."""
    path = tmp_path / "profile.ps1"
    path.write_bytes(b"# the user's own settings\n")
    monkeypatch.setattr(terminal, "_files", lambda: [(str(path), "utf-8")])
    return path


def test_the_terminal_is_not_changed_without_a_yes(profile, answers, watch):
    left = answers("")
    with watch() as seen:
        terminal.offer()
    assert not left and not seen
    assert profile.read_bytes() == b"# the user's own settings\n"


def test_the_terminal_settings_are_only_added_to(profile, answers, watch):
    answers("yes")
    with watch() as seen:
        terminal.offer()
    assert {path for kind, path in seen} <= {str(profile), str(profile.parent)}       # and its folder, if it's new
    text = profile.read_bytes()
    assert text.startswith(b"# the user's own settings\n") and terminal.NOTE.encode() in text
    terminal.offer()            # already there: it isn't asked or added again
    assert profile.read_bytes() == text


def test_a_powershell_blocked_on_purpose_is_left_alone(monkeypatch):
    monkeypatch.setattr(terminal.shutil, "which", lambda name: name)
    monkeypatch.setattr(terminal, "_policy", lambda name: "blocked")
    monkeypatch.setattr(terminal, "_allow_scripts", lambda name: pytest.fail("the policy was changed"))
    assert terminal._powershells() == []


def test_scripts_are_only_allowed_with_a_yes(monkeypatch, answers):
    monkeypatch.setattr(terminal, "_allow_scripts", lambda name: pytest.fail("the policy was changed"))
    answers("")
    assert terminal._ask_allow_scripts(["powershell"]) == []


def test_the_lines_added_only_work_inside_the_project():
    lines = terminal._powershell_lines() if os.name == "nt" else terminal._sh_lines()
    assert os.path.join(settings.ROOT, "") in lines.replace("''", "'") and "activate" in lines
