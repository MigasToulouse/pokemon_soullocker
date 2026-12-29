"""The modes from start to finish, in the temporary project and with a pretend internet."""
import json
import os

import openpyxl
import pytest
from conftest import PAIRS, files_in, fill
from PIL import Image

from app import cli
from app.core import environment, pairs, paths, settings, static
from app.modes import box, encounters, end_run, gym_finish, gym_start, switch_run
from app.rendering import render, style, table
from app.run import lists, run_config

MORE = [*PAIRS, ("Mudkip", "Mud", "Treecko"), ("Wurmple", "Chic", "Seedot"), ("Poochyena", "Pooch", "Lotad")]
# with the tributes clause the team is every pair that can fight, up to six: these leave 4 and 3 of them
MORE4 = [*MORE[:7], ("Poochyena", "Pooch+", "Lotad")]
MORE3 = [*MORE[:6], ("Wurmple", "Chic+", "Seedot"), ("Poochyena", "Pooch+", "Lotad")]


def fight(answers, leader, *typed):
    """Uses gym_start with that leader and those answers about the team. All of them have to be asked for."""
    left = answers(leader, *typed)
    gym_start.run()
    assert not left


def finish(answers, monkeypatch, *typed, drawn=None):
    """Uses gym_finish with those answers (deaths first, then the tributes chosen). drawn = the nickname the random
    draw gives. All the answers have to be asked for."""
    pools = []
    monkeypatch.setattr(gym_finish, "draw", lambda pool: pools.append(pool) or drawn)
    left = answers(*typed)
    gym_finish.run()
    assert not left
    finish.asked = left.asked
    return pools


def end_images(monkeypatch):
    """[(rows, file name, notes)] of each image gym_finish makes, which are made as always."""
    made = []
    monkeypatch.setattr(gym_finish, "render", lambda rows, output, *args, **kwargs: made.append(
        (rows, os.path.basename(output), kwargs["notes"])) or render(rows, output, *args, **kwargs))
    return made


def marks(leader):
    """{nickname: its marks in pokemon_list.xlsx} of the leader's team: "+" dead, "#" tributed, "^" soul overdrive,
    "" none."""
    team = [pairs.clean_nick(row[1]) for row in lists.load_teams()[leader.lower()]]
    return {pairs.clean_nick(row[1]): pairs.split_marks(row[1])[1] for row in lists.load_rows(quiet=True)
            if pairs.clean_nick(row[1]) in team}


# ---------- init_run ----------
def test_init_run(new_run):
    """init_run of Emerald for Ana and Beto: run_config.json has the game, players, rules and leaders."""
    new_run()
    config = run_config.load()
    assert config["game"] == "emerald" and config["romhack_name"] is None and config["generations"] == 1
    assert [player["name"] for player in config["players"]] == ["Ana", "Beto"]
    assert config["rules"] == {"tributes": False, "soul_overdrive": False, "childhood_friend": False, "upper_cap": True,
                               "encounters_until_gym": True}
    assert config["progress"] == {"level_cap": None, "custom_cap": False, "started": None, "overdrive": []}
    names = [leader["name"] for leader in config["leaders"]]
    assert names == [g["name"] for g in settings.GAMES["emerald"]["gyms"]] + ["Elite Four"]
    for leader in config["leaders"]:
        assert leader["levels"] == static.leader_levels("emerald")[leader["name"]]
        assert os.path.exists(os.path.join(paths.LEADER_SPRITES, leader["image"]))
    assert len(os.listdir(paths.MEDAL_SPRITES)) == 8
    assert os.listdir(paths.VIDEOS) == [] and os.path.dirname(paths.VIDEOS) == paths.RUN       # for the recordings
    assert len(os.listdir(settings.POKEMON_SPRITES)) == settings.GENERATIONS[1] + 1      # and the Pokédex
    assert not [name for name in files_in(settings.ROOT) if name.endswith((".part", ".download", ".tmp"))]


def test_init_run_fills_the_lists(new_run):
    """init_run: both lists have the locations and the leaders' rows."""
    new_run()
    ws = openpyxl.load_workbook(paths.POKEMON_LIST).worksheets[0]
    assert [cell.value for cell in ws[1]][:4] == settings.POKEMON_LIST_HEADERS
    assert [row[3] for row in lists.load_rows(quiet=True, need_nickname=False)] == static.locations("emerald")
    assert len(ws.data_validations.dataValidation) == 1
    ws = openpyxl.load_workbook(paths.GYM_LIST).worksheets[0]
    assert [cell.value for cell in ws[1]][:6] == [*settings.GYM_LIST_HEADERS, None]   # a gap before the hints
    leaders = [ws.cell(row=row, column=5).value for row in range(2, ws.max_row + 1)]
    expected = [leader["name"] for leader in run_config.load()["leaders"]]
    assert leaders == [name for name in expected for _ in range(settings.GYM_SIZE)]


def test_init_run_with_a_romhack(new_run):
    """init_run with a romhack: its name is the run's, its base game's data is used."""
    new_run("FireRed", romhack="Radical Red: 4", tributes="yes", cap="min")
    config = run_config.load()
    assert paths.run_name() == "Radical_Red_4"
    assert run_config.game_name(config) == "Radical Red: 4"
    assert config["rules"] == {"tributes": True, "soul_overdrive": False, "childhood_friend": False, "upper_cap": False,
                               "encounters_until_gym": False}         # a romhack may have other routes


# ---------- box ----------
def test_box(new_run, answers):
    """box with Enter: Roxanne's cap is saved, and the table is drawn."""
    new_run()
    fill()
    answers("")
    box.run()
    assert run_config.load()["progress"]["level_cap"] == static.leader_levels("emerald")["Roxanne"]["max"]
    with Image.open(paths.BOX_IMAGE) as image:
        assert image.width == sum(settings.STYLE["col_w"])
    assert {"onix.png", "machop.png"} <= set(os.listdir(settings.POKEMON_SPRITES))
    assert os.listdir(settings.SHINY_SPRITES) == ["pidgey_shiny.png"]


