"""The modes from start to finish, in the temporary project and with a pretend internet."""
import os

import openpyxl
import pytest
from conftest import files_in, fill
from PIL import Image

from app import cli
from app.core import environment, paths, settings, static
from app.modes import box, encounters, end_run, gym, switch_run
from app.run import lists, run_config


def fight(answers, leader, *typed):
    """Uses gym mode with that leader and those answers about the team. All of them have to be asked for."""
    left = answers(leader, *typed)
    gym.run()
    assert not left


# ---------- init_run ----------
def test_init_run(new_run):
    new_run()
    config = run_config.load()
    assert config["game"] == "emerald" and config["romhack_name"] is None and config["generations"] == 1
    assert [player["name"] for player in config["players"]] == ["Ana", "Beto"]
    assert config["rules"] == {"winners_banned": False, "childhood_friend": False, "upper_cap": True}
    assert config["progress"] == {"level_cap": None, "custom_cap": False, "winners": []}
    names = [leader["name"] for leader in config["leaders"]]
    assert names == [g["name"] for g in settings.GAMES["emerald"]["gyms"]] + ["Elite Four"]
    for leader in config["leaders"]:
        assert leader["levels"] == static.leader_levels("emerald")[leader["name"]]
        assert os.path.exists(os.path.join(paths.LEADER_SPRITES, leader["image"]))
    assert len(os.listdir(paths.MEDAL_SPRITES)) == 8
    assert len(os.listdir(settings.POKEMON_SPRITES)) == settings.GENERATIONS[1] + 1      # and the Pokédex
    assert not [name for name in files_in(settings.ROOT) if name.endswith((".part", ".download", ".tmp"))]


def test_init_run_fills_the_lists(new_run):
    new_run()
    ws = openpyxl.load_workbook(paths.POKEMON_LIST).worksheets[0]
    assert [cell.value for cell in ws[1]][:4] == settings.POKEMON_LIST_HEADERS
    assert [row[3] for row in lists.load_rows(quiet=True, need_nickname=False)] == static.locations("emerald")
    assert len(ws.data_validations.dataValidation) == 1
    ws = openpyxl.load_workbook(paths.GYM_LIST).worksheets[0]
    leaders = [ws.cell(row=row, column=5).value for row in range(2, ws.max_row + 1)]
    expected = [leader["name"] for leader in run_config.load()["leaders"]]
    assert leaders == [name for name in expected for _ in range(settings.GYM_SIZE)]


def test_init_run_with_a_romhack(new_run):
    new_run("FireRed", romhack="Radical Red: 4", banned="yes", cap="min")
    config = run_config.load()
    assert paths.run_name() == "Radical_Red_4"
    assert run_config.game_name(config) == "Radical Red: 4"
    assert config["rules"] == {"winners_banned": True, "childhood_friend": False, "upper_cap": False}


# ---------- box ----------
def test_box(new_run, answers):
    new_run()
    fill()
    answers("")
    box.run()
    assert run_config.load()["progress"]["level_cap"] == static.leader_levels("emerald")["Roxanne"]["max"]
    with Image.open(paths.BOX_IMAGE) as image:
        assert image.width == sum(settings.STYLE["col_w"])
    assert {"onix.png", "zubat.png"} <= set(os.listdir(settings.POKEMON_SPRITES))
    assert os.listdir(settings.SHINY_SPRITES) == ["pidgey_shiny.png"]


def test_an_own_level_cap_lasts_until_the_next_gym(new_run, answers, monkeypatch, capsys):
    """After the 1st gym the players type a cap of 12: every box shows it, so does the 2nd gym, and then it's the
    next leader's again."""
    levels = static.leader_levels("emerald")
    drawn = []
    monkeypatch.setattr(gym, "render", lambda *args, **kwargs: drawn.append(kwargs["level_cap"]))
    new_run()
    fill()
    answers("")
    box.run()                                               # Roxanne's
    fight(answers, "1", "Onyx")
    assert run_config.load()["progress"]["level_cap"] == levels["Brawly"]["max"]
    answers("12")
    box.run()
    assert box.default_level_cap(run_config.load()) == (12, "your own, until the next gym")
    answers("")
    box.run()                                               # Enter keeps it
    assert run_config.load()["progress"] == {"level_cap": 12, "custom_cap": True, "winners": ["Onyx"]}
    fight(answers, "2", "Onyx")
    assert drawn == [levels["Roxanne"]["max"], 12]          # the 2nd gym shows the players' own cap
    config = run_config.load()
    assert (config["progress"]["level_cap"], config["progress"]["custom_cap"]) == (levels["Wattson"]["max"], False)
    assert box.default_level_cap(config) == (levels["Wattson"]["max"], "Wattson's highest lvl")
    assert f"The level cap is now {levels['Wattson']['max']}, Wattson's highest lvl." in capsys.readouterr().out


def test_typing_the_leader_s_own_cap_is_not_an_own_cap(new_run, answers):
    new_run()
    fill()
    answers(str(static.leader_levels("emerald")["Roxanne"]["max"]))
    box.run()
    assert run_config.load()["progress"]["custom_cap"] is False


