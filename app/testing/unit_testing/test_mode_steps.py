"""The questions and steps of the modes, function by function, with the answers a player would type. Their run(),
which puts them together, is tested by integration_testing."""
import json
import os
from datetime import date

import pytest

from app.core import files, paths, settings
from app.modes import box, end_run, gym_finish, gym_start, init_run, switch_run

ORDER = [(1, "Roxanne"), (2, "Brawly"), (None, "Elite Four")]


# ---------- box ----------
@pytest.mark.parametrize("typed, cap", [("", 15), ("42", 42), (" 7 ", 7)])
def test_ask_level_cap(answers, typed, cap):
    answers(typed)
    assert box.ask_level_cap(15, "Roxanne's highest lvl") == cap


# ---------- gym ----------
@pytest.mark.parametrize("typed, leader", [("", (2, "Brawly")), ("1", (1, "Roxanne")), ("e4", (None, "Elite Four"))])
def test_ask_leader(answers, capsys, typed, leader):
    answers(typed)
    assert gym_start.ask_leader(ORDER, {}, (2, "Brawly")) == leader
    out = capsys.readouterr().out
    assert "1 - Roxanne" in out and "E - Elite Four" in out


def test_ask_leader_shows_which_gyms_are_started_or_finished_and_what_is_replaced(answers, capsys):
    teams = {"roxanne": [("Onix", "Onyx+", "Zubat", "Route 1", "Roxanne")],
             "brawly": [("Zubat", "Bat", "Pidgey", "Route 2", "Brawly")]}
    answers("Roxanne")
    gym_start.ask_leader(ORDER, teams, (2, "Brawly"), "Brawly")
    out = capsys.readouterr().out
    assert "1 - Roxanne (finished)" in out and "2 - Brawly (started)" in out and "E - Elite Four (" not in out
    assert "Its saved team will be replaced: Onyx" in out


# ---------- gym_finish ----------
def test_ask_deaths(answers, capsys):
    answers("")
    assert gym_finish.ask_deaths(["Onyx", "Bird"], []) == []
    answers("bird, 1")                                      # by nickname or by number
    assert gym_finish.ask_deaths(["Onyx", "Bird"], []) == ["Bird", "Onyx"]
    assert "1. Onyx" in capsys.readouterr().out
    left = answers("Onyx", "Bird")
    assert gym_finish.ask_deaths(["Onyx", "Bird"], ["Onyx"]) == ["Bird"]        # Onyx is already dead
    shown = capsys.readouterr().out
    assert not left and "'Onyx' isn't one of the team that's still alive (Bird) or one of their numbers (1 to 1)." \
        in shown and "1. Bird" in shown


def test_ask_tributes(answers, capsys):
    left = answers("bird", "Bird", "2")                     # Bird is chosen: Mud is number 2 for Beto
    assert gym_finish.ask_tributes(["Onyx", "Bird", "Mud"], ["Ana", "Beto"]) == ["Bird", "Mud"]
    assert not left
    assert left.asked == ["Tribute chosen by Ana (nickname or number): "] + \
        ["Tribute chosen by Beto (nickname or number): "] * 2
    shown = capsys.readouterr().out
    assert "3. Mud" in shown and "2. Mud" in shown and "or its number (1 to 2)" in shown


def test_nicknames_are_compared_without_marks_or_capitals():
    assert gym_start.nick_key("Bird#+") == gym_start.nick_key("BIRD") == "bird"


def test_the_draw_is_one_of_the_pool():
    pool = ["Onyx", "Bird", "Mud"]
    assert {gym_finish.draw(pool) for _ in range(50)} <= set(pool)