def test_an_own_level_cap_lasts_until_the_next_gym(new_run, answers, monkeypatch, capsys):
    """After the 1st gym the players type a cap of 12: every box shows it, so does the 2nd gym, and once it's
    finished it's the next leader's again."""
    levels = static.leader_levels("emerald")
    drawn = []
    monkeypatch.setattr(gym_start, "render", lambda *args, **kwargs: drawn.append(kwargs["level_cap"]))
    new_run()
    fill()
    answers("")
    box.run()                                               # Roxanne's
    fight(answers, "1", "Onyx")
    assert run_config.load()["progress"]["level_cap"] == levels["Roxanne"]["max"]     # not finished yet
    finish(answers, monkeypatch, "")
    assert run_config.load()["progress"]["level_cap"] == levels["Brawly"]["max"]
    answers("12")
    box.run()
    assert box.default_level_cap(run_config.load()) == (12, "your own, until the next gym")
    answers("")
    box.run()                                               # Enter keeps it
    assert run_config.load()["progress"] == {"level_cap": 12, "custom_cap": True, "started": None, "overdrive": []}
    fight(answers, "2", "Onyx")
    assert drawn == [levels["Roxanne"]["max"], 12]          # the 2nd gym shows the players' own cap
    assert run_config.load()["progress"]["level_cap"] == 12
    finish(answers, monkeypatch, "")
    config = run_config.load()
    assert (config["progress"]["level_cap"], config["progress"]["custom_cap"]) == (levels["Wattson"]["max"], False)
    assert box.default_level_cap(config) == (levels["Wattson"]["max"], "Wattson's highest lvl")
    assert f"The level cap is now {levels['Wattson']['max']}, Wattson's highest lvl." in capsys.readouterr().out


def test_typing_the_leader_s_own_cap_is_not_an_own_cap(new_run, answers):
    """The leader's own cap typed in box: it isn't saved as the players' own."""
    new_run()
    fill()
    answers(str(static.leader_levels("emerald")["Roxanne"]["max"]))
    box.run()
    assert run_config.load()["progress"]["custom_cap"] is False


def test_level_cap_of_the_rule_and_the_romhack(new_run):
    """Cap = max or min of the leader's levels, in a base game and a romhack."""
    new_run(romhack="Hack", cap="min")
    level, why = box.default_level_cap(run_config.load())
    assert level == static.leader_levels("emerald")["Roxanne"]["min"]
    assert why == "Roxanne's lowest base game lvl"


# ---------- gym_start ----------
def test_gym_start_saves_the_team_without_finishing_the_gym(new_run, answers):
    """gym_start: the team is saved and the gym marked as started."""
    new_run()
    fill()
    fight(answers, "", "Onyx, Bird")
    assert os.listdir(paths.GYMS) == ["gym1_Roxanne_start.png"]
    teams = lists.load_teams()
    assert [row[1] for row in teams["roxanne"]] == ["Onyx", "Bird"]
    assert marks("Roxanne") == {"Onyx": "", "Bird": ""}
    config = run_config.load()
    assert config["progress"]["started"] == "Roxanne"
    assert lists.next_leader(run_config.leader_order(config), teams, "Roxanne") == (1, "Roxanne")


def test_a_started_gym_is_offered_again_and_its_team_replaced(new_run, answers, capsys):
    """gym_start again on the started gym: its team is replaced."""
    new_run()
    fill()
    fight(answers, "1", "Onyx, Bird")
    fight(answers, "", "Bird")                  # Enter = the started one
    assert "The gym against Roxanne was started and isn't finished" in capsys.readouterr().out
    assert [row[1] for row in lists.load_teams()["roxanne"]] == ["Bird"]


def test_another_gym_cannot_start_before_the_started_one_is_finished(new_run, answers):
    """gym_start on another leader while one is started: refused."""
    new_run()
    fill()
    fight(answers, "1", "Onyx")
    answers("2")
    with pytest.raises(SystemExit, match="Finish the gym against Roxanne first, with gym_finish"):
        gym_start.run()
    assert list(lists.load_teams()) == ["roxanne"]


def test_box_asks_the_forms_the_list_does_not_say_and_writes_them(new_run, answers, capsys):
    """In a romhack the forms of every region can be caught. The shiny Pikachu is a female, the first Meowth a
    Galarian and the other one the original: none of them is asked again."""
    new_run(romhack="Crystal Clear")
    fill([("Pikachu*", "Spark", "Meowth"), ("Meowth", "Coin", "Pikachu-m"), ("Vulpix-a", "Snow", "Onix")])
    answers("f", "Kantonian", "3", "", "")      # Galarian by its number; the last one: the level cap
    box.run()
    assert [row[:3] for row in lists.load_rows(quiet=True)] == [
        ("Pikachu-f*", "Spark", "Meowth-g"), ("Meowth", "Coin", "Pikachu-m"), ("Vulpix-a", "Snow", "Onix")]
    assert run_config.load()["progress"]["original_forms"] == [["Coin", 1, "meowth"]]
    assert "Ana's Pokémon of Spark is Pikachu*" not in capsys.readouterr().out      # the name, without the star
    answers("")
    box.run()


def test_box_only_asks_the_regional_forms_that_the_game_has(new_run, answers, capsys):
    """Emerald has none, so Meowth isn't asked; Pikachu's gender is, until the answer is f or m."""
    new_run()
    fill([("Meowth", "Coin", "Pikachu"), ("?", "Spark", ""), ("", "MISSED", "")])
    answers("girl", "m", "")
    box.run()
    assert lists.load_rows(quiet=True)[0][:3] == ("Meowth", "Coin", "Pikachu-m")
    out = capsys.readouterr().out
    assert "Beto's Pokémon of Coin is Pikachu, whose female looks different." in out
    assert "Please type f (female) or m (male)." in out