def test_level_cap_of_the_rule_and_the_romhack(new_run):
    new_run(romhack="Hack", cap="min")
    level, why = box.default_level_cap(run_config.load())
    assert level == static.leader_levels("emerald")["Roxanne"]["min"]
    assert why == "Roxanne's lowest base game lvl"


# ---------- gym ----------
def test_gym_saves_the_team_and_goes_on_with_the_next_leader(new_run, answers):
    new_run()
    fill()
    fight(answers, "", "Onyx, Bird")
    assert os.listdir(paths.GYMS) == ["gym1_Roxanne.png"]
    teams = lists.load_teams()
    assert [row[1] for row in teams["roxanne"]] == ["Onyx", "Bird"]
    config = run_config.load()
    assert config["progress"]["winners"] == ["Onyx", "Bird"]
    assert lists.next_leader(run_config.leader_order(config), teams) == (2, "Brawly")


def test_gym_replaces_the_team_of_a_leader(new_run, answers):
    new_run(banned="yes")
    fill()
    fight(answers, "1", "Onyx, Bird")
    fight(answers, "1", "Bird")             # its own team isn't banned
    assert [row[1] for row in lists.load_teams()["roxanne"]] == ["Bird"]
    assert run_config.load()["progress"]["winners"] == ["Bird"]


def test_winners_are_banned_with_the_rule(new_run, answers, capsys):
    new_run(banned="yes")
    fill()
    fight(answers, "1", "Onyx")
    fight(answers, "2", "Onyx", "Bird")
    assert "already used against Roxanne" in capsys.readouterr().out
    assert [row[1] for row in lists.load_teams()["brawly"]] == ["Bird"]


def test_the_childhood_friend_clause_lets_the_starter_fight_every_leader(new_run, answers, capsys):
    """Onyx is the starter pair: the first row of the list, at the location Starter."""
    new_run(banned="yes", friend="yes")
    assert run_config.load()["rules"]["childhood_friend"] is True
    fill()
    fight(answers, "1", "Onyx, Bird")
    fight(answers, "2", "Onyx, Bird", "")                # Bird is still banned: Enter = only Onyx
    assert "'Bird' was already used against Roxanne" in capsys.readouterr().out
    assert [row[1] for row in lists.load_teams()["brawly"]] == ["Onyx"]
    assert run_config.load()["progress"]["winners"] == ["Bird"]
    answers("")
    box.run()
    assert settings.WINNER_SPRITE.format(name="onix") not in os.listdir(settings.WINNER_SPRITES)
    assert settings.WINNER_SPRITE.format(name="abra") in os.listdir(settings.WINNER_SPRITES)


def test_the_starter_is_a_winner_without_the_childhood_friend_clause(new_run, answers, capsys):
    new_run(banned="yes")
    fill()
    fight(answers, "1", "Onyx")
    fight(answers, "2", "Onyx", "Bird")
    assert "'Onyx' was already used against Roxanne, and the winners clause is on." in capsys.readouterr().out
    assert run_config.load()["progress"]["winners"] == ["Onyx", "Bird"]


def test_winners_are_not_banned_without_the_rule(new_run, answers):
    new_run()
    fill()
    fight(answers, "1", "Onyx")
    fight(answers, "2", "Onyx")
    assert [row[1] for row in lists.load_teams()["brawly"]] == ["Onyx"]


@pytest.mark.parametrize("banned, golden", [("yes", {"onix", "zubat"}), ("no", set())])
def test_winners_are_only_golden_with_the_rule(new_run, answers, banned, golden):
    new_run(banned=banned)
    fill()
    fight(answers, "1", "Onyx")
    answers("")
    box.run()
    assert set(os.listdir(settings.WINNER_SPRITES)) == {settings.WINNER_SPRITE.format(name=name) for name in golden}


def test_gym_elite_four(new_run, answers):
    new_run("Sword")
    fill()
    fight(answers, "c", "Onyx")
    assert os.listdir(paths.GYMS) == ["champion_cup.png"]


# ---------- encounters ----------
def test_encounters(new_run, capsys):
    new_run()
    fill()
    encounters.run()
    total = len(static.locations("emerald"))
    assert f"{total - 4} encounters left" in capsys.readouterr().out      # 3 pairs are complete and 1 is missed
    assert files_in(paths.IMAGES) == {"encounters_left.png", "encounters_map.png"}


def test_encounters_with_none_left(new_run, capsys):
    new_run()
    fill([("Onix", f"N{n}", "Zubat") for n in range(len(static.locations("emerald")))])
    encounters.run()
    assert "No encounters left" in capsys.readouterr().out and not files_in(paths.IMAGES)


# ---------- end_run ----------
def test_end_run_keeps_the_history(new_run, answers):
    new_run()
    fill()
    encounters.run()
    with open(os.path.join(paths.RUN, "notes.txt"), "w") as f:
        f.write("mine")
    answers("", "", "", "end_run")
    end_run.run()
    assert not paths.runs() and os.path.isdir(settings.SHARED_SPRITES)
    (name,) = os.listdir(settings.HISTORY)
    assert name.endswith("_Emerald_history")
    assert files_in(os.path.join(settings.HISTORY, name)) == {
        "notes.txt", "run_data/run_config.json", "run_data/pokemon_list.xlsx", "run_data/gym_list.xlsx",
        "images/encounters_left.png", "images/encounters_map.png"}


