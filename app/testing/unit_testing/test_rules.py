"""The rules of the run: leaders, teams, banned winners, level cap and the data they come from."""
import pytest

from app.core import pairs, paths, settings
from app.downloads import static_data, trainers
from app.modes import box, encounters, gym_finish, gym_start, switch_run
from app.run import lists, run_config

ORDER = [(1, "Roxanne"), (2, "Brawly"), (7, "Tate & Liza"), (None, "Elite Four")]
ONYX, BAT = ("Onix", "Onyx", "Machop", "Route 1"), ("Machop", "Bat", "Pidgey", "Route 2")


# ---------- leaders ----------
@pytest.mark.parametrize("typed, number", [
    ("1", 1), ("roxanne", 1), ("1 Roxanne", 1), ("2", 2), ("Tate & Liza", 7), ("tate and liza", 7),
    ("e", None), ("E4", None), ("elite four", None),
])
def test_find_leader(typed, number):
    """Leaders typed by number, name or E: found."""
    assert gym_start.find_leader(typed, ORDER)[0] == number


def test_champion_cup_has_its_own_letter():
    """The Champion Cup: its own letter, C."""
    assert gym_start.find_leader("c", [(1, "Milo"), (None, "Champion Cup")]) == (None, "Champion Cup")


def test_next_leader_is_the_started_one_or_the_first_without_a_team():
    """The next leader: the started one, or the first without a team."""
    assert lists.next_leader(ORDER, {}) == (1, "Roxanne")
    assert lists.next_leader(ORDER, {"roxanne": [ONYX], "tate & liza": [ONYX]}) == (2, "Brawly")
    assert lists.next_leader(ORDER, {"roxanne": [ONYX], "brawly": [ONYX]}, "brawly") == (2, "Brawly")
    assert lists.next_leader(ORDER, {name.lower(): [ONYX] for _, name in ORDER}) is None
    assert lists.next_leader(ORDER, {}, "Somebody else") is None


@pytest.mark.parametrize("deaths, counts", [(0, (2, True)), (1, (1, True)), (2, (0, True)), (3, (0, False)),
                                            (5, (0, False))])
def test_every_death_takes_the_place_of_a_tribute(deaths, counts):
    """0 to 4 deaths: the tributes left."""
    assert gym_finish.tribute_counts(deaths) == counts


def test_each_player_chooses_a_tribute_or_both_choose_one():
    """Whose Pokémon died: who chooses the tribute."""
    assert gym_finish.choosers(2, ["Ana", "Beto"]) == ["Ana", "Beto"]
    assert gym_finish.choosers(1, ["Ana", "Beto"]) == ["both players"]                # both Pokémon died
    assert gym_finish.choosers(1, ["Ana", "Beto"], "Ana") == ["Beto"]                # Ana's died: Beto chooses
    assert gym_finish.choosers(1, ["Ana", "Beto"], "Beto") == ["Ana"]
    assert gym_finish.choosers(0, ["Ana", "Beto"]) == []


def test_dead_before_is_a_team_pair_dead_in_the_list():
    """A team pair already dead in the list: dead before the gym."""
    team = [ONYX + ("Roxanne",), BAT + ("Roxanne",)]
    rows = [ONYX[:1] + ("Onyx+",) + ONYX[2:], BAT]
    assert gym_finish.dead_before(team, rows) == ["Onyx"]
    assert gym_finish.dead_before(team, rows + [ONYX]) == []            # a new Onyx is alive: the name was reused


@pytest.mark.parametrize("game, gyms", [("emerald", 8), ("gold", 16)])
def test_elite_four_goes_after_gym_8(game, gyms):
    """The Johto games: the Elite Four after gym 8."""
    assert len(settings.GAMES[game]["gyms"]) == gyms
    order = run_config.fight_order(game, list(range(1, gyms + 1)), "elite")
    assert order.index("elite") == 8 and len(order) == gyms + 1


def test_elite_four_name():
    """Emerald and Sword: Elite Four and Champion Cup."""
    assert run_config.elite_four_name("emerald") == "Elite Four"
    assert run_config.elite_four_name("sword") == "Champion Cup"


