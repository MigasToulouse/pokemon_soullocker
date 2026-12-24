"""Names typed by the player, or written in the lists, become names of folders and files. Whatever they are, they must
stay inside the project: "../..", absolute paths, the names Windows reserves... `watch` records every file written."""
import os

import pytest
from conftest import COPY, fill, inside, written_outside

from app.core import paths, settings
from app.core.naming import safe_filename, slug
from app.downloads import pokemon
from app.modes import box, end_run, gym_finish, gym_start, init_run
from app.run import lists, run_config

ESCAPES = ["../../evil", "..\\..\\evil", "/etc/passwd", "C:\\Windows\\System32", "~/evil", "%APPDATA%\\evil",
           "$HOME/evil", "evil\x00.png", "..", ".", "CON", "a" * 300, ".venv", ".git", "app"]


def short(name):
    """The name of a case in the reports."""
    return name if len(name) < 30 else f"{name[:10]}... ({len(name)} characters)"


IN_LISTS = [name for name in ESCAPES[:8] if "\x00" not in name]     # Excel can't keep that character


@pytest.mark.parametrize("name", ESCAPES, ids=short)
def test_names_of_files_have_no_path(name):
    """Names with paths in them: file names never keep the path."""
    for clean in (safe_filename(name), slug(name)):
        assert not any(c in clean for c in "/\\:\x00~%$") and ".." not in clean


@pytest.mark.parametrize("romhack", [name for name in ESCAPES if name not in ("..", ".") and len(name) < 50],
                         ids=short)                                     # the others are asked again
def test_a_romhack_name_cannot_choose_the_folder(new_run, watch, romhack):
    """A romhack name with a path: the run's folder stays in the project."""
    with watch() as seen:
        new_run(romhack=romhack)
    assert len(paths.runs()) == 1 and os.path.dirname(paths.RUN) == settings.ROOT
    assert not written_outside(seen, COPY) and not inside(paths.RUN, settings.APP)


@pytest.mark.parametrize("typed", ["..", "a" * 51, "a" * 300], ids=short)
def test_a_romhack_name_that_cannot_be_a_folder_is_asked_again(answers, capsys, typed):
    """Windows limits the length of paths: a very long name would make init_run fail."""
    left = answers(typed, "Radical Red")
    assert init_run.ask_romhack() == "Radical Red"
    assert not left and "of up to 50 characters" in capsys.readouterr().out


@pytest.mark.parametrize("name", ESCAPES[:8] + ["a" * 300], ids=short)
def test_a_history_name_cannot_choose_the_folder(new_run, answers, watch, name):
    """A history name with a path: the copy stays in history/."""
    new_run()
    with watch() as seen:
        again = [""] if len(name) > 50 else []          # too long: asked again, and Enter keeps the run's name
        answers("", name, *again, "", "end_run")
        end_run.run()
    (kept,) = os.listdir(settings.HISTORY)
    assert os.path.isdir(os.path.join(settings.HISTORY, kept))
    assert not written_outside(seen, COPY)


@pytest.mark.parametrize("name", IN_LISTS)
def test_pokemon_names_in_the_list_cannot_choose_the_file(new_run, answers, watch, name):
    """A Pokémon name with a path in the list: no file outside is read or written."""
    new_run()
    fill([(name, "Nick", name + "*")])
    with watch() as seen:
        answers("")
        box.run()
    assert not written_outside(seen, paths.RUN, settings.SHARED_SPRITES)
    assert all(inside(pokemon.sprite_path(name, shiny), settings.SHARED_SPRITES) for shiny in (False, True))


@pytest.mark.parametrize("name", IN_LISTS)
def test_nicknames_and_locations_are_only_text(new_run, answers, watch, name):
    """Nicknames and locations with paths: only drawn as text."""
    new_run()
    fill([("Onix", name, "Machop")])
    with watch() as seen:
        answers("", name)
        gym_start.run()
        answers("")
        gym_finish.run()
    assert not written_outside(seen, paths.RUN, settings.SHARED_SPRITES)


FORMULAS = ['=HYPERLINK("http://example.com","x")', "+1+1", "-2+3", "@SUM(1)", "=cmd|' /C calc'!A0"]


@pytest.mark.parametrize("nickname", FORMULAS)
def test_a_nickname_is_saved_as_text_and_not_as_a_formula(new_run, nickname):
    """Excel runs a formula when the file is opened: whatever is typed is saved as plain text."""
    new_run()
    lists.save_team("Roxanne", [("Onix", nickname, "Machop", "")])
    import openpyxl
    cell = openpyxl.load_workbook(paths.GYM_LIST).worksheets[0]["B2"]
    assert cell.data_type == "s" and cell.value == nickname
    assert lists.load_teams()["roxanne"][0][1] == nickname


@pytest.mark.parametrize("nickname", FORMULAS)
def test_a_mark_keeps_a_nickname_as_text(new_run, nickname):
    """A mark after a nickname with a path: still only text."""
    new_run()
    fill([("Onix", nickname, "Machop")])
    lists.mark({nickname: "+"})
    import openpyxl
    cell = openpyxl.load_workbook(paths.POKEMON_LIST).worksheets[0]["B2"]
    assert cell.data_type == "s" and cell.value == nickname + "+"


def test_a_formula_written_in_the_list_is_read_as_its_text(new_run, answers):
    """A formula the player put in pokemon_list.xlsx is read as written, never as what Excel calculated."""
    new_run()
    fill([("Onix", "=1+1", "Machop")])
    assert lists.load_rows(quiet=True)[0][1] == "=1+1"


@pytest.mark.parametrize("part", ["players", "leaders"])
def test_images_named_in_run_config_stay_in_the_run(new_run, answers, monkeypatch, part):
    """An image in run_config.json with a path: only read inside the run."""
    new_run()
    fill()
    secret = os.path.join(os.path.dirname(settings.ROOT), "secret.png")
    from PIL import Image
    Image.new("RGBA", (8, 8), "red").save(secret)
    config = run_config.load()
    for entry in config[part]:
        entry["image"] = os.path.relpath(secret, paths.LEADER_SPRITES if part == "leaders" else paths.TRAINER_SPRITES)
    run_config.save(config)
    for folder in (paths.LEADER_SPRITES, paths.TRAINER_SPRITES):
        for name in os.listdir(folder):
            os.remove(os.path.join(folder, name))
    opened = []
    real = Image.open
    monkeypatch.setattr(Image, "open", lambda path, *a, **k: opened.append(str(path)) or real(path, *a, **k))
    try:
        with pytest.raises(SystemExit, match="isn't the name of an image of the run"):
            gym_start.run()
    finally:
        os.remove(secret)
    assert not [path for path in opened if os.path.realpath(path) == os.path.realpath(secret)]