def test_init_run_downloads_the_females_and_the_forms_of_the_game(internet, new_run):
    """So that box draws them without downloading. Emerald has no regional forms; a romhack has them all."""
    pokedex = [{"name": name, "url": f"https://pokeapi.co/api/v2/pokemon-species/{n}/"}
               for n, name in ((25, "pikachu"), (52, "meowth"), (95, "onix"))]
    internet.answers["pokemon-species?limit"] = json.dumps({"results": pokedex}).encode()
    new_run()
    sprites = set(os.listdir(settings.POKEMON_SPRITES))
    assert {"pikachu.png", "pikachu-f.png", "meowth.png", "onix.png"} <= sprites and "meowth-g.png" not in sprites
    new_run(romhack="Crystal Clear")
    assert {"meowth-a.png", "meowth-g.png"} <= set(os.listdir(settings.POKEMON_SPRITES))


def test_box_and_encounters_remind_to_finish_a_started_gym(new_run, answers, monkeypatch, capsys):
    """A gym started: box and encounters remind to run gym_finish."""
    new_run()
    fill()
    fight(answers, "1", "Onyx")
    assert run_config.load()["progress"]["started"] == "Roxanne"
    capsys.readouterr()
    answers("")
    box.run()
    encounters.run()
    assert capsys.readouterr().out.count("The gym against Roxanne was started: use gym_finish after the fight.") == 2
    finish(answers, monkeypatch, "")
    assert run_config.load()["progress"]["started"] is None
    answers("")
    box.run()
    assert "was started" not in capsys.readouterr().out


def test_a_started_team_emptied_by_hand_has_to_be_started_again(new_run, answers, monkeypatch):
    """The started team emptied by hand: gym_finish asks to start it again."""
    new_run()
    fill()
    fight(answers, "1", "Onyx")
    lists.save_team("Roxanne", [])
    with pytest.raises(SystemExit, match="The team against Roxanne isn't in .*gym_list.xlsx any more: start the gym "
                                         "again with gym_start"):
        finish(answers, monkeypatch)
    assert run_config.started_gym() is None
    fight(answers, "", "Bird")                                  # Roxanne again: the first without a team
    assert run_config.started_gym() == "Roxanne"


def test_gym_elite_four(new_run, answers):
    """The Champion Cup of Sword: its own letter, and its own image."""
    new_run("Sword")
    fill()
    fight(answers, "c", "Onyx")
    assert os.listdir(paths.GYMS) == ["champion_cup_start.png"]


# ---------- gym_finish ----------
def test_gym_finish_without_a_started_gym_stops(new_run, answers, monkeypatch):
    """gym_finish without a started gym: it stops."""
    new_run()
    fill()
    with pytest.raises(SystemExit, match="There's no gym to finish: start one with gym_start"):
        finish(answers, monkeypatch)


def test_gym_finish_without_deaths_finishes_the_gym(new_run, answers, monkeypatch, capsys):
    """gym_finish with Enter at the deaths: the gym is finished."""
    new_run()
    fill()
    fight(answers, "1", "Onyx, Bird")
    finish(answers, monkeypatch, "")
    assert marks("Roxanne") == {"Onyx": "", "Bird": ""}
    assert "The gym against Roxanne is finished." in capsys.readouterr().out
    assert lists.next_leader(run_config.leader_order(run_config.load()), lists.load_teams()) == (2, "Brawly")


def test_deaths_are_marked_in_pokemon_list(new_run, answers, monkeypatch, capsys):
    """Deaths typed in gym_finish: + after their nicknames in the list."""
    new_run()
    fill()
    fight(answers, "1", "Onyx, Bird")
    finish(answers, monkeypatch, "bird")
    assert marks("Roxanne") == {"Onyx": "", "Bird": "+"}
    assert [row[1] for row in lists.load_rows(quiet=True)][:2] == ["Onyx", "Bird+"]
    fight(answers, "2", "Bird", "Onyx")
    assert "'Bird' is dead." in capsys.readouterr().out


def test_gym_finish_makes_the_image_of_how_the_gym_ended(new_run, answers, monkeypatch):
    """gym_finish: the end image, with the deaths and Victory!."""
    new_run()
    fill()
    fight(answers, "1", "Onyx, Bird")
    made = end_images(monkeypatch)
    finish(answers, monkeypatch, "2")                       # Bird, by its number
    assert made == [([("Onix", "Onyx", "Machop", "Starter"), ("Pidgey*", "Bird+", "Abra", "Littleroot Town")],
                      "gym1_Roxanne_end.png", [])]          # without the tributes clause, no notes
    assert set(os.listdir(paths.GYMS)) == {"gym1_Roxanne_start.png", "gym1_Roxanne_end.png"}
    with Image.open(paths.gym_image(1, "Roxanne", paths.START)) as start, \
            Image.open(paths.gym_image(1, "Roxanne", paths.END)) as end:
        assert end.size == start.size


def test_a_gym_won_without_tributes_says_victory(new_run, answers, monkeypatch):
    """gym_finish without the tributes clause: the banner says Victory!, not Get Ready!."""
    banners = []
    monkeypatch.setattr(table, "draw_vs_banner", lambda *args, **kwargs: banners.append(kwargs))
    new_run()
    fill()
    fight(answers, "1", "Onyx")
    finish(answers, monkeypatch, "")
    assert banners[-1] == {"won": True, "ready": True, "defeat": False}


def drawn_end(monkeypatch):
    """The options of each image gym_finish makes, which are made as always."""
    made = []
    monkeypatch.setattr(gym_finish, "render", lambda *args, **kwargs: made.append(kwargs) or render(*args, **kwargs))
    return made


