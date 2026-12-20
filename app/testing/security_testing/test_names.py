"""Names typed by the player, or written in the lists, become names of folders and files. Whatever they are, they must
stay inside the project: "../..", absolute paths, the names Windows reserves... `watch` records every file written."""
import os

import pytest
from conftest import COPY, fill, inside, written_outside

from app.core import paths, settings
from app.core.naming import safe_filename, slug
from app.downloads import pokemon
from app.modes import box, gym, reset
from app.run import lists, run_config

ESCAPES = ["../../evil", "..\\..\\evil", "/etc/passwd", "C:\\Windows\\System32", "~/evil", "%APPDATA%\\evil",
           "$HOME/evil", "evil\x00.png", "..", ".", "CON", "a" * 300, ".venv", ".git", "app"]


def short(name):
    """The name of a case in the reports."""
    return name if len(name) < 30 else f"{name[:10]}... ({len(name)} characters)"


IN_LISTS = [name for name in ESCAPES[:8] if "\x00" not in name]     # Excel can't keep that character


@pytest.mark.parametrize("name", ESCAPES, ids=short)
def test_names_of_files_have_no_path(name):
    for clean in (safe_filename(name), slug(name)):
        assert not any(c in clean for c in "/\\:\x00~%$") and ".." not in clean


TOO_LONG = pytest.mark.xfail(strict=True, reason="Finding: a very long romhack name makes init_run fail, as Windows "
                                                "limits the length of the name of a folder")


@pytest.mark.parametrize("romhack", [pytest.param(name, marks=TOO_LONG) if len(name) > 200 else name
                                     for name in ESCAPES if name not in ("..", ".")],     # those are asked again
                         ids=short)
def test_a_romhack_name_cannot_choose_the_folder(new_run, watch, romhack):
    with watch() as seen:
        new_run(romhack=romhack)
    assert len(paths.runs()) == 1 and os.path.dirname(paths.RUN) == settings.ROOT
    assert not written_outside(seen, COPY) and not inside(paths.RUN, settings.APP)


@pytest.mark.parametrize("name", ESCAPES[:8])
def test_a_history_name_cannot_choose_the_folder(new_run, answers, watch, name):
    new_run()
    with watch() as seen:
        answers("", name, "", "reset")
        reset.run()
    (kept,) = os.listdir(settings.HISTORY)
    assert os.path.isdir(os.path.join(settings.HISTORY, kept))
    assert not written_outside(seen, COPY)


@pytest.mark.parametrize("name", IN_LISTS)
def test_pokemon_names_in_the_list_cannot_choose_the_file(new_run, answers, watch, name):
    new_run()
    fill([(name, "Nick", name + "*")])
    with watch() as seen:
        answers("")
        box.run()
    assert not written_outside(seen, paths.RUN, settings.SHARED_SPRITES)
    assert all(inside(pokemon.sprite_path(name, shiny), settings.SHARED_SPRITES) for shiny in (False, True))


@pytest.mark.parametrize("name", IN_LISTS)
def test_nicknames_and_locations_are_only_text(new_run, answers, watch, name):
    new_run()
    fill([("Onix", name, "Zubat")])
    with watch() as seen:
        answers("", name)
        gym.run()
    assert not written_outside(seen, paths.RUN, settings.SHARED_SPRITES)


@pytest.mark.xfail(strict=True, reason="Finding: a nickname that starts with = is saved in gym_list.xlsx as a formula, "
                                       "which Excel runs when the file is opened")
def test_a_nickname_is_saved_as_text_and_not_as_a_formula(new_run):
    new_run()
    lists.save_team("Roxanne", [("Onix", '=HYPERLINK("http://example.com","x")', "Zubat", "")])
    import openpyxl
    cell = openpyxl.load_workbook(paths.GYM_LIST).worksheets[0]["B2"]
    assert cell.data_type == "s"


@pytest.mark.xfail(strict=True, reason="Finding: an image name edited in run_config.json, such as ../../secret.png, is "
                                       "read from outside the folder of the run")
@pytest.mark.parametrize("part", ["players", "leaders"])
def test_images_named_in_run_config_stay_in_the_run(new_run, answers, monkeypatch, part):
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
    answers("1", "Onyx")
    try:
        gym.run()
    finally:
        os.remove(secret)
    assert not [path for path in opened if os.path.realpath(path) == os.path.realpath(secret)]
