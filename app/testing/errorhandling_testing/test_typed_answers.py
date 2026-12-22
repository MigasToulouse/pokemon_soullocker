"""Wrong answers to the questions: the program says what's wrong and asks again, without losing what was right."""
import os

import pytest
from conftest import files_in, fill

from app.core import paths, prompts, settings
from app.modes import box, end_run, gym_start, init_run, switch_run
from app.run import lists, run_config

ORDER = [(1, "Roxanne"), (2, "Brawly"), (7, "Tate & Liza"), (None, "Elite Four")]
ONYX, BAT = ("Onix", "Onyx", "Zubat", "Route 1"), ("Zubat", "Bat", "Pidgey", "Route 2")


# ---------- any question ----------
@pytest.mark.parametrize("wrong", ["maybe", "", " ", "yess", "1", "sí", "ñ" * 1000])
def test_yes_no_asks_again_until_it_understands(answers, wrong):
    left = answers(wrong, "Y")
    assert prompts.ask_yes_no("?") is True
    assert not left


# ---------- init_run ----------
def test_init_run_asks_again_for_what_is_wrong(internet, answers):
    left = answers("Digimon", "Red", "no", "0", "", "top", "-", "perhaps", "n", "robot", "b", "", "Ana", "g", "Beto")
    init_run.run()
    assert not left
    config = run_config.load()
    assert config["game"] == "red" and config["rules"]["upper_cap"] is False


@pytest.mark.parametrize("romhack", ["!!!", "...", "😀"])
def test_a_romhack_name_without_letters_is_asked_again(internet, answers, romhack):
    left = answers("Red", romhack, "Hack", "", "", "", "b", "Ana", "g", "Beto")
    init_run.run()
    assert not left and paths.run_name() == "Hack"


def test_init_run_needs_another_name_for_a_second_run(new_run, answers):
    new_run()
    left = answers("Emerald", "", "Emerald", "!!", "Emerald 2", "1", "", "", "b", "C", "g", "D")
    init_run.run()
    assert not left
    assert {paths.run_name(folder) for folder in paths.runs()} == {"Emerald", "Emerald_2"}
    assert paths.run_name(paths.active_run()) == "Emerald_2"


@pytest.mark.parametrize("generation", ["0", "10", "-1", "1.5", "two", "1 2"])
def test_a_wrong_generation_is_asked_again(answers, generation):
    left = answers(generation, "3")
    assert init_run.ask_generations(1) == 3
    assert not left


# ---------- box ----------
@pytest.mark.parametrize("wrong", ["0", "101", "-5", "abc", "12.5", "99999999999999999999", "½"])
def test_level_cap_is_asked_until_it_is_valid(answers, wrong):
    left = answers(wrong, "", "25")
    assert box.ask_level_cap(None, "") == 25
    assert not left


def test_level_cap_enter_keeps_the_default(answers):
    answers("")
    assert box.ask_level_cap(15, "Roxanne's highest lvl") == 15


# ---------- gym ----------
@pytest.mark.parametrize("typed", ["3", "1 Brawly", "nobody", "x", "-1", "99"])
def test_find_leader_that_is_not_there(typed):
    assert gym_start.find_leader(typed, ORDER) is None


def test_a_wrong_leader_is_asked_again(new_run, answers, capsys):
    new_run()
    fill()
    left = answers("Ash", "99", "2", "Onyx")
    gym_start.run()
    assert not left and "isn't one of the leaders" in capsys.readouterr().out
    assert list(lists.load_teams()) == ["brawly"]


def test_team_keeps_the_valid_ones_and_asks_for_the_rest(answers, capsys):
    left = answers("onyx, ghost", "Bat")
    assert gym_start.ask_team([ONYX, BAT]) == [ONYX, BAT]
    assert not left
    assert "'ghost' isn't in the list" in capsys.readouterr().out


def test_team_by_numbers_or_nicknames(answers, capsys):
    bird = ("Abra", "Bird", "Ralts", "Route 4")
    rows = [ONYX, ("Gastly", "Boo+", "Ditto", "Route 3"), BAT, bird]
    left = answers("3, Bat, 0, 9", "1")                 # Boo is dead: Onyx is 1, Bat 2 and Bird 3
    assert gym_start.ask_team(rows) == [bird, BAT, ONYX]
    assert not left
    shown = capsys.readouterr().out
    assert "1. Onyx" in shown and "2. Bat" in shown and "3. Bird" in shown and "Boo" not in shown
    assert "0 isn't one of the numbers: 1 to 3." in shown and "9 isn't one of the numbers: 1 to 3." in shown


