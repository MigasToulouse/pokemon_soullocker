"""Missing, broken, locked or changed files: the program goes on, or stops saying what to do. It must never fail with an
error it doesn't explain."""
import json
import os

import openpyxl
import pytest
from conftest import fill

from app.core import files, paths, settings, static
from app.modes import box, encounters, gym, init_run
from app.run import lists, run_config


# ---------- locked and interrupted ----------
def test_an_interrupted_save_leaves_the_old_file(tmp_path):
    path = tmp_path / "file.txt"
    path.write_text("old")

    def interrupted(temporary):
        with open(temporary, "w") as f:
            f.write("ha")
        raise KeyboardInterrupt

    with pytest.raises(KeyboardInterrupt):
        files.save_whole(str(path), interrupted)
    assert path.read_text() == "old"


def test_a_locked_file_is_tried_again(answers, capsys):
    left, tries = answers("", ""), []

    def action():
        tries.append(1)
        if len(tries) < 3:
            raise PermissionError
        return "done"

    assert files.retry_if_locked(action, os.path.join(settings.ROOT, "list.xlsx")) == "done"
    assert not left


def test_a_locked_list_is_tried_again(new_run, answers, monkeypatch):
    new_run()
    fill()
    real, tries = openpyxl.load_workbook, []

    def locked(*args, **kwargs):
        tries.append(1)
        if len(tries) == 1:
            raise PermissionError("open in Excel")
        return real(*args, **kwargs)

    monkeypatch.setattr(openpyxl, "load_workbook", locked)
    left = answers("")
    assert len(lists.load_rows(quiet=True)) == 5
    assert not left


# ---------- the run ----------
def test_modes_need_a_run():
    with pytest.raises(SystemExit, match="Use init_run first"):
        box.run()


def test_an_interrupted_init_run_is_noticed(new_run):
    new_run()
    os.remove(paths.RUN_CONFIG)
    with pytest.raises(SystemExit, match="wasn't finished"):
        encounters.run()


@pytest.mark.parametrize("change", [{"players": []}, {"leaders": None}, {"rules": []}, {"game": 3}, {"progress": 1}],
                         ids=str)
def test_a_broken_run_config_is_noticed(new_run, change):
    new_run()
    config = run_config.load()
    with open(paths.RUN_CONFIG, "w", encoding="utf-8") as f:
        json.dump({**config, **change}, f)
    with pytest.raises(SystemExit, match="is not valid"):
        run_config.load()


@pytest.mark.parametrize("text", ["", "{", "null", "[]", "\x00\x01"])
def test_a_damaged_run_config_is_noticed(new_run, text):
    new_run()
    with open(paths.RUN_CONFIG, "w", encoding="utf-8") as f:
        f.write(text)
    with pytest.raises(SystemExit, match="is not valid"):
        run_config.load()


@pytest.mark.xfail(strict=True, reason="Finding: a game that doesn't exist in run_config.json isn't checked, and the "
                                       "program fails with KeyError")
def test_an_unknown_game_in_run_config_is_noticed(new_run, answers):
    new_run()
    fill()
    config = run_config.load()
    config["game"] = "digimon"
    run_config.save(config)
    answers("")
    with pytest.raises(SystemExit):
        box.run()


def test_a_wrong_saved_level_cap_is_ignored(new_run, answers):
    new_run()
    config = run_config.load()
    config["progress"]["level_cap"] = "lots"
    assert run_config.level_cap(config) is None


# ---------- the lists ----------
def test_box_without_pairs(new_run):
    new_run()
    with pytest.raises(SystemExit, match="no Pokémon rows"):
        box.run()


@pytest.mark.parametrize("name", ["pokemon_list", "gym_list"])
def test_a_deleted_list_is_noticed(new_run, answers, name):
    new_run()
    fill()
    os.remove(paths.POKEMON_LIST if name == "pokemon_list" else paths.GYM_LIST)
    answers("")
    with pytest.raises(SystemExit, match="Can't find"):
        gym.run()