def test_decide_tributes(answers, monkeypatch, capsys):
    config = {"rules": {"childhood_friend": True}, "players": [{"name": "Ana"}, {"name": "Beto"}]}
    team = [("Onix", "Onyx", "Zubat", "Starter", "Roxanne"), ("Pidgey", "Bird", "Abra", "Route 1", "Roxanne"),
            ("Mudkip", "Mud", "Lotad", "Route 2", "Roxanne")]
    monkeypatch.setattr(gym_finish, "draw", lambda pool: pool[-1])
    left = answers("1", "Mud")                              # Ana's Pokémon died: Beto chooses
    tributes = gym_finish.decide_tributes(config, team, ["Bird"], ["Onyx"])
    assert not left and left.asked[0] == "Whose Pokémon died? Name or number: "
    assert tributes == ([("Beto", "Mud")], "Onyx", gym_finish.FRIEND)
    assert tributes.names() == ["Mud"]                                                  # Onyx drawn: the joker
    shown = capsys.readouterr().out
    assert "1 death, so 1 chosen and one drawn at random" in shown and "In soul overdrive (^): Onyx." in shown


def test_a_soul_overdrive_pair_drawn_is_a_joker(answers, monkeypatch, capsys):
    config = {"rules": {"soul_overdrive": True}, "players": [{"name": "Ana"}, {"name": "Beto"}]}
    team = [("Onix", "Onyx", "Zubat", "Starter", "Roxanne"), ("Pidgey", "Bird", "Pidgey", "Route 1", "Roxanne"),
            ("Mudkip", "Mud", "Lotad", "Route 2", "Roxanne")]
    monkeypatch.setattr(gym_finish, "draw", lambda pool: "Bird")
    tributes = gym_finish.decide_tributes(config, team, ["Onyx", "Mud"], ["Bird"])      # 2 deaths: only the draw
    assert tributes == ([], "Bird", gym_finish.OVERDRIVE) and tributes.names() == []
    assert "Soul overdrive! The draw fell on Bird. The bond of this pair" in capsys.readouterr().out


def test_ask_whose(answers, capsys):
    left = answers("4", "beto", "1", "BOTH", "3")
    assert [gym_finish.ask_whose(["Ana", "Beto"]) for _ in range(4)] == ["Beto", "Ana", None, None]
    shown = capsys.readouterr().out
    assert not left and "Please type Ana, Beto, their number or both." in shown
    assert "1. Ana" in shown and "2. Beto" in shown and "3. both" in shown


def test_the_draw_is_a_roulette_in_a_terminal(monkeypatch, capsys):
    waits = []
    monkeypatch.setattr(gym_finish, "sleep", waits.append)
    monkeypatch.setattr(gym_finish.sys.stdout, "isatty", lambda: True)
    gym_finish.reveal(["Onyx", "Bird", "Mud"], "Mud")
    shown = capsys.readouterr().out
    assert "THE DRAW" in shown and "In the draw: Onyx, Bird, Mud" in shown
    spins = [part.strip() for part in shown.split("\r")[1:]]
    assert len(spins) == gym_finish.DRAW_STEPS + 1 and spins[-1] == ">>>  Mud  <<<"     # it stops on the drawn one
    assert waits == sorted(waits) and len(waits) == gym_finish.DRAW_STEPS + 2         # slower and slower


def test_the_draw_is_plain_text_when_piped(monkeypatch, capsys):
    monkeypatch.setattr(gym_finish, "sleep", lambda seconds: pytest.fail("no waiting when piped"))
    gym_finish.reveal(["Onyx", "Bird"], "Bird")
    assert "\r" not in capsys.readouterr().out


def test_tribute_notes_say_who_tributed_each_pair():
    assert gym_finish.tribute_notes(gym_finish.Tributes([("Ana", "Bird"), ("Beto", "Mud")], "Rocky", "")) == [
        "Tributes", "Ana: Bird", "Beto: Mud", "Random: Rocky"]
    joker = gym_finish.Tributes([("both players", "Mud")], "Onyx", gym_finish.FRIEND)
    assert joker.names() == ["Mud"]
    assert gym_finish.tribute_notes(joker) == ["Tributes", "Both players: Mud",
                                               "Random: Onyx, the childhood friend. No tribute!"]
    overdrive = gym_finish.Tributes([("Ana", "Mud")], "Bird", gym_finish.OVERDRIVE)
    assert gym_finish.tribute_notes(overdrive)[-1] == "Random: Bird, soul overdrive. No tribute!"
    assert gym_finish.tribute_notes(gym_finish.Tributes([], None, "")) == ["No tributes!"]
    assert gym_finish.tribute_notes(gym_finish.Tributes([], "Onyx", gym_finish.FRIEND)) == ["No tributes!"]


