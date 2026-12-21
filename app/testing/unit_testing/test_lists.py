"""The run's own files, function by function: the Excel lists and run_config.json."""
import json
import os

import openpyxl
import pytest

from app.core import paths, settings
from app.run import lists, run_config

ONYX = ("Onix", "Onyx", "Zubat", "Route 1", "Roxanne")
BAT = ("Zubat", "Bat+", "Pidgey", "Route 2", "Roxanne")


@pytest.fixture
def lists_made():
    """A run with both lists just made, as init_run leaves them before filling them."""
    paths.use("Test")
    os.makedirs(paths.RUN_DATA)
    lists.create_lists()


def sheet(path):
    return openpyxl.load_workbook(path).worksheets[0]


def column(path, header, headers):
    """The values of a column, down to the last row of the list (the hints on the right use the first rows too)."""
    ws = sheet(path)
    last = lists._last_row(ws, headers)
    return [ws.cell(row=row, column=headers.index(header) + 1).value for row in range(2, last + 1)]


# ---------- creating ----------
def test_create_lists_makes_both_with_their_headers_and_hints(capsys):
    paths.use("Test")
    os.makedirs(paths.RUN_DATA)
    lists.create_lists()
    for path, headers in ((paths.POKEMON_LIST, settings.POKEMON_LIST_HEADERS),
                          (paths.GYM_LIST, settings.GYM_LIST_HEADERS)):
        ws = sheet(path)
        assert [cell.value for cell in ws[1]][:len(headers)] == headers
        assert ws.freeze_panes == "A2"
        hints = [ws.cell(row=row, column=len(headers) + 2).value for row in range(1, len(lists.HINTS) + 1)]
        assert hints == lists.HINTS
    assert capsys.readouterr().out.count("(headers only)") == 2


def test_add_locations_fills_only_the_location(lists_made, capsys):
    lists.add_locations(paths.POKEMON_LIST, ["Route 101", "Petalburg City", "Route 102"])
    assert "Added 3 locations" in capsys.readouterr().out
    headers = settings.POKEMON_LIST_HEADERS
    assert column(paths.POKEMON_LIST, "Location", headers) == ["Route 101", "Petalburg City", "Route 102"]
    assert column(paths.POKEMON_LIST, "Nickname", headers) == [None, None, None]


def test_add_pokemon_choices_puts_a_hidden_list_in_the_pokemon_cells(lists_made):
    lists.add_locations(paths.POKEMON_LIST, ["Route 101", "Route 102"])
    lists.add_pokemon_choices(["Bulbasaur", "Ivysaur", "Venusaur"])
    wb = openpyxl.load_workbook(paths.POKEMON_LIST)
    assert wb.sheetnames == [wb.worksheets[0].title, lists.CHOICES_SHEET]      # the list itself stays first
    choices = wb[lists.CHOICES_SHEET]
    assert choices.sheet_state == "hidden" and not choices.protection.sheet     # nothing in the run is protected
    assert [row[0] for row in choices.iter_rows(values_only=True)] == ["Bulbasaur", "Ivysaur", "Venusaur"]
    (validation,) = wb.worksheets[0].data_validations.dataValidation
    assert validation.formula1 == f"={lists.CHOICES_NAME}" and not validation.showErrorMessage
    assert set(str(validation.sqref).split()) == {"A2", "C2", "A3", "C3"}     # both Pokémon cells of every row
                                                                                # with a location


def test_add_leaders_gives_each_leader_its_rows_in_order(lists_made):
    lists.add_leaders(["Roxanne", "Brawly", "Elite Four"])
    leaders = column(paths.GYM_LIST, "Leader", settings.GYM_LIST_HEADERS)
    assert leaders == ["Roxanne"] * settings.GYM_SIZE + ["Brawly"] * settings.GYM_SIZE + \
        ["Elite Four"] * settings.GYM_SIZE
    lists.check_leaders(["Roxanne", "brawly", "Elite Four"])          # every one has its rows: it doesn't stop
    assert lists._leader_rows(sheet(paths.GYM_LIST), "BRAWLY") == \
        list(range(2 + settings.GYM_SIZE, 2 + 2 * settings.GYM_SIZE))