def test_end_run_deletes_everything_if_asked(new_run, answers):
    new_run()
    answers("no", "yes", "end_run")
    end_run.run()
    assert not paths.runs()
    assert not os.path.exists(settings.SHARED_SPRITES) and not os.path.exists(settings.HISTORY)
    assert not os.path.exists(settings.ACTIVE_RUN)          # it named the run that was removed


def test_end_run_only_removes_the_active_run(new_run, answers):
    new_run("Red")
    new_run("Emerald")
    answers("no", "no", "end_run")
    end_run.run()
    assert [paths.run_name(folder) for folder in paths.runs()] == ["Red"]
    assert not os.path.exists(settings.ACTIVE_RUN)


def test_end_run_leaves_the_choice_of_another_run(new_run, answers):
    new_run("Red")
    new_run("Emerald")
    new_run("Crystal")
    switch_run.run("emerald")
    answers("no", "no", "end_run")
    end_run.run()                                             # Emerald
    switch_run.run("red")
    paths.use("Crystal")                                    # as if Crystal was ended while Red was the active run
    answers("no", "no", "end_run")
    end_run.run()
    assert [paths.run_name(folder) for folder in paths.runs()] == ["Red"]
    with open(settings.ACTIVE_RUN, encoding="utf-8") as f:
        assert f.read().strip() == "Red_run_generated"


# ---------- switch_run ----------
def test_switch_run(new_run, answers):
    new_run("Red")
    new_run("Emerald")
    switch_run.run("red")
    assert paths.run_name(paths.active_run()) == "Red"
    left = answers("nothing", "emerald")
    switch_run.run()
    assert not left and paths.run_name(paths.active_run()) == "Emerald"
    with pytest.raises(SystemExit, match="Nothing was changed"):
        switch_run.run("gold")


# ---------- a broken or unfinished run ----------


# ---------- command line ----------


def test_the_menu_asks_for_a_mode(monkeypatch, answers, capsys):
    monkeypatch.setattr(environment, "inside", lambda: True)
    monkeypatch.setattr("sys.argv", ["app"])
    left = answers("bocs", "end_run")
    assert cli.main() == 0
    assert not left and "There's no run to end" in capsys.readouterr().out


# ---------- clean_project ----------
def program_files():
    """Every file of the program, with what it has: clean_project must leave them as they were."""
    found = {}
    for folder, _, names in os.walk(settings.APP):
        if "__pycache__" not in folder:
            for name in names:
                with open(os.path.join(folder, name), "rb") as f:
                    found[os.path.join(folder, name)] = f.read()
    return found


def test_clean_project_takes_the_project_back_to_the_start(new_run, answers, capsys, computer):
    """A developer plays two runs, keeps one in the history, then cleans the project to test it from scratch."""
    from app.core.log import start_log
    from app.dev_commands import clean_project
    before = program_files()
    start_log("box")                                        # the log is open while the program runs
    new_run()
    fill()
    answers("")
    box.run()
    answers("", "", "", "end_run")                          # kept in the history
    end_run.run()
    new_run("Crystal")
    answers(clean_project.CONFIRM_WORD)
    clean_project.run()
    assert not paths.runs() and not os.path.exists(settings.ACTIVE_RUN)
    for path in (settings.SHARED_SPRITES, settings.HISTORY, settings.LOG_FILE):
        assert not os.path.exists(path)
    assert program_files() == before
    assert "Done: the project is as it was before any init_run." in capsys.readouterr().out
    new_run()                                               # and it works again from scratch
    assert len(paths.runs()) == 1 and os.listdir(settings.POKEMON_SPRITES)


@pytest.mark.skipif(os.name != "nt", reason="PowerShell's settings are only changed on Windows")
def test_clean_project_removes_what_init_added_to_the_terminal(new_run, answers, capsys, computer):
    """The developer said yes to everything init offered for the terminal, and cleans the project later."""
    from app.core import terminal
    from app.dev_commands import clean_project
    computer.add_powershell("powershell")                   # as Windows comes: Restricted
    profile = computer.powershells["powershell"]["profile"]
    os.makedirs(os.path.dirname(profile))
    with open(profile, "w", encoding="utf-8") as f:
        f.write("Set-Alias ll Get-ChildItem\n")               # the developer's own
    answers("yes", "yes")                                   # allow scripts, add the lines
    terminal.offer()
    new_run()
    left = answers(clean_project.CONFIRM_WORD, "yes")       # and remove the lines
    clean_project.run()
    assert not left
    with open(profile, encoding="utf-8-sig") as f:
        assert f.read() == "Set-Alias ll Get-ChildItem\n"
    out = capsys.readouterr().out
    assert "Removed them from" in out and "Set-ExecutionPolicy Undefined -Scope CurrentUser" in out
    assert computer.powershells["powershell"]["CurrentUser"] == "RemoteSigned"       # never changed back