def test_final_rows_mark_how_the_gym_ended():
    team = [("Onix", "Onyx", "Zubat", "Starter", "Roxanne"), ("Pidgey", "Bird", "Abra", "Route 1", "Roxanne"),
            ("Mudkip", "Mud", "Lotad", "Route 2", "Roxanne")]
    assert gym_finish.final_rows(team, ["Bird", "Onyx"], ["Mud"], ["Onyx"]) == [
        ("Onix", "Onyx^+", "Zubat", "Starter"), ("Pidgey", "Bird+", "Abra", "Route 1"),
        ("Mudkip", "Mud#", "Lotad", "Route 2")]


# ---------- init_run ----------
def test_section_is_a_title_with_space_around(capsys):
    init_run.section(3, "Rules")
    assert capsys.readouterr().out == "\n\n== 3. Rules ==\n\n"


@pytest.mark.parametrize("typed, key", [("Emerald", "emerald"), ("pokémon ultra sun", "ultrasun"),
                                       ("FIRERED", "firered")])
def test_ask_game(answers, capsys, typed, key):
    answers(typed)
    assert init_run.ask_game() == key
    assert "- Emerald" in capsys.readouterr().out


@pytest.mark.parametrize("typed, romhack", [("", None), ("no", None), ("Radical Red", "Radical Red")])
def test_ask_romhack(answers, typed, romhack):
    answers(typed)
    assert init_run.ask_romhack() == romhack


def test_ask_run_name_uses_the_title_when_it_is_free():
    assert init_run.ask_run_name("Radical Red") == "Radical_Red"


@pytest.mark.parametrize("typed, generation", [("", 3), ("1", 1), ("9", 9)])
def test_ask_generations(answers, typed, generation):
    answers(typed)
    assert init_run.ask_generations(3) == generation


@pytest.mark.parametrize("typed, tributes", [("", False), ("yes", True)])
def test_ask_tributes_clause(answers, capsys, typed, tributes):
    answers(typed)
    assert init_run.ask_tributes() is tributes
    assert "-- Tributes clause --" in capsys.readouterr().out


@pytest.mark.parametrize("typed, overdrive", [("", False), ("no", False), ("y", True)])
def test_ask_soul_overdrive(answers, capsys, typed, overdrive):
    answers(typed)
    assert init_run.ask_soul_overdrive() is overdrive
    out = capsys.readouterr().out
    assert "-- Soul overdrive clause --" in out and "The bond of this pair is bursting with energy" in out
    assert "joker in the random draw" in out and "It can still die, like any other pair" in out


@pytest.mark.parametrize("typed, friend", [("", False), ("no", False), ("y", True)])
def test_ask_childhood_friend(answers, capsys, typed, friend):
    answers(typed)
    assert init_run.ask_childhood_friend() is friend
    out = capsys.readouterr().out
    assert "The starter pair goes into soul overdrive" in out and "Your lifelong friendship overflows" in out


@pytest.mark.parametrize("typed, upper", [("", True), ("max", True), ("-", False), ("MIN", False)])
def test_ask_upper_cap(answers, typed, upper):
    answers(typed)
    assert init_run.ask_upper_cap() is upper


def test_ask_player(answers):
    answers("g", "  Ana  ")
    assert init_run.ask_player(1) == ("girl", "Ana")


def test_create_structure_makes_every_folder_and_both_lists():
    paths.use("Emerald")
    init_run.create_structure()
    assert os.path.exists(paths.POKEMON_LIST) and os.path.exists(paths.GYM_LIST)
    assert all(os.path.isdir(folder) for folder in paths.FOLDERS + settings.SHARED_FOLDERS)


# ---------- end_run ----------
def test_contains_is_the_folder_or_inside_it():
    run = paths.new_run("Red")
    assert files.contains(run, run) and files.contains(run, os.path.join(run, "images", "box.png"))
    assert not files.contains(run, paths.new_run("Gold")) and not files.contains(run, run + "_old")