def test_last_row_only_counts_the_columns_of_the_list(lists_made):
    ws = sheet(paths.POKEMON_LIST)
    assert lists._last_row(ws, settings.POKEMON_LIST_HEADERS) == 1      # the hints on the right don't count
    ws.cell(row=4, column=1).value = "Onix"
    assert lists._last_row(ws, settings.POKEMON_LIST_HEADERS) == 4


# ---------- teams ----------
def test_a_saved_team_is_read_back_and_replaced(lists_made):
    lists.add_leaders(["Roxanne", "Brawly"])
    lists.save_team("Roxanne", [ONYX, BAT])
    lists.save_team("Brawly", [ONYX[:4] + ("Brawly",)])
    assert lists.load_teams() == {"roxanne": [ONYX + ("",), BAT + ("",)], "brawly": [ONYX[:4] + ("Brawly", "")]}
    lists.save_results("Roxanne", {"onyx": "Chosen", "bat": "Dead"})
    lists.save_team("Roxanne", [BAT])                                  # a new team, smaller, not finished yet
    assert lists.load_teams()["roxanne"] == [BAT + ("",)]
    assert column(paths.GYM_LIST, "Leader", settings.GYM_LIST_HEADERS).count("Roxanne") == settings.GYM_SIZE


def test_results_finish_a_gym_and_give_its_tributes(lists_made):
    lists.add_leaders(["Roxanne", "Brawly"])
    pooch = ("Poochyena", "Pooch", "Lotad", "Route 3", "Roxanne")
    lists.save_team("Roxanne", [ONYX, BAT, pooch])
    teams = lists.load_teams()
    assert not lists.finished(teams["roxanne"]) and not lists.finished([])
    lists.save_results("Roxanne", {"onyx": "Chosen", "bat": "Dead", "pooch": "Random"})
    lists.save_team("Brawly", [ONYX[:4] + ("Brawly",)])
    lists.save_results("Brawly", {"onyx": "Chosen"})
    teams = lists.load_teams()
    assert [row[5] for row in teams["roxanne"]] == ["Chosen", "Dead", "Random"] and lists.finished(teams["roxanne"])
    assert lists.tributes(teams) == {"onyx": "Brawly", "pooch": "Roxanne"}       # the last leader it was given to
    assert lists.tribute_names(teams) == ["Onyx", "Pooch"]                         # once each, dead ones left out


def test_results_add_the_banned_header_to_an_older_list(lists_made):
    """gym_list.xlsx made before the Banned column: its header is added with the first results."""
    lists.add_leaders(["Roxanne"])
    wb = openpyxl.load_workbook(paths.GYM_LIST)
    wb.worksheets[0].cell(row=1, column=6).value = None
    wb.save(paths.GYM_LIST)
    lists.save_team("Roxanne", [ONYX])
    lists.save_results("Roxanne", {"onyx": "No"})
    assert sheet(paths.GYM_LIST).cell(row=1, column=6).value == "Banned"
    assert lists.load_teams()["roxanne"] == [ONYX + ("No",)]


def test_the_started_gym_is_kept_for_the_menu(lists_made, capsys):
    config = {"rules": {}, "progress": {}, "leaders": [{"number": 1, "name": "Roxanne"}],
              "players": [{"name": "Ana"}, {"name": "Beto"}]}
    lists.add_leaders(["Roxanne"])
    lists.remind_started(config)
    assert config["progress"].get("started") is None and "was started" not in capsys.readouterr().out
    lists.save_team("Roxanne", [ONYX])
    lists.remind_started(config)
    assert "The gym against Roxanne was started: use gym_finish" in capsys.readouterr().out
    assert run_config.started_gym() == "Roxanne"
    lists.save_results("Roxanne", {"onyx": "No"})
    assert lists.sync_started(config) is None and run_config.started_gym() is None


