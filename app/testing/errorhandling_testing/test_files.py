"""Missing, broken, locked or changed files: the program goes on, or stops saying what to do. It must never fail with an
error it doesn't explain."""
import json
import os

import openpyxl
import pytest
from conftest import fill

from app.core import files, paths, settings, static
from app.modes import box, encounters, gym_finish, gym_start, init_run
from app.run import lists, run_config


# ---------- locked and interrupted ----------
def test_an_interrupted_save_leaves_the_old_file(tmp_path):
    """A save that fails halfway: the old file stays whole."""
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
    """A file open in another program: the user is asked to close it, then it's saved."""
    left, tries = answers("", ""), []

    def action():
        tries.append(1)
        if len(tries) < 3:
            raise PermissionError
        return "done"

    assert files.retry_if_locked(action, os.path.join(settings.ROOT, "list.xlsx")) == "done"
    assert not left


def test_a_locked_list_is_tried_again(new_run, answers, monkeypatch):
    """pokemon_list.xlsx open in Excel: the user is asked to close it, then it's saved."""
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
    """box without a run: it stops and points to init_run."""
    with pytest.raises(SystemExit, match="Use init_run first"):
        box.run()


def test_an_interrupted_init_run_is_noticed(new_run):
    """A run whose init_run didn't finish: the modes say so."""
    new_run()
    os.remove(paths.RUN_CONFIG)
    with pytest.raises(SystemExit, match="wasn't finished"):
        encounters.run()


@pytest.mark.parametrize("change", [{"players": []}, {"leaders": None}, {"rules": []}, {"game": 3}, {"progress": 1}],
                         ids=str)
def test_a_broken_run_config_is_noticed(new_run, change):
    """run_config.json that isn't JSON: the modes stop and say why."""
    new_run()
    config = run_config.load()
    with open(paths.RUN_CONFIG, "w", encoding="utf-8") as f:
        json.dump({**config, **change}, f)
    with pytest.raises(SystemExit, match="is not valid"):
        run_config.load()


@pytest.mark.parametrize("text", ["", "{", "null", "[]", "\x00\x01"])
def test_a_damaged_run_config_is_noticed(new_run, text):
    """run_config.json without the structure it needs: the modes stop and say why."""
    new_run()
    with open(paths.RUN_CONFIG, "w", encoding="utf-8") as f:
        f.write(text)
    with pytest.raises(SystemExit, match="is not valid"):
        run_config.load()


def test_an_unknown_game_in_run_config_is_noticed(new_run):
    """run_config.json names a game the program doesn't have: it stops."""
    new_run()
    fill()
    with open(paths.RUN_CONFIG, encoding="utf-8") as f:
        config = json.load(f)
    config["game"] = "digimon"
    run_config.save(config)
    with pytest.raises(SystemExit, match="'digimon' isn't one of the supported games"):
        box.run()


def test_a_wrong_saved_level_cap_is_ignored(new_run, answers):
    """A level cap in run_config.json that isn't a level: it's ignored."""
    new_run()
    config = run_config.load()
    config["progress"]["level_cap"] = "lots"
    assert run_config.level_cap(config) is None


# ---------- the lists ----------
def test_box_without_pairs(new_run):
    """box with an empty pokemon_list.xlsx: it stops and says there are no rows."""
    new_run()
    with pytest.raises(SystemExit, match="no Pokémon rows"):
        box.run()


@pytest.mark.parametrize("mode", ["gym_start", "gym_finish"])
@pytest.mark.parametrize("name", ["pokemon_list", "gym_list"])
def test_a_deleted_list_is_noticed(new_run, answers, name, mode):
    """pokemon_list.xlsx deleted: the modes stop and say so."""
    new_run()
    fill()
    answers("", "Onyx")
    gym_start.run()
    os.remove(paths.POKEMON_LIST if name == "pokemon_list" else paths.GYM_LIST)
    answers("")
    with pytest.raises(SystemExit, match="Can't find"):
        (gym_start if mode == "gym_start" else gym_finish).run()


@pytest.mark.parametrize("mode", ["gym_start", "gym_finish"])
@pytest.mark.parametrize("name", ["pokemon_list", "gym_list"])
def test_a_damaged_list_is_noticed(new_run, answers, name, mode):
    """Damaged, or another file saved with its name: the program says which one and what to do."""
    new_run()
    fill()
    path = paths.POKEMON_LIST if name == "pokemon_list" else paths.GYM_LIST
    with open(path, "wb") as f:
        f.write(b"this isn't Excel")
    answers("")
    with pytest.raises(SystemExit, match=f"{name}.xlsx can't be read: it isn't an Excel file any more"):
        (gym_start if mode == "gym_start" else gym_finish).run()


