"""Names, marks, questions, files and the folders of the runs."""
import os

import pytest

from app.core import paths, prompts, settings, web
from app.core.naming import SPECIAL_NAMES, game_key, leader_slugs, ordinal, pokemon_name, safe_filename, slug
from app.core.pairs import (
    clean_nick,
    is_dead,
    is_overdrive,
    is_starter,
    is_tribute,
    is_unknown,
    split_gender,
    split_marks,
    split_region,
)


# ---------- names ----------
@pytest.mark.parametrize("name, expected", [
    ("Mr. Mime", "mr-mime"), ("Nidoran♀", "nidoran-f"), ("Nidoran♂", "nidoran-m"), ("Farfetch'd", "farfetchd"),
    ("Flabébé", "flabebe"), ("Type: Null", "type-null"), ("  Tapu Koko ", "tapu-koko"), ("Ho-Oh", "ho-oh"),
])
def test_slug(name, expected):
    """Names with spaces, accents and symbols: their slug."""
    assert slug(name) == expected


def test_special_names_give_their_slug_back():
    """Names whose slug is special (Mr. Mime, Farfetch'd...): their own slug."""
    assert {slug(name): name for name in SPECIAL_NAMES.values()} == SPECIAL_NAMES


def test_pokemon_name():
    """Slugs (tapu-koko, mr-mime): their names to show."""
    assert pokemon_name("tapu-koko") == "Tapu Koko"
    assert pokemon_name("mr-mime") == "Mr. Mime"


@pytest.mark.parametrize("typed", ["ultrasun", "Ultra Sun", "Pokémon Ultra Sun", "ULTRA-SUN", " pokemon ultrasun "])
def test_game_key(typed):
    """A game typed in different ways: its key."""
    assert game_key(typed) == "ultrasun"


def test_every_game_is_found_by_its_name():
    """Every game of games.json: found by its name."""
    assert all(game_key(game["name"]) == key for key, game in settings.GAMES.items())


def test_leader_slugs():
    """Leader names, one and several (Tate & Liza): the names their files may have."""
    assert leader_slugs("Norman") == ["norman"]
    assert leader_slugs("Tate & Liza") == ["tateandliza", "tate-liza", "tate"]


def test_safe_filename():
    """Names with symbols and paths: a file name without them."""
    assert safe_filename("Radical Red: v4.1") == "Radical_Red_v4_1"
    assert safe_filename("Tate & Liza") == "Tate_and_Liza"
    assert safe_filename("../..\\") == ""


@pytest.mark.parametrize("n, expected", [(1, "1st"), (2, "2nd"), (3, "3rd"), (4, "4th"), (11, "11th"), (12, "12th"),
                                         (21, "21st"), (112, "112th")])
def test_ordinal(n, expected):
    """Numbers: 1st, 2nd, 3rd, 11th..."""
    assert ordinal(n) == expected


# ---------- marks in the list ----------
def test_dead_pairs():
    """Nicknames with + and without: which are dead, and their names."""
    assert is_dead("Onyx+") and is_dead("Onyx+ ") and not is_dead("Onyx") and not is_dead("O+nyx")
    assert clean_nick("Onyx+ ") == "Onyx"


@pytest.mark.parametrize("nick, split", [
    ("Rocky", ("Rocky", "")), ("Rocky+", ("Rocky", "+")), ("Rocky#", ("Rocky", "#")), ("Rocky#+", ("Rocky", "#+")),
    ("Rocky + # ", ("Rocky", "+#")), ("#", ("", "#")), ("Ro#cky", ("Ro#cky", "")), ("Rocky^+", ("Rocky", "^+")),
    ("Rocky+ ^", ("Rocky", "+^")),
])
def test_split_marks_takes_both_marks_off_in_any_order(nick, split):
    """Nicknames with + and # in either order: both taken off."""
    assert split_marks(nick) == split


def test_is_tribute():
    """Nicknames with # and +: which are tributed."""
    assert is_tribute("Rocky#") and is_tribute("Rocky#+") and is_tribute("Rocky+#") and not is_tribute("Rocky+")
    assert not is_dead("Rocky#") and is_dead("Rocky#+") and clean_nick("Rocky#+") == "Rocky"


def test_is_overdrive():
    """Nicknames with ^, # and +: soul overdrive, and # nullified by it."""
    assert is_overdrive("Rocky^") and is_overdrive("Rocky^+") and not is_overdrive("Ro^cky") and not is_dead("Rocky^")
    assert is_tribute("Rocky#") and not is_tribute("Rocky^#") and not is_tribute("Rocky#^+")    # nullified
    assert clean_nick("Rocky^+") == "Rocky"


def test_unknown_pokemon():
    """Empty and ? cells: unknown; Unown isn't."""
    assert is_unknown("") and is_unknown("?") and not is_unknown("Unown")


# ---------- questions ----------


def test_yes_no_default(answers):
    """Enter at a yes/no question: its default."""
    answers("", "")
    assert prompts.ask_yes_no("?", default=False) is False
    assert prompts.ask_yes_no("?", default=True) is True


def test_columns_go_from_top_to_bottom():
    """A long list of options: shown in columns, read downwards."""
    lines = prompts.in_columns(["a", "b", "c", "d", "e"], rows=2).splitlines()
    assert [line.split() for line in lines] == [["a", "c", "e"], ["b", "d"]]