def test_a_gym_where_every_pair_left_dies_is_wiped(new_run, answers, monkeypatch, capsys):
    """Onyx and Bird, the only pairs that can fight, die: the end image is wiped, with the hint below."""
    new_run()
    fill()
    fight(answers, "1", "Onyx, Bird")
    made = drawn_end(monkeypatch)
    finish(answers, monkeypatch, "Onyx, Bird", "")           # Enter: the run isn't ended
    assert made[0]["wiped"] and not made[0]["won"] and made[0]["notes"] == [gym_finish.WIPED]
    out = capsys.readouterr().out
    assert "No pair can fight any more: game over." in out and "The run isn't ended" in out
    assert marks("Roxanne") == {"Onyx": "+", "Bird": "+"}


def test_a_wipe_can_end_the_run(new_run, answers, monkeypatch):
    """Onyx and Bird die, a wipe, and the players answer yes: end_run starts."""
    new_run()
    fill()
    fight(answers, "1", "Onyx, Bird")
    ended = []
    monkeypatch.setattr(end_run, "run", lambda: ended.append(True))
    finish(answers, monkeypatch, "Onyx, Bird", "yes")
    assert ended == [True]


def test_a_gym_with_a_survivor_is_won(new_run, answers, monkeypatch, capsys):
    """Onyx dies and Bird doesn't: the gym is won, the next leader's cap is set."""
    new_run()
    fill()
    fight(answers, "1", "Onyx, Bird")
    made = drawn_end(monkeypatch)
    finish(answers, monkeypatch, "Onyx")
    assert made[0]["won"] and not made[0]["wiped"] and not made[0]["defeat"]
    assert "The gym against Roxanne is finished." in capsys.readouterr().out
    assert run_config.load()["progress"]["level_cap"] == static.leader_levels("emerald")["Brawly"]["max"]


def test_a_team_that_all_dies_with_pairs_left_is_a_defeat(new_run, answers, monkeypatch, capsys):
    """Onyx, the whole team, dies, but Bird stayed out of the team: a defeat, and Roxanne is fought again."""
    new_run()
    fill()
    answers("")
    box.run()
    cap = run_config.load()["progress"]["level_cap"]
    fight(answers, "1", "Onyx")
    made = drawn_end(monkeypatch)
    finish(answers, monkeypatch, "Onyx")
    assert made[0]["defeat"] and not made[0]["won"] and not made[0]["wiped"]
    assert made[0]["notes"] == [gym_finish.RETRY]
    assert "gym1_Roxanne_defeat.png" in os.listdir(paths.GYMS)
    out = capsys.readouterr().out
    assert "Roxanne won: the whole team died." in out and "game over" not in out
    config = run_config.load()
    assert config["progress"]["started"] is None and config["progress"]["level_cap"] == cap    # the cap stays
    assert "roxanne" not in lists.load_teams() and [row[1] for row in lists.load_rows()][:2] == ["Onyx+", "Bird"]
    fight(answers, "", "Bird")                              # Enter: Roxanne again
    assert [row[1] for row in lists.load_teams()["roxanne"]] == ["Bird"]


def test_a_second_defeat_keeps_the_first_image(new_run, answers, monkeypatch):
    """Roxanne wins twice, against Onyx, then against Bird with Chic left: two defeat images, in order."""
    new_run()
    fill(MORE)
    fight(answers, "1", "Onyx")
    finish(answers, monkeypatch, "Onyx")
    fight(answers, "", "Bird")
    finish(answers, monkeypatch, "Bird")
    assert paths.defeat_images(1, "Roxanne") == [paths.gym_image(1, "Roxanne", "defeat"),
                                                 paths.gym_image(1, "Roxanne", "defeat2")]


def test_a_defeat_has_no_tributes(new_run, answers, monkeypatch):
    """With the tributes clause, a full team of six dies and a seventh pair is left: a defeat, no tributes asked."""
    new_run(tributes="yes")
    fill([*MORE, ("Machop", "Fist", "Ralts"), ("Zigzagoon", "Zag", "Taillow")])
    team = "Onyx, Bird, Mud, Chic, Pooch, Fist"
    fight(answers, "1", team)
    pools = finish(answers, monkeypatch, team)               # only the deaths are asked
    assert pools == [] and finish.asked == [finish.asked[0]]
    assert [row[1] for row in lists.load_rows() if row[1].endswith("#")] == []


def test_the_image_of_how_the_gym_ended_says_who_tributed_each_pair(new_run, answers, monkeypatch):
    """The end image with the tributes: who chose each one."""
    new_run(tributes="yes")
    fill(MORE4)
    fight(answers, "1", "Onyx, Bird, Mud, Chic")
    made = end_images(monkeypatch)
    finish(answers, monkeypatch, "", "2", "Mud", drawn="Chic")           # Ana: Bird by its number
    ((rows, _, notes),) = made
    assert [row[1] for row in rows] == ["Onyx", "Bird#", "Mud#", "Chic#"]
    assert notes == ["Tributes", "Ana: Bird", "Beto: Mud", "Random: Chic"]
    with Image.open(paths.gym_image(1, "Roxanne", paths.START)) as start, \
            Image.open(paths.gym_image(1, "Roxanne", paths.END)) as end:
        assert end.width == start.width
        assert end.height == start.height + style.BLOCK_GAP + 4 * style.NOTE_H + style.NOTE_H // 3   # the 4 lines


def test_a_death_must_be_one_of_the_team(new_run, answers, monkeypatch, capsys):
    """A death typed that isn't in the team: asked again."""
    new_run()
    fill(MORE)
    fight(answers, "1", "Onyx, Bird")
    finish(answers, monkeypatch, "Mud, Bird", "Bird, bird", "Bird")
    shown = capsys.readouterr().out
    assert "'Mud' isn't one of the team that's still alive (Onyx, Bird) or one of their numbers (1 to 2)." in shown
    assert "'Bird' is already there." in shown
    assert marks("Roxanne") == {"Onyx": "", "Bird": "+"}