# ---------- teams ----------
def test_why_a_pair_cannot_fight():
    """Dead, tributed, missed and incomplete pairs: why they can't fight."""
    assert gym_start.why_not(ONYX) is None
    assert "dead" in gym_start.why_not(("Onix", "Onyx+", "Machop", ""))
    assert "Pokémon 2" in gym_start.why_not(("Onix", "Onyx", "?", ""))
    assert "Pokémon 1 or Pokémon 2" in gym_start.why_not(("", "Onyx", "", ""))
    assert "tributed" in gym_start.why_not(("Onix", "Onyx #", "Machop", ""))
    assert "dead" in gym_start.why_not(("Onix", "Onyx#+", "Machop", ""))


def test_a_nickname_used_again_is_the_one_alive(answers):
    """A nickname used twice: the one alive."""
    answers("Onyx")
    assert gym_start.ask_team([("Onix", "Onyx+", "Machop", ""), ONYX]) == [ONYX]


# ---------- encounters ----------
@pytest.mark.parametrize("row, left", [
    (("", "", "", "Route 1"), True), (("Onix", "Onyx", "?", "Route 1"), True),
    (("Onix", "", "Machop", "Route 1"), False), (("", "MISSED", "", "Route 1"), False), (ONYX, False),
    (("Pidgey", "Gold~", "", "Route 1"), False), (("", "Gold ~ +", "", "Route 1"), False),
    (("Snorlax", "Zzz|", "", "Route 7"), False), (("", "Zzz|^", "", "Route 7"), False),
])
def test_encounters_left(row, left):
    """Rows with and without Pokémon, missed, static and shiny: which are left."""
    assert encounters.is_left(row) is left


def test_box_draws_the_static_then_the_shiny_pairs_last():
    """box's order: the static, then the shiny pairs, last."""
    shiny, other = ("Absol", "Blade~", "", "Route 9"), ("Onix", "Rock", "Machop", "Route 1")
    static = ("Snorlax", "Zzz|", "Snorlax", "Route 7")
    assert pairs.box_order([shiny, static, ONYX, other]) == [ONYX, other, static, shiny]


@pytest.mark.parametrize("nick, base, marks", [
    ("Gleam~", "Gleam", "~"), ("Zzz|^", "Zzz", "|^"), ("Zzz | +", "Zzz", "|+"), ("Gleam*", "Gleam*", ""),
])
def test_static_and_shiny_marks(nick, base, marks):
    """Nicknames with | and ~: their marks."""
    assert pairs.split_marks(nick) == (base, marks)


# ---------- level cap ----------
@pytest.mark.parametrize("value, valid", [(1, True), (100, True), (0, False), (101, False), (None, False),
                                          (True, False), ("50", False), (50.0, False)])
def test_valid_level(value, valid):
    """Values for a level: which are levels."""
    assert run_config.valid_level(value) is valid


def test_default_level_cap_is_the_user_s_own_until_the_next_gym():
    """The players' own cap: the default until the next gym."""
    config = {"rules": {}, "progress": {"level_cap": 12, "custom_cap": True}, "leaders": []}
    assert box.default_level_cap(config) == (12, "your own, until the next gym")


def test_default_level_cap_is_the_saved_one_without_a_gym_list():
    """No gym list: the saved cap."""
    config = {"rules": {}, "progress": {"level_cap": 30}, "leaders": []}
    assert box.default_level_cap(config) == (30, "the last one used")
    config["progress"]["level_cap"] = None
    assert box.default_level_cap(config) == (None, "")


# ---------- runs ----------
def test_find_run():
    """Runs found by whole name, part of it or number."""
    runs = [paths.new_run(name) for name in ("Emerald", "Radical_Red", "Red")]
    assert switch_run.find("red", runs) == runs[2]              # the whole name goes first
    assert switch_run.find("radical red", runs) == runs[1]
    assert switch_run.find("rad", runs) == runs[1]
    assert switch_run.find("1", runs) == runs[0]
    assert switch_run.find("4", runs) is None
    assert switch_run.find("r", runs) is None                   # it could be several


# ---------- downloads ----------
def test_trainer_sprites_go_from_best_to_worst(monkeypatch):
    """A trainer's sprites: from the game's tags to any variant."""
    monkeypatch.setattr(trainers, "_showdown_index", {"misty", "misty-gen1", "misty-gen2", "brock"})
    assert trainers.showdown_candidates("Misty", ["gen2"]) == ["misty-gen2", "misty", "misty-gen1"]


def test_locations_of_the_source():
    """The route file: its locations, in order."""
    text = "# comment\nRoute 1|pidgey,rattata\nEmpty Town|\n--1|Brock|\nRoute 1|pidgey\nRoute 2| , \n\nRoute 3|onix"
    assert static_data.parse_locations(text) == ["Route 1", "Route 3"]