def test_numbered_options_can_be_typed_by_name_or_number():
    """Numbered options: chosen by name or by number."""
    options = ["Onyx", "7", "Bird"]
    assert prompts.numbered(options).split() == ["1.", "Onyx", "2.", "7", "3.", "Bird"]
    assert prompts.numbered([f"N{n}" for n in range(1, 11)]).startswith("     1. N1")       # aligned to 10
    assert [prompts.pick(typed, options) for typed in ("bird", " 3 ", "7", "4", "0", "Mud", "")] == \
        ["Bird", "Bird", "7", None, None, None, None]       # 7 is a name, not the 7th
    assert prompts.pick("Bird+", options, key=lambda name: name.rstrip("+").lower()) == "Bird"
    assert prompts.from_number("2", [("a", 1), ("b", 2)]) == ("b", 2) and prompts.from_number("b", ["b"]) is None


# ---------- files ----------


def test_download(internet, tmp_path):
    """A download: the file saved whole, with no temporary file left."""
    web.download_url("https://example.com/a.png", str(tmp_path / "a.png"))
    assert (tmp_path / "a.png").read_bytes().startswith(b"\x89PNG")
    assert os.listdir(tmp_path) == ["a.png"]


# ---------- runs ----------
def _make(*names):
    for name in names:
        os.makedirs(paths.new_run(name))


def test_without_runs_there_is_no_active_one():
    """No run: no active one."""
    assert paths.runs() == [] and paths.active_run() is None


def test_the_only_run_is_the_active_one():
    """One run: it's the active one."""
    _make("Emerald")
    assert paths.run_name(paths.active_run()) == "Emerald"


def test_with_several_runs_one_has_to_be_chosen():
    """Several runs: the one in .active_run."""
    _make("Emerald", "Red")
    assert paths.active_run() is None
    paths.activate(paths.new_run("Red"))
    assert paths.run_name(paths.active_run()) == "Red"
    assert paths.RUN == paths.new_run("Red") and paths.POKEMON_LIST.startswith(paths.RUN)


def test_a_removed_run_is_not_active():
    """The run in .active_run removed: no active one."""
    _make("Emerald", "Red", "Gold")
    paths.activate(paths.new_run("Gold"))
    os.rmdir(paths.new_run("Gold"))
    assert paths.active_run() is None


# ---------- packages, log and downloads ----------
def test_a_package_counts_only_if_it_is_whole():
    """A package half installed: counted as missing."""
    from app.core import dependencies
    assert dependencies._installed("pytest", "pytest")
    assert not dependencies._installed("a-package-that-is-not-there", "nothing")
    assert not dependencies._installed("pytest", "a_module_that_is_not_there")    # an interrupted installation
    assert dependencies.ready()             # the tests run with the required packages


def test_the_log_is_started_once(monkeypatch, tmp_path):
    """The log started twice: one handler."""
    import logging

    from app.core import log
    monkeypatch.setattr(log, "LOG_FILE", str(tmp_path / "soullocker.log"))
    try:
        log.start_log("box")
        log.start_log("box again")          # e.g. a mode that starts another one in the same program
        assert sum(isinstance(h, logging.handlers.RotatingFileHandler) for h in log.log.handlers) == 1
    finally:
        for handler in list(log.log.handlers):
            if not isinstance(handler, logging.NullHandler):
                handler.close()
                log.log.removeHandler(handler)
    assert (tmp_path / "soullocker.log").read_text(encoding="utf-8").count("----------") == 1


def test_a_download_waits_at_most_30_seconds(monkeypatch):
    """A download: its time limit is 30 seconds."""
    import urllib.request
    opened = []
    monkeypatch.setattr(urllib.request, "urlopen", lambda request, timeout: opened.append((request, timeout)))
    OPEN("https://pokeapi.co/api/v2/pokemon/onix")
    (request, timeout), = opened
    assert timeout == 30 and request.get_header("User-agent") == settings.UA["User-Agent"]


OPEN = web._open        # the real one: the tests replace it with a pretend internet


@pytest.mark.parametrize("key, split", [("pikachu-f", ("pikachu", "female")), ("meowstic-m", ("meowstic", "male")),
                                        ("onix", ("onix", None)), ("nidoran-f", ("nidoran-f", None)),
                                        ("nidoran-m", ("nidoran-m", None)), ("porygon-z", ("porygon-z", None)),
                                        ("f", ("f", None))])
def test_split_gender_takes_the_mark_off(key, split):
    """Names with -f and -m: the species and the gender."""
    assert split_gender(key) == split


@pytest.mark.parametrize("key, split", [("meowth-g", ("meowth", "galar")), ("diglett-a", ("diglett", "alola")),
                                        ("growlithe-h", ("growlithe", "hisui")), ("wooper-p", ("wooper", "paldea")),
                                        ("diglett-alola", ("diglett-alola", None)), ("onix", ("onix", None)),
                                        ("ho-oh", ("ho-oh", None)), ("g", ("g", None))])
def test_split_region_takes_the_mark_off(key, split):
    """Names with -a, -g, -h, -p: the species and the region."""
    assert split_region(key) == split


@pytest.mark.parametrize("location, starter", [("Starter", True), (" starter ", True), ("Route 1", False), ("", False)])
def test_is_starter_goes_by_the_location(location, starter):
    """The location Starter: the starter pair."""
    assert is_starter(("Onix", "Onyx", "Machop", location, "Roxanne")) is starter