@pytest.mark.xfail(strict=True, reason="Finding: a list that isn't an Excel file any more (damaged, or another file "
                                       "saved with its name) makes the program fail with an error it doesn't explain")
def test_a_damaged_list_is_noticed(new_run):
    new_run()
    with open(paths.POKEMON_LIST, "wb") as f:
        f.write(b"this isn't Excel")
    with pytest.raises(SystemExit):
        box.run()


def test_gym_stops_if_rows_of_a_leader_were_deleted(new_run):
    new_run()
    fill()
    wb = openpyxl.load_workbook(paths.GYM_LIST)
    wb.worksheets[0].delete_rows(2, 1)
    wb.save(paths.GYM_LIST)
    with pytest.raises(SystemExit, match="Roxanne"):
        gym.run()


def test_odd_values_in_the_list_are_read_as_text(new_run, answers):
    new_run()
    fill([(25, "Pika", 3.5), ("Onix", 7, "Zubat")])
    rows = lists.load_rows(quiet=True)
    assert rows[:2] == [("25", "Pika", "3.5", "Starter"), ("Onix", "7", "Zubat", "Littleroot Town")]


def test_an_existing_list_is_never_overwritten(new_run, answers):
    new_run()
    fill()
    assert lists.create_lists() == []
    assert len(lists.load_rows(quiet=True)) == 5


# ---------- the files that come with the program ----------
@pytest.mark.parametrize("text", ["{", "[1, 2", ""])
def test_a_damaged_settings_file_stops(tmp_path, text):
    path = tmp_path / "config.json"
    path.write_text(text)
    with pytest.raises(SystemExit, match="not valid JSON"):
        settings._load(str(path))


def test_a_missing_settings_file_stops(tmp_path):
    with pytest.raises(SystemExit, match="Can't find"):
        settings._load(str(tmp_path / "config.json"))


def test_a_missing_data_file_stops(monkeypatch, tmp_path):
    monkeypatch.setattr(static, "LOCATION_ENCOUNTERS", str(tmp_path / "missing.json"))
    with pytest.raises(SystemExit, match="restore it"):
        static.locations("emerald")


def test_a_missing_data_file_is_made_again_or_stops(internet, answers, monkeypatch, tmp_path):
    monkeypatch.setattr("app.downloads.static_data.LEADERS_LEVELS", str(tmp_path / "leaders_levels.json"))
    answers("Emerald", "", "1", "", "", "b", "Ana", "g", "Beto")
    with pytest.raises(SystemExit, match="No run was created"):
        init_run.run()
    assert not paths.runs()


def test_missing_images_of_the_program_only_warn(draw, monkeypatch, capsys):
    """As if somebody deleted app/static/images: the table is drawn without them."""
    original = static.static_image
    nowhere = os.path.join(settings.ROOT, "nowhere")
    monkeypatch.setattr("app.rendering.table.static_image", lambda name: original(name, folder=nowhere))
    assert draw([("Onix", "Onyx+", "Zubat", "Route 1"), ("", "MISSED", "", "Route 2")]).width
    assert "is missing" in capsys.readouterr().out


def test_a_deleted_trainer_image_only_warns(new_run, answers, capsys):
    new_run()
    fill()
    for name in os.listdir(paths.TRAINER_SPRITES):
        os.remove(os.path.join(paths.TRAINER_SPRITES, name))
    answers("")
    box.run()
    assert "will have no image" in capsys.readouterr().out and os.path.exists(paths.BOX_IMAGE)


@pytest.mark.parametrize("text", ["{", "[]", "null"])
def test_a_damaged_pokedex_only_loses_the_new_sprites(new_run, answers, text, capsys):
    new_run()
    fill([("Mew", "Pink", "Onix")])
    with open(settings.POKEDEX, "w", encoding="utf-8") as f:
        f.write(text)
    answers("")
    box.run()
    assert os.path.exists(paths.BOX_IMAGE)