def test_check_folder_lets_the_run_through_but_never_the_history():
    end_run.check_folder(paths.new_run("Red"))
    end_run.check_folder(settings.SHARED_SPRITES)
    with pytest.raises(SystemExit, match="isn't a safe folder"):
        end_run.check_folder(settings.HISTORY)


def test_to_keep_is_run_data_images_and_what_the_player_added():
    paths.use("Red")
    for folder in (paths.RUN_DATA, paths.SPRITES, paths.IMAGES, paths.VIDEOS):
        os.makedirs(folder)
    open(os.path.join(paths.RUN, "notes.txt"), "w").close()
    assert end_run.to_keep() == [paths.RUN_DATA, paths.IMAGES, os.path.join(paths.RUN, "notes.txt"), paths.VIDEOS]


def test_show_run_says_what_will_be_removed(new_run, capsys):
    new_run()
    capsys.readouterr()
    os.makedirs(paths.GYMS, exist_ok=True)
    open(os.path.join(paths.GYMS, "gym1_Roxanne_start.png"), "w").close()
    end_run.show_run()
    out = capsys.readouterr().out
    assert "Base game: Emerald" in out and "Romhack: it's not a romhack" in out and "Players: Ana / Beto" in out
    assert "Pairs in pokemon_list.xlsx: 0" in out and "Images made: 1" in out
    assert "Videos" not in out and "Also inside it" not in out                  # the empty videos folder is the run's
    open(os.path.join(paths.VIDEOS, "gym1.mp4"), "w").close()
    end_run.show_run()
    assert "Videos: 1, in" in capsys.readouterr().out
    assert end_run.videos() == 1


def test_history_folder_has_the_date_and_the_name():
    folder = end_run.history_folder("Emerald")
    assert os.path.dirname(folder) == settings.HISTORY
    assert os.path.basename(folder) == f"{date.today():%Y%m%d}_Emerald_history"


def test_ask_history_offers_the_name_of_the_run(answers):
    paths.use("Emerald")
    answers("", "")
    assert end_run.ask_history() == end_run.history_folder("Emerald")


def test_ask_shared_without_downloaded_pokemon_asks_nothing(answers):
    left = answers()
    assert end_run.ask_shared() is False and not left


def test_remove_folder_removes_it(tmp_path, capsys):
    folder = paths.new_run("Red")
    os.makedirs(os.path.join(folder, "images"))
    files.remove_folder(folder)
    assert not os.path.exists(folder) and "Deleted Red_run_generated" in capsys.readouterr().out


def test_make_summary_puts_the_gym_images_together(new_run, capsys):
    from PIL import Image
    new_run()
    for number, name in ((1, "Roxanne"), (2, "Brawly")):
        Image.new("RGB", (1280, 1700), "white").save(paths.gym_image(number, name, paths.END))
    assert end_run.make_summary()
    with Image.open(paths.SUMMARY_IMAGE) as summary:
        assert summary.height > 850
    assert "with 2 gym images" in capsys.readouterr().out


def test_make_summary_without_gym_images_makes_nothing(new_run, capsys):
    new_run()
    assert not end_run.make_summary()
    assert not os.path.exists(paths.SUMMARY_IMAGE) and "No summary.png: no gym image" in capsys.readouterr().out


def test_make_summary_of_an_interrupted_init_run_says_nothing(capsys):
    paths.use("Red")
    assert not end_run.make_summary() and not capsys.readouterr().out


# ---------- switch_run ----------
def test_describe_a_run(tmp_path):
    folder = paths.new_run("Radical_Red")
    path = paths.run_config_of(folder)
    os.makedirs(os.path.dirname(path))
    with open(path, "w", encoding="utf-8") as f:
        json.dump({"romhack_name": "Radical Red", "game_name": "FireRed",
                   "players": [{"name": "Ana"}, {"name": "Beto"}]}, f)
    assert switch_run.describe(folder) == "Radical Red: FireRed, Ana / Beto"


def test_show_marks_the_active_run(capsys):
    runs = [paths.new_run("Red"), paths.new_run("Gold")]
    switch_run.show(runs, runs[1])
    out = capsys.readouterr().out
    assert "1. Red: not finished" in out and "2. Gold: not finished   <- active" in out