def test_a_number_already_chosen_by_its_nickname_is_repeated(answers, capsys):
    left = answers("Onyx, 1", "")
    assert gym_start.ask_team([ONYX, BAT]) == [ONYX]
    assert not left and "'Onyx' is already chosen." in capsys.readouterr().out


def test_a_nickname_made_of_digits_is_the_nickname(answers):
    seven = ("Pikachu", "7", "Eevee", "Route 5")
    left = answers("7, 1")                              # 7 is the nickname, 1 is Onyx
    assert gym_start.ask_team([ONYX, seven]) == [seven, ONYX]
    assert not left


def test_team_cannot_have_more_than_the_maximum(answers):
    rows = [("Onix", f"N{n}", "Zubat", "") for n in range(settings.GYM_SIZE + 1)]
    names = [row[1] for row in rows]
    left = answers(", ".join(names), ", ".join(names[:-1]))
    assert gym_start.ask_team(rows) == rows[:-1]
    assert not left


def test_team_ignores_repeated_dead_and_missed(answers, capsys):
    dead, missed = ("Onix", "Rock+", "Zubat", ""), ("", "MISSED", "", "")
    answers("Onyx, onyx, Rock, MISSED", "")
    assert gym_start.ask_team([ONYX, dead, missed]) == [ONYX]
    shown = capsys.readouterr().out
    assert "already chosen" in shown and "'Rock' is dead" in shown and "missed encounter" in shown


def test_a_shiny_pair_is_not_offered_for_a_team(answers, capsys):
    answers("Gold, Onyx", "")
    assert gym_start.ask_team([ONYX, ("Pidgey", "Gold*~", "Zubat", "Route 1")]) == [ONYX]
    shown = capsys.readouterr().out
    assert "'Gold' is a shiny kept apart" in shown and "1. Onyx\n\n\n" in shown and "2." not in shown


@pytest.mark.parametrize("typed", ["", ",", " , , "])
def test_an_empty_team_is_asked_again(answers, typed):
    left = answers(typed, "Onyx")
    assert gym_start.ask_team([ONYX]) == [ONYX]
    assert not left


def test_no_pair_can_fight():
    with pytest.raises(SystemExit, match="No pair can be chosen"):
        gym_start.ask_team([("Onix", "Onyx#", "Zubat", ""), ("Onix", "Rock+", "Zubat", "")])


def test_every_leader_already_has_a_team(new_run, answers):
    new_run()
    fill()
    order = run_config.leader_order(run_config.load())
    for _, name in order:
        lists.save_team(name, [ONYX])
    answers("")
    with pytest.raises(SystemExit, match="no leaders left, they all have a saved team"):
        gym_start.run()


# ---------- switch_run and end_run ----------
def test_a_wrong_run_is_asked_again(new_run, answers, capsys):
    new_run("Red")
    new_run("Emerald")
    left = answers("Gold", "9", "red")
    switch_run.run()
    assert not left and paths.run_name(paths.active_run()) == "Red"


def test_end_run_cancelled_changes_nothing(new_run, answers):
    new_run()
    before = files_in(settings.ROOT)
    answers("no", "yes", "yes")
    end_run.run()
    assert files_in(settings.ROOT) == before


def test_a_history_name_that_is_taken_is_asked_again(new_run, answers, monkeypatch):
    new_run()
    taken = end_run.history_folder("Emerald")
    monkeypatch.setattr(end_run, "history_folder", lambda name: taken if name == "Emerald" else "x_" + name)
    import os
    os.makedirs(taken)
    left = answers("", "", "Emerald", "!!", "Other")
    assert end_run.ask_history() == "x_Other"
    assert not left


def test_a_repeated_name_in_a_full_team_is_left_out(answers, capsys):
    rows = [("Onix", f"N{n}", "Zubat", "") for n in range(settings.GYM_SIZE)]
    names = [row[1] for row in rows]
    left = answers(", ".join(names + names[:1]))            # the full team, and one of them again
    assert gym_start.ask_team(rows) == rows
    assert not left and "is already chosen" in capsys.readouterr().out


# ---------- clean_project ----------
@pytest.mark.parametrize("typed", ["", "yes", "clean", "end_run"])
def test_clean_project_cancelled_changes_nothing(new_run, answers, capsys, computer, typed):
    from app.dev_commands import clean_project
    new_run()
    answers(typed)
    clean_project.run()
    assert "Cancelled. Nothing was changed." in capsys.readouterr().out
    assert len(paths.runs()) == 1 and os.path.isdir(settings.SHARED_SPRITES)


def test_clean_project_with_nothing_to_clean_asks_nothing(answers, capsys, computer):
    from app.dev_commands import clean_project
    left = answers()
    clean_project.run()
    assert not left and "Nothing to clean" in capsys.readouterr().out