def test_a_pair_marked_dead_by_hand_counts_as_a_death(new_run, answers, monkeypatch, capsys):
    """A team pair marked + by hand: counted as a death without asking."""
    new_run()
    fill()
    fight(answers, "1", "Onyx, Bird")
    fill([("Onix", "Onyx", "Machop"), ("Pidgey*", "Bird+", "Abra")])
    finish(answers, monkeypatch, "")
    assert "Already dead in the list, so they count as deaths: Bird" in capsys.readouterr().out
    assert marks("Roxanne") == {"Onyx": "", "Bird": "+"}


def test_a_team_all_dead_by_hand_is_not_asked_for_deaths(new_run, answers, monkeypatch):
    """Every team pair marked + by hand: the deaths aren't asked."""
    new_run()
    fill()
    fight(answers, "1", "Bird")
    fill([("Onix", "Onyx", "Machop"), ("Pidgey*", "Bird+", "Abra")])
    finish(answers, monkeypatch)                            # the whole team dead: a defeat (Onyx is left)
    assert "roxanne" not in lists.load_teams()
    assert [row[1] for row in lists.load_rows()][:2] == ["Onyx", "Bird+"]


# ---------- the tributes clause ----------
def test_two_tributes_are_chosen_and_one_is_drawn(new_run, answers, monkeypatch, capsys):
    """No deaths: each player chooses one tribute, and one is drawn."""
    new_run(tributes="yes")
    fill(MORE4)
    fight(answers, "1", "Onyx, Bird, Mud, Chic")
    pools = finish(answers, monkeypatch, "", "Bird", "mud", drawn="Chic")
    assert finish.asked[1:] == ["Tribute chosen by Ana (nickname or number): ",
                                "Tribute chosen by Beto (nickname or number): "]
    assert pools == [["Onyx", "Chic"]]
    assert marks("Roxanne") == {"Onyx": "", "Bird": "#", "Mud": "#", "Chic": "#"}
    fight(answers, "2", "Bird, Onyx")                       # Onyx is the only one left: the team is full
    assert "'Bird' is tributed (# in pokemon_list.xlsx): it can't fight any more leaders." in capsys.readouterr().out
    assert [row[1] for row in lists.load_teams()["brawly"]] == ["Onyx"]


def test_a_tribute_must_be_one_of_the_team_alive(new_run, answers, monkeypatch, capsys):
    """A tribute typed that isn't alive in the team: asked again."""
    new_run(tributes="yes")
    fill(MORE3)
    fight(answers, "1", "Onyx, Bird, Mud")
    finish(answers, monkeypatch, "Mud", "both", "Mud", "Vee", "Bird", "", drawn="Onyx")
    assert capsys.readouterr().out.count("Please type one of: Onyx, Bird, or its number (1 to 2).") == 2
    assert marks("Roxanne") == {"Onyx": "#", "Bird": "#", "Mud": "+"}


def test_one_death_leaves_one_tribute_chosen_by_the_other_player(new_run, answers, monkeypatch):
    """One death: the other player chooses one, and one is drawn."""
    new_run(tributes="yes")
    fill(MORE4)
    fight(answers, "1", "Onyx, Bird, Mud, Chic")
    made = end_images(monkeypatch)
    pools = finish(answers, monkeypatch, "Chic", "Beto", "Bird", drawn="Mud")
    assert finish.asked[1:] == ["Whose Pokémon died? Name or number: ",
                                "Tribute chosen by Ana (nickname or number): "]          # Beto's died
    assert made[0][2] == ["Tributes", "Ana: Bird", "Random: Mud"]
    assert pools == [["Onyx", "Mud"]]
    assert marks("Roxanne") == {"Onyx": "", "Bird": "#", "Mud": "#", "Chic": "+"}


@pytest.mark.parametrize("deaths, typed, asked, notes", [
    ("", ("Bird", "Mud"), ["Tribute chosen by Ana (nickname or number): ",
                           "Tribute chosen by Beto (nickname or number): "],
     ["Tributes", "Ana: Bird", "Beto: Mud", "Random: Chic"]),
    ("Pooch", ("1", "Bird"), ["Whose Pokémon died? Name or number: ",            # Ana's: Beto chooses
                              "Tribute chosen by Beto (nickname or number): "],
     ["Tributes", "Beto: Bird", "Random: Chic"]),
    ("Pooch, Mud", (), [], ["Tributes", "Random: Chic"]),
    ("Pooch, Mud, Bird", (), [], ["No tributes!"])])
def test_every_number_of_deaths(new_run, answers, monkeypatch, capsys, deaths, typed, asked, notes):
    """0: one tribute chosen by each player, then the draw. 1: whose Pokémon died, the other player chooses, then the
    draw. 2: only the draw. 3 or more: no tributes."""
    new_run(tributes="yes")
    fill(MORE)
    fight(answers, "1", "Onyx, Bird, Mud, Chic, Pooch")
    made = end_images(monkeypatch)
    pools = finish(answers, monkeypatch, deaths, *typed, drawn="Chic")
    assert finish.asked[1:] == asked
    assert made[0][2] == notes
    drew = "Random: Chic" in notes
    assert len(pools) == drew and ("*** Chic is the random tribute! ***" in capsys.readouterr().out) is drew


def test_two_deaths_leave_only_the_drawn_tribute(new_run, answers, monkeypatch):
    """Two deaths: only the drawn tribute."""
    new_run(tributes="yes")
    fill(MORE4)
    fight(answers, "1", "Onyx, Bird, Mud, Chic")
    pools = finish(answers, monkeypatch, "Chic, Mud", drawn="Bird")
    assert pools == [["Onyx", "Bird"]]
    assert marks("Roxanne") == {"Onyx": "", "Bird": "#", "Mud": "+", "Chic": "+"}