def test_gym_finish_stops_if_rows_of_a_leader_were_deleted(new_run, answers):
    """A leader's rows deleted from gym_list.xlsx: gym_finish stops."""
    new_run()
    fill()
    answers("", "Onyx")
    gym_start.run()
    wb = openpyxl.load_workbook(paths.GYM_LIST)
    wb.worksheets[0].delete_rows(3, 1)
    wb.save(paths.GYM_LIST)
    with pytest.raises(SystemExit, match="Roxanne"):
        gym_finish.run()


def test_gym_stops_if_rows_of_a_leader_were_deleted(new_run):
    """A leader's rows deleted from gym_list.xlsx: gym_start stops."""
    new_run()
    fill()
    wb = openpyxl.load_workbook(paths.GYM_LIST)
    wb.worksheets[0].delete_rows(2, 1)
    wb.save(paths.GYM_LIST)
    with pytest.raises(SystemExit, match="Roxanne"):
        gym_start.run()


def test_odd_values_in_the_list_are_read_as_text(new_run, answers):
    """Numbers, dates and formulas in the list: read as text."""
    new_run()
    fill([(25, "Pika", 3.5), ("Onix", 7, "Machop")])
    rows = lists.load_rows(quiet=True)
    assert rows[:2] == [("25", "Pika", "3.5", "Starter"), ("Onix", "7", "Machop", "Littleroot Town")]


# ---------- the files that come with the program ----------
@pytest.mark.parametrize("text", ["{", "[1, 2", ""])
def test_a_damaged_settings_file_stops(tmp_path, text):
    """config.json that isn't JSON: the program stops and says which file."""
    path = tmp_path / "config.json"
    path.write_text(text)
    with pytest.raises(SystemExit, match="not valid JSON"):
        settings._load(str(path))


def test_a_missing_settings_file_stops(tmp_path):
    """config.json missing: the program stops and says which file."""
    with pytest.raises(SystemExit, match="Can't find"):
        settings._load(str(tmp_path / "config.json"))


def test_a_missing_data_file_stops(monkeypatch, tmp_path):
    """A data file of app/static missing that can't be made again: it stops."""
    monkeypatch.setattr(static, "LOCATION_ENCOUNTERS", str(tmp_path / "missing.json"))
    with pytest.raises(SystemExit, match="restore it"):
        static.locations("emerald")


def test_a_missing_data_file_is_made_again_or_stops(internet, answers, monkeypatch, tmp_path):
    """A data file of app/static missing: init_run makes it again, or stops without internet."""
    monkeypatch.setattr("app.downloads.static_data.LEADERS_LEVELS", str(tmp_path / "leaders_levels.json"))
    answers("Emerald", "", "1", "", "", "", "b", "Ana", "g", "Beto")
    with pytest.raises(SystemExit, match="No run was created"):
        init_run.run()
    assert not paths.runs()


def test_missing_images_of_the_program_only_warn(draw, monkeypatch, capsys):
    """As if somebody deleted app/static/images: the table is drawn without them."""
    original = static.static_image
    nowhere = os.path.join(settings.ROOT, "nowhere")
    monkeypatch.setattr("app.rendering.table.static_image", lambda name: original(name, folder=nowhere))
    assert draw([("Onix", "Onyx+", "Machop", "Route 1"), ("", "MISSED", "", "Route 2")]).width
    assert "is missing" in capsys.readouterr().out


def test_a_deleted_trainer_image_only_warns(new_run, answers, capsys):
    """A player's image deleted: box warns and draws without it."""
    new_run()
    fill()
    for name in os.listdir(paths.TRAINER_SPRITES):
        os.remove(os.path.join(paths.TRAINER_SPRITES, name))
    answers("")
    box.run()
    assert "will have no image" in capsys.readouterr().out and os.path.exists(paths.BOX_IMAGE)


@pytest.mark.parametrize("text", ["{", "[]", "null"])
def test_a_damaged_pokedex_only_loses_the_new_sprites(new_run, answers, text, capsys):
    """pokedex.json damaged: it's made again, and only the new sprites are downloaded."""
    new_run()
    fill([("Mew", "Pink", "Onix")])
    with open(settings.POKEDEX, "w", encoding="utf-8") as f:
        f.write(text)
    answers("")
    box.run()
    assert os.path.exists(paths.BOX_IMAGE)


# ---------- files edited by hand ----------
def test_a_data_file_edited_wrong_stops(monkeypatch, tmp_path):
    """A data file of app/static edited into wrong JSON: it stops and says which."""
    path = tmp_path / "leaders_levels.json"
    path.write_text('{"emerald": {"Roxanne": {"min": 12, "max": 15},}}', encoding="utf-8")    # a comma too many
    monkeypatch.setattr(static, "LEADERS_LEVELS", str(path))
    with pytest.raises(SystemExit, match="is not valid JSON"):
        static.leader_levels("emerald")