def test_battles_of_the_source():
    """The route file: its battles."""
    text = "--1|Brock|Pewter\ngeodude|12|tackle\nonix|14|bind\n--e1|Lorelei|\n#x|99\ndewgong|54|surf"
    assert static_data.parse_battles(text) == [("1", "Brock", [12, 14]), ("e1", "Lorelei", [54])]



def test_after_the_last_leader_the_level_cap_stays(capsys):
    """No leader left after the Elite Four: the cap is the one there was."""
    config = {"rules": {}, "progress": {"level_cap": 70, "custom_cap": True}, "leaders": []}
    gym_finish.next_cap(config)
    assert config["progress"] == {"level_cap": 70, "custom_cap": True} and not capsys.readouterr().out


# ---------- milestones ----------
@pytest.fixture
def fought(game):
    """fought(key, started): a run of that game whose next leader is the started one."""
    def make(key, started):
        config = game(key)
        data = settings.GAMES[key]
        config["leaders"] = run_config.fight_order(key, [{"number": n, "name": gym["name"]} for n, gym in
                                                         enumerate(data["gyms"], 1)],
                                                   {"number": None, "name": run_config.elite_four_name(key)})
        config["progress"]["started"] = started
        return config
    return make


@pytest.mark.parametrize("key, started, gym, reachable, not_yet", [
    ("emerald", "Roxanne", "Rustboro City gym", "Route 116", "Route 105"),
    ("emerald", "Juan", "Sootopolis City gym", "Route 128", "Ever Grande City"),
    ("firered", "Lt. Surge", "Vermilion City gym", "Celadon City", "Power Plant"),
    ("sword", "Champion Cup", "the Champion Cup", "Route 10", "Crown Shrine"),
    ("heartgold", "Elite Four", "the Elite Four", "Victory Road", "Pallet Town"),
    ("heartgold", "Brock", "Pewter City gym", "Pallet Town", "Mt. Silver")],
    ids=["before roxanne", "last gym", "after misty", "champion cup", "johto ends", "kanto"])
def test_the_next_milestone_is_of_the_next_leader_not_beaten(fought, key, started, gym, reachable, not_yet):
    """Route 116 can be reached before Roxanne, Route 105 needs Mr. Briney; in HeartGold, Kanto comes after the Elite
    Four."""
    milestone = encounters.next_milestone(fought(key, started))
    assert milestone["gym"] == gym and reachable in milestone["locations"] and not_yet not in milestone["locations"]


def test_an_open_game_has_no_milestones(fought):
    """Scarlet: no milestones."""
    assert encounters.next_milestone(fought("scarlet", "Katy")) is None


@pytest.mark.parametrize("rules, romhack, on", [({}, None, True), ({}, "Hack", False),
                                                ({"encounters_until_gym": True}, "Hack", True),
                                                ({"encounters_until_gym": False}, None, False)],
                         ids=["older run", "older romhack run", "romhack turned on", "turned off"])
def test_runs_made_before_the_choice_go_by_whether_they_are_a_romhack(fought, rules, romhack, on):
    """Runs without the choice: on in a base game, off in a romhack."""
    config = fought("emerald", "Roxanne")
    config["rules"], config["romhack_name"] = rules, romhack
    assert (encounters.next_milestone(config) is not None) == on


@pytest.mark.parametrize("pairs, marks, wiped", [
    ([ONYX, BAT], {"Onyx": "+", "Bat": "+"}, True),
    ([ONYX, BAT], {"Onyx": "+", "Bat": "#"}, True),                 # the last one alive, tributed
    ([ONYX, BAT], {"Onyx": "+"}, False),                            # Bat can still fight
    ([ONYX, ("Machop", "Bat+", "Pidgey", "")], {"onyx": "+"}, True),     # Bat was dead already; capitals
    ([ONYX, ("", "MISSED", "", ""), ("Abra", "Vee", "", ""), ("Absol", "Gold~", "Absol", "")], {"Onyx": "+"},
     True),                                                         # missed, incomplete and kept apart
    ([ONYX, ("Machop", "Bat^#", "Pidgey", "")], {"Onyx": "+"}, False),   # ^ nullifies #: Bat can fight
])
def test_a_gym_is_wiped_when_no_pair_can_fight_after_its_marks(pairs, marks, wiped):
    """Lists after a gym's deaths and tributes: wiped only if no pair is left that can fight."""
    assert gym_finish.wiped(pairs, marks) is wiped