def test_three_deaths_leave_no_tributes(new_run, answers, monkeypatch):
    """Three deaths: no tributes."""
    new_run(tributes="yes")
    fill(MORE4)
    fight(answers, "1", "Onyx, Bird, Mud, Chic")
    made = end_images(monkeypatch)
    pools = finish(answers, monkeypatch, "Chic, Mud, Bird")
    assert pools == [] and made[0][2] == ["No tributes!"]
    assert marks("Roxanne") == {"Onyx": "", "Bird": "+", "Mud": "+", "Chic": "+"}


def test_a_small_team_gives_the_tributes_it_has(new_run, answers, monkeypatch, capsys):
    """A team of one: only the tributes it can give."""
    new_run(tributes="yes")
    fill([("Onix", "Onyx+", "Machop"), *PAIRS[1:]])         # Bird is the only one that can fight
    fight(answers, "1", "Bird")
    pools = finish(answers, monkeypatch, "", "Bird", "")
    shown = capsys.readouterr().out
    assert "No pair left to choose." in shown and "No pair left to draw." in shown and pools == []
    assert marks("Roxanne") == {"Bird": "#"}


def test_without_the_clause_there_are_no_tributes(new_run, answers, monkeypatch):
    """Without the tributes clause: no tributes are asked."""
    new_run()
    fill(MORE)
    fight(answers, "1", "Onyx, Bird, Mud")
    pools = finish(answers, monkeypatch, "")
    assert pools == [] and set(marks("Roxanne").values()) == {""}
    fight(answers, "2", "Onyx, Bird, Mud")
    assert [row[1] for row in lists.load_teams()["brawly"]] == ["Onyx", "Bird", "Mud"]


def test_repeating_a_finished_gym_keeps_the_tributed_pairs(new_run, answers, monkeypatch, capsys):
    """The mark is in pokemon_list.xlsx: to free a pair, the players take its # away."""
    new_run(tributes="yes")
    fill(MORE4)
    fight(answers, "1", "Onyx, Bird, Mud, Chic")
    finish(answers, monkeypatch, "", "Bird", "Mud", drawn="Onyx")
    fight(answers, "1", "Bird, Chic")                       # Chic is the only one left: the team is full
    assert "'Bird' is tributed (# in pokemon_list.xlsx)" in capsys.readouterr().out
    assert [row[1] for row in lists.load_teams()["roxanne"]] == ["Chic"]


def test_a_tributed_pair_that_dies_later_is_drawn_dead(new_run, answers, monkeypatch, capsys):
    """A tributed pair marked dead later: drawn dead, not gold."""
    new_run(tributes="yes")
    fill(MORE3)
    fight(answers, "1", "Onyx, Bird, Mud")
    finish(answers, monkeypatch, "", "Bird", "Mud", "", drawn="Onyx")
    fill([*MORE[:1], ("Pidgey*", "Bird#+", "Abra"), *MORE[2:5], ("Mudkip", "Mud#", "Treecko")])   # by hand
    for name in os.listdir(settings.WINNER_SPRITES):        # made by the image of gym_finish: only box's count here
        os.remove(os.path.join(settings.WINNER_SPRITES, name))
    answers("")
    box.run()
    assert settings.WINNER_SPRITE.format(name="pidgey_shiny") not in os.listdir(settings.WINNER_SPRITES)
    assert settings.WINNER_SPRITE.format(name="treecko") in os.listdir(settings.WINNER_SPRITES)
    fight(answers, "2", "Bird", "Onyx")
    assert "'Bird' is dead." in capsys.readouterr().out


@pytest.mark.parametrize("tributes, golden", [("yes", {"pidgey_shiny", "abra", "onix", "machop"}), ("no", set())])
def test_tributes_are_only_golden_with_the_clause(new_run, answers, monkeypatch, tributes, golden):
    """A # pair: gold only with the tributes clause."""
    new_run(tributes=tributes)
    fill()
    fight(answers, "1", "Onyx, Bird")
    finish(answers, monkeypatch, "", *(("Bird", "Onyx", "") if tributes == "yes" else ()))
    answers("")
    box.run()
    assert set(os.listdir(settings.WINNER_SPRITES)) == {settings.WINNER_SPRITE.format(name=name) for name in golden}


# ---------- the soul overdrive and childhood friend clauses ----------
def test_the_starter_cannot_be_chosen_and_is_a_joker_in_the_draw(new_run, answers, monkeypatch, capsys):
    """Onyx is the starter pair: the first row of the list, at the location Starter."""
    new_run(tributes="yes", overdrive="yes", friend="yes")
    assert run_config.load()["rules"]["childhood_friend"] is True
    fill(MORE3)
    fight(answers, "1", "Onyx, Bird, Mud")
    assert "Onyx is your childhood friend. Together since the very first step!" in capsys.readouterr().out
    assert lists.load_rows(quiet=True)[0][1] == "Onyx^" and run_config.load()["progress"]["overdrive"] == ["Onyx"]
    pools = finish(answers, monkeypatch, "", "Onyx", "Bird", "Mud", drawn="Onyx")
    shown = capsys.readouterr().out
    assert "In soul overdrive (^): Onyx. They can't be chosen" in shown
    assert "Please type one of: Bird, Mud, or its number" in shown
    assert "Lucky! The draw fell on Onyx, your childhood friend. Together since the very first step!" in shown
    assert pools == [["Onyx"]]
    assert marks("Roxanne") == {"Onyx": "^", "Bird": "#", "Mud": "#"}
    fight(answers, "2", "Onyx")                         # the joker can fight again
    answers("")
    box.run()
    assert settings.WINNER_SPRITE.format(name="onix") not in os.listdir(settings.WINNER_SPRITES)
    assert settings.WINNER_SPRITE.format(name="abra") in os.listdir(settings.WINNER_SPRITES)


def test_a_dead_starter_is_no_joker(new_run, answers, monkeypatch):
    """A starter in soul overdrive that died: no joker in the draw."""
    new_run(tributes="yes", overdrive="yes", friend="yes")
    fill(MORE3)
    fight(answers, "1", "Onyx, Bird, Mud")
    pools = finish(answers, monkeypatch, "Onyx", "2", "Bird", "", drawn="Mud")       # Beto's Onyx died: Ana chooses
    assert pools == [["Mud"]]
    assert marks("Roxanne") == {"Onyx": "^+", "Bird": "#", "Mud": "#"}