def test_a_data_file_without_the_game_stops(monkeypatch, tmp_path):
    """A data file of app/static without the run's game: it stops and says which."""
    path = tmp_path / "location_encounters.json"
    path.write_text('{"red": ["Route 1"]}', encoding="utf-8")       # e.g. a new game added only to games.json
    monkeypatch.setattr(static, "LOCATION_ENCOUNTERS", str(path))
    with pytest.raises(SystemExit, match="has no entry for 'emerald'"):
        static.locations("emerald")


@pytest.mark.parametrize("same_as", ["nowhere", "blue"], ids=["a game that isn't there", "a game that is a copy"])
def test_a_game_copied_from_a_wrong_one_stops(monkeypatch, tmp_path, same_as):
    """A game in games.json whose same_as names no game: it stops."""
    with open(settings.GAMES_FILE, encoding="utf-8") as f:
        games = json.load(f)
    games["newgame"] = {"same_as": same_as, "name": "New Game"}
    path = tmp_path / "games.json"
    path.write_text(json.dumps(games), encoding="utf-8")
    monkeypatch.setattr(settings, "GAMES_FILE", str(path))
    with pytest.raises(SystemExit, match="same_as of 'newgame' must be a game with its own data"):
        settings._games()


def test_empty_rows_in_the_middle_of_the_list_are_skipped(new_run):
    """Empty rows between the pairs of the list: they're left out."""
    new_run()
    fill([("Onix", "Onyx", "Machop"), ("", "", ""), ("Abra", "Bird", "Pidgey")])
    wb = openpyxl.load_workbook(paths.POKEMON_LIST)
    wb.worksheets[0].cell(row=3, column=4).value = None     # the player cleared the whole row, location too
    wb.save(paths.POKEMON_LIST)
    rows = lists.load_rows(quiet=True, need_nickname=False)   # encounters mode: rows with only a location count
    assert all(any(row) for row in rows) and [row[1] for row in rows if row[1]] == ["Onyx", "Bird"]
    assert [row[1] for row in lists.load_rows(quiet=True)] == ["Onyx", "Bird"]


# ---------- runs left half made ----------
def test_end_run_of_an_interrupted_init_run(new_run, answers, capsys):
    """end_run of a run whose init_run didn't finish: it's removed all the same."""
    new_run()
    os.remove(paths.RUN_CONFIG)                     # as if init_run had stopped before writing it
    answers("no", "no", "end_run")
    from app.modes import end_run
    end_run.run()
    assert "no valid run config" in capsys.readouterr().out and not paths.runs()


def test_end_run_of_a_run_with_a_damaged_list(new_run, answers, capsys):
    """end_run with a damaged list: no summary, and the run is removed."""
    new_run()
    with open(paths.POKEMON_LIST, "wb") as f:
        f.write(b"not an Excel file")
    answers("no", "no", "end_run")
    from app.modes import end_run
    end_run.run()
    assert "couldn't be read" in capsys.readouterr().out and not paths.runs()


def test_switch_run_shows_an_unfinished_run(new_run, answers, capsys):
    """switch_run with a run whose init_run didn't finish: it's listed as unfinished."""
    new_run("Red")
    new_run("Emerald")
    os.remove(paths.RUN_CONFIG)
    from app.modes import switch_run
    switch_run.run("red")
    assert "Emerald: not finished" in capsys.readouterr().out


def test_switch_run_without_runs(capsys):
    """switch_run without any run: it says so and points to init_run."""
    from app.modes import switch_run
    with pytest.raises(SystemExit, match="There's no run yet"):
        switch_run.run()


def test_end_run_of_a_run_with_a_damaged_run_config(new_run, answers, capsys):
    """run_config.json edited by hand and broken: the run can still be ended, without its summary."""
    new_run()
    with open(paths.RUN_CONFIG, "w", encoding="utf-8") as f:
        f.write("{")
    answers("no", "no", "end_run")
    from app.modes import end_run
    end_run.run()
    out = capsys.readouterr().out
    assert "No summary.png: " in out and "is not valid" in out
    assert not paths.runs()


def test_terminal_settings_that_cannot_be_changed_are_explained(tmp_path, monkeypatch, answers, capsys):
    """A settings file of the terminal made read-only since init added the lines."""
    import stat

    from app.core import terminal
    profile = tmp_path / "profile.ps1"
    profile.write_bytes(b"# the user's own settings\n")
    monkeypatch.setattr(terminal, "_files", lambda to_add=True: [(str(profile), "utf-8")])
    monkeypatch.setattr(terminal.shutil, "which", lambda name: None)       # no PowerShell to ask about the policy
    answers("yes")
    terminal.offer()
    added = profile.read_bytes()
    os.chmod(profile, stat.S_IREAD)
    try:
        answers("yes")
        terminal.remove()
    finally:
        os.chmod(profile, stat.S_IREAD | stat.S_IWRITE)
    assert "Delete by hand the two lines that start with '# Pokemon Soullocker'" in capsys.readouterr().out
    assert profile.read_bytes() == added