def test_without_gym_list_no_gym_is_started(lists_made):
    os.remove(paths.GYM_LIST)
    config = {"progress": {"started": "Roxanne"}, "leaders": []}
    assert lists.sync_started(config) is None and config["progress"]["started"] is None


def test_mark_dead_adds_the_mark_to_the_alive_pair(lists_made, capsys):
    from conftest import fill
    lists.add_locations(paths.POKEMON_LIST, ["Route 101", "Route 102", "Route 103"])
    fill([("Onix", "Onyx+", "Zubat"), ("Onix", "Onyx", "Zubat"), ("Abra", "Bird", "Ralts")])
    lists.mark_dead(["Onyx", "Bird"])
    assert [row[1] for row in lists.load_rows(quiet=True)] == ["Onyx+", "Onyx+", "Bird+"]
    assert "Marked as dead in" in capsys.readouterr().out


def test_cells_are_always_texts_and_always_as_many():
    assert lists._cells((None, "  Onyx ", 7), 4) == ["", "Onyx", "7", ""]


def test_load_rows_reads_the_pairs_and_says_how_many(lists_made, capsys):
    from conftest import fill
    lists.add_locations(paths.POKEMON_LIST, ["Route 101", "Route 102", "Route 103"])
    fill([("Onix", "Onyx", "Zubat"), ("Abra", "Bird", "?")])
    assert lists.load_rows() == [("Onix", "Onyx", "Zubat", "Route 101"), ("Abra", "Bird", "?", "Route 102")]
    out = capsys.readouterr().out
    assert "1 rows without a nickname yet" in out and "Read 2 rows" in out


# ---------- run_config.json ----------
CONFIG = {"game": "emerald", "game_name": "Emerald", "romhack_name": None, "generations": 3,
          "players": [{"name": "Ana", "gender": "girl", "image": "trainer_emerald_girl.png"},
                      {"name": "Beto", "gender": "boy", "image": "trainer_emerald_boy.png"}],
          "rules": {"tributes": False, "upper_cap": True}, "progress": {"level_cap": 20},
          "leaders": [{"number": 1, "name": "Roxanne", "levels": {"min": 12, "max": 15}, "image": "gym1_roxanne.png"},
                      {"number": None, "name": "Elite Four", "levels": {"min": 46, "max": 58},
                       "image": "elite_four.png", "members": ["Sidney"], "champion": "Wallace"}]}


def test_run_config_is_saved_and_read_back(capsys):
    paths.use("Test")
    os.makedirs(paths.RUN_DATA)
    run_config.save(CONFIG)
    assert run_config.load() == CONFIG
    assert "Saved" in capsys.readouterr().out


def test_run_config_has_one_line_per_player_and_leader():
    text = run_config._dump(CONFIG)
    assert json.loads(text) == CONFIG
    lines = text.splitlines()
    for item in CONFIG["players"] + CONFIG["leaders"]:              # each one whole in its own line
        assert sum(json.dumps(item, ensure_ascii=False) in line for line in lines) == 1
    assert run_config._dump({"progress": {}, "leaders": []}) == '{\n  "progress": {},\n  "leaders": []\n}\n'


def test_leader_order_is_number_and_name():
    assert run_config.leader_order(CONFIG) == [(1, "Roxanne"), (None, "Elite Four")]


def test_a_joker_is_not_a_tribute(lists_made):
    """The childhood friend clause: the starter drawn is a joker, and no tribute."""
    lists.add_leaders(["Roxanne"])
    starter = ("Treecko", "Leaf", "Mudkip", "Starter", "Roxanne")
    lists.save_team("Roxanne", [starter, ONYX])
    lists.save_results("Roxanne", {"leaf": "Joker", "onyx": "Chosen"})
    assert lists.tribute_names(lists.load_teams()) == ["Onyx"]