SAME = [("Onix", "Onyx", "Machop"), ("Pidgey", "Bird", "Pidgey"), ("Mudkip", "Mud", "Marshtomp"),
        ("Meowth-g", "Coin", "Meowth"), ("Psyduck", "Vee", "")]


def evolution_chains(internet, chains):
    """PokeAPI's evolution chain of each species: {species: chain}."""
    for species, chain in chains.items():
        internet.answers[settings.POKEAPI_SPECIES_URL.format(species)] = json.dumps(
            {"evolution_chain": {"url": f"https://pokeapi.co/api/v2/evolution-chain/{chain}/"}}).encode()


def test_pairs_of_the_same_line_go_into_soul_overdrive(new_run, internet, answers, monkeypatch, capsys):
    """Pairs of the same evolution line: ^ added, and why it's shown."""
    new_run(tributes="yes", overdrive="yes")
    evolution_chains(internet, {"onix": 1, "machop": 2, "mudkip": 3, "marshtomp": 3})
    fill(SAME)
    fight(answers, "1", "Onyx, Bird, Mud, Coin")
    shown = capsys.readouterr().out
    assert "Bird (Pidgey and Pidgey): Two souls, one blazing heart!" in shown
    assert "Mud (Mudkip and Marshtomp)" in shown and "Coin (" not in shown and "Onyx (" not in shown
    assert "Marked as soul overdrive (^) in" in shown
    assert run_config.load()["progress"]["overdrive"] == ["Bird", "Mud"]
    pools = finish(answers, monkeypatch, "", "Onyx", "Coin", drawn="Mud")
    shown = capsys.readouterr().out
    assert "Soul overdrive! The draw fell on Mud. Two souls, one blazing heart!" in shown
    assert pools == [["Bird", "Mud"]]
    assert marks("Roxanne") == {"Onyx": "#", "Bird": "^", "Mud": "^", "Coin": "#"}


def test_only_box_draws_a_shiny_pair_and_a_static_one_can_be_in_soul_overdrive(new_run, internet, answers, capsys):
    """A shiny kept apart and a static pair: only box draws the shiny; the static gets ^."""
    new_run(tributes="yes", overdrive="yes")
    evolution_chains(internet, {"pidgey": 1, "onix": 2, "machop": 3})
    fill([("Onix", "Onyx", "Machop"), ("Pidgey", "Gold~", "Pidgey"), ("Absol", "Blade~", ""),
          ("Pidgey", "Calm|", "Pidgey")])
    capsys.readouterr()
    answers("")
    box.run()
    assert run_config.load()["progress"]["overdrive"] == ["Calm"]        # a static pair can, a shiny one can't
    assert [row[1] for row in lists.load_rows(quiet=True)[1:4]] == ["Gold~", "Blade~", "Calm|^"]
    assert set(os.listdir(settings.SHINY_SPRITES)) == {"pidgey_shiny.png", "absol_shiny.png"}    # always shiny
    encounters.run()
    assert "7 encounters left (encounters until Rustboro City gym is cleared)" in capsys.readouterr().out


def test_soul_overdrive_removed_by_hand_is_not_added_again(new_run, internet, answers, capsys):
    """A ^ removed by hand: it isn't added again."""
    new_run(tributes="yes", overdrive="yes")
    fill([("Pidgey", "Bird", "Pidgey"), ("Onix", "Onyx", "Machop"), ("Abra", "Kadabra^", "Machop")])
    answers("")
    box.run()
    assert [row[1] for row in lists.load_rows(quiet=True)] == ["Bird^", "Onyx", "Kadabra^"]
    assert run_config.load()["progress"]["overdrive"] == ["Kadabra", "Bird"]       # by hand too
    fill([("Pidgey", "Bird", "Pidgey"), ("Onix", "Onyx", "Machop"), ("Abra", "Kadabra", "Machop")])     # removed
    capsys.readouterr()
    answers("")
    box.run()
    assert [row[1] for row in lists.load_rows(quiet=True)] == ["Bird", "Onyx", "Kadabra"]
    assert "Soul overdrive" not in capsys.readouterr().out


def test_without_internet_the_line_is_checked_next_time(new_run, internet, answers):
    """The evolution line can't be checked without internet: it's checked next time."""
    new_run(tributes="yes", overdrive="yes")
    internet.answers[settings.POKEAPI_SPECIES_URL.format("")] = OSError("no internet")
    fill([("Mudkip", "Mud", "Marshtomp")])
    answers("")
    box.run()
    assert lists.load_rows(quiet=True)[0][1] == "Mud"
    del internet.answers[settings.POKEAPI_SPECIES_URL.format("")]
    evolution_chains(internet, {"mudkip": 3, "marshtomp": 3})
    answers("")
    box.run()
    assert lists.load_rows(quiet=True)[0][1] == "Mud^"


def test_no_soul_overdrive_without_its_clause(new_run, answers):
    """Pairs of the same line without the clause: no ^."""
    new_run(tributes="yes")
    fill([("Pidgey", "Bird", "Pidgey"), ("Onix", "Onyx", "Machop")])
    answers("")
    box.run()
    assert [row[1] for row in lists.load_rows(quiet=True)] == ["Bird", "Onyx"]


def test_the_starter_can_be_a_tribute_without_the_childhood_friend_clause(new_run, answers, monkeypatch):
    """The starter without the childhood friend clause: it can be a tribute."""
    new_run(tributes="yes")
    fill(MORE3)
    fight(answers, "1", "Onyx, Bird, Mud")
    finish(answers, monkeypatch, "", "Onyx", "Bird", "", drawn="Mud")
    assert marks("Roxanne") == {"Onyx": "#", "Bird": "#", "Mud": "#"}


# ---------- encounters ----------
def test_encounters(new_run, capsys):
    """Before Roxanne: 11 locations (Route 116 and Rusturf Tunnel too), 3 pairs complete and 1 missed among them."""
    new_run()
    fill()
    encounters.run()
    assert "7 encounters left (encounters until Rustboro City gym is cleared)" in capsys.readouterr().out
    assert files_in(paths.IMAGES) == {"encounters_left.png", "encounters_map.png"}


def test_encounters_go_on_to_the_next_milestone_once_the_gym_is_cleared(new_run, answers, monkeypatch, capsys):
    """A started gym isn't cleared yet. Once Roxanne is beaten, the ones before Brawly: Route 105 and Dewford Town."""
    drawn = []
    monkeypatch.setattr(encounters, "render", lambda rows, output, **kwargs: drawn.append(kwargs["heading"]))
    monkeypatch.setattr(encounters, "render_map", lambda locations, output, heading: drawn.append(locations))
    new_run()
    fill()
    fight(answers, "1", "Onyx")
    encounters.run()
    assert "7 encounters left (encounters until Rustboro City gym is cleared)" in capsys.readouterr().out
    finish(answers, monkeypatch, "")
    encounters.run()
    assert "9 encounters left (encounters until Dewford Town gym is cleared)" in capsys.readouterr().out
    assert drawn[2] == "Encounters until Dewford Town gym is cleared" and "Rustboro City" in drawn[3]


@pytest.mark.parametrize("romhack, until", [("", "no"), ("Hack", ""), ("Hack", "no")],
                         ids=["turned off", "romhack", "romhack turned off"])
def test_encounters_until_the_next_gym_can_be_turned_off(new_run, capsys, romhack, until):
    """Then every encounter left is shown. In a romhack it's off unless the players turn it on."""
    new_run(romhack=romhack, until=until)
    fill()
    encounters.run()
    assert f"{len(static.locations('emerald')) - 4} encounters left\n" in capsys.readouterr().out


def test_encounters_until_the_next_gym_in_a_romhack_if_the_players_want(new_run, capsys):
    """A romhack with the milestones turned on: they're used."""
    new_run(romhack="Hack", until="yes")
    fill()
    encounters.run()
    assert "7 encounters left (encounters until Rustboro City gym is cleared)" in capsys.readouterr().out


def test_encounters_after_every_leader_and_the_rows_the_players_add(new_run, capsys):
    """With every leader beaten, every encounter left. A row whose location isn't one of the game's is always shown."""
    new_run()
    fill()
    lists.add_locations(paths.POKEMON_LIST, ["Mirage Island 2"])
    for leader in run_config.load()["leaders"]:
        lists.save_team(leader["name"], [("Onix", "Onyx", "Machop", "Starter")])
    encounters.run()
    assert f"{len(static.locations('emerald')) - 4 + 1} encounters left\n" in capsys.readouterr().out


def test_encounters_with_none_left_until_the_milestone(new_run, capsys):
    """Every encounter before the next gym done: no image, and it says so."""
    new_run()
    fill([("Onix", f"N{n}", "Machop") for n in range(12)])
    encounters.run()
    assert "No encounters left until Rustboro City gym is cleared" in capsys.readouterr().out
    assert not files_in(paths.IMAGES)


def test_encounters_with_none_left(new_run, capsys):
    """Every encounter done: no image, and it says so."""
    new_run()
    fill([("Onix", f"N{n}", "Machop") for n in range(len(static.locations("emerald")))])
    encounters.run()
    assert "No encounters left" in capsys.readouterr().out and not files_in(paths.IMAGES)


# ---------- end_run ----------
def test_end_run_keeps_the_history(new_run, answers):
    """end_run with a history copy: run_data and images are kept in history/."""
    new_run()
    fill()
    encounters.run()
    with open(os.path.join(paths.RUN, "notes.txt"), "w") as f:
        f.write("mine")
    with open(os.path.join(paths.VIDEOS, "gym1.mp4"), "wb") as f:
        f.write(b"a recording")
    answers("", "", "", "end_run")
    end_run.run()
    assert not paths.runs() and os.path.isdir(settings.SHARED_SPRITES)
    (name,) = os.listdir(settings.HISTORY)
    assert name.endswith("_Emerald_history")
    assert files_in(os.path.join(settings.HISTORY, name)) == {
        "notes.txt", "run_data/run_config.json", "run_data/pokemon_list.xlsx", "run_data/gym_list.xlsx",
        "images/encounters_left.png", "images/encounters_map.png", "videos/gym1.mp4"}


def test_end_run_deletes_everything_if_asked(new_run, answers, capsys):
    """end_run without a copy and with shared_sprites: everything is removed."""
    new_run()
    open(os.path.join(paths.VIDEOS, "gym1.mp4"), "wb").close()
    answers("no", "yes", "end_run")
    end_run.run()
    assert "the 1 video in" in capsys.readouterr().out                  # named in the warning
    assert not paths.runs()
    assert not os.path.exists(settings.SHARED_SPRITES) and not os.path.exists(settings.HISTORY)
    assert not os.path.exists(settings.ACTIVE_RUN)          # it named the run that was removed


def test_end_run_only_removes_the_active_run(new_run, answers):
    """end_run with two runs: only the active one is removed."""
    new_run("Red")
    new_run("Emerald")
    answers("no", "no", "end_run")
    end_run.run()
    assert [paths.run_name(folder) for folder in paths.runs()] == ["Red"]
    assert not os.path.exists(settings.ACTIVE_RUN)


def test_end_run_leaves_the_choice_of_another_run(new_run, answers):
    """end_run of a run that isn't the chosen one: .active_run stays."""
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
    """switch_run by name on the command line, and by typing it: the active run changes."""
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
    """Started without a mode: the menu, and the mode typed runs."""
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
