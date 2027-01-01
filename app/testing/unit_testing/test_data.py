"""The files that come with the program agree with each other, for every game."""
import os
import re

import pytest
from conftest import PROJECT
from PIL import Image

from app import cli
from app.core import settings, static
from app.rendering.region_map import find_places
from app.run.run_config import elite_four_name

GAMES = sorted(settings.GAMES)
MAPS = sorted(key for key in static.region_maps() if not key.startswith("_"))

# locations that aren't on any map, on purpose: the islands that move and the underground
MIRAGE = {"Soaring", "Edge of space", "Mirage Island", "Nameless Cavern", "Fabled Cave", "Trackless Forest",
          "Crescent Isle", "Mirage Forest", "Mirage Mountain"}
NOT_ON_THE_MAP = {"omegaruby": MIRAGE, "alphasapphire": MIRAGE}
UNDERGROUND = ("brilliantdiamond", "shiningpearl")


# ---------- games ----------
@pytest.mark.parametrize("game", GAMES)
def test_every_game_has_its_data(game):
    """Every game: levels, locations and maps."""
    data = settings.GAMES[game]
    assert data["name"] and data["boy"] and data["girl"] and data["champion"] and data["elite_four"]
    assert data["generation"] in settings.GENERATIONS
    assert all(gym["name"] and gym["medal"] for gym in data["gyms"])
    assert data.get("elite_four_after", 0) <= len(data["gyms"])


@pytest.mark.parametrize("game", GAMES)
def test_the_milestones_are_locations_of_the_game_that_only_grow(game):
    """Every leader of the game, in the order they're fought, with locations of the game: each one keeps the ones of
    the leaders before it. Only Scarlet and Violet, which are open, have none."""
    data = settings.GAMES[game]
    order = [gym["name"] for gym in data["gyms"]]
    order.insert(data.get("elite_four_after", len(order)), elite_four_name(game))
    milestones = static.milestones(game)
    if game in ("scarlet", "violet"):
        assert milestones == {}
        return
    assert list(milestones) == order
    locations, before = static.locations(game), set()
    for milestone in milestones.values():
        assert milestone["gym"] and set(milestone["locations"]) <= set(locations)
        assert before <= set(milestone["locations"])
        assert milestone["locations"] == [name for name in locations if name in milestone["locations"]]   # play order
        before = set(milestone["locations"])


@pytest.mark.parametrize("game", GAMES)
def test_every_leader_has_levels(game):
    """Every leader of every game: its levels."""
    names = [gym["name"] for gym in settings.GAMES[game]["gyms"]] + [elite_four_name(game)]
    levels = static.leader_levels(game)
    assert set(levels) == set(names)
    for level in levels.values():
        assert settings.LEVEL_MIN <= level["min"] <= level["max"] <= settings.LEVEL_MAX


@pytest.mark.parametrize("game", GAMES)
def test_locations_are_not_repeated(game):
    """The locations of each game: none repeated."""
    names = [name.lower() for name in static.locations(game)]
    assert names and len(names) == len(set(names))


# ---------- maps ----------
@pytest.mark.parametrize("game", GAMES)
def test_every_location_is_on_the_map(game):
    """Every location of each game: on its map, or named below it."""
    missing = set(find_places(game, static.locations(game))[1])
    if game in UNDERGROUND:
        missing = {name for name in missing if not name.startswith("Underground: ")}
    assert missing == NOT_ON_THE_MAP.get(game, set())


@pytest.mark.parametrize("game", [game for game in GAMES if "map_grey" in settings.GAMES[game]])
def test_grey_is_only_what_the_game_does_not_have(game):
    """The grey places of a map: only the ones the game doesn't have."""
    grey, maps = settings.GAMES[game]["map_grey"], settings.GAMES[game]["maps"]
    areas = {area for key in maps for area in static.region_maps()[key]["areas"]}
    assert set(grey["places"]) <= areas | set(maps)
    assert set(grey["only_in"]) <= set(settings.GAMES) - {game}
    used = {name for key, place, _ in find_places(game, static.locations(game))[0] for name in (key, place)}
    assert not used & set(grey["places"])


@pytest.mark.parametrize("key", MAPS)
def test_map_is_right(key):
    """Every map: its crop and areas inside the image."""
    region = static.region_maps()[key]
    left, top, right, bottom = region["crop"]
    with Image.open(static.map_image(region["image"])) as image:
        assert 0 <= left < right <= image.width and 0 <= top < bottom <= image.height
    for place, shapes in region["areas"].items():
        for shape in shapes:
            assert len(shape) == 4 or (len(shape) >= 6 and len(shape) % 2 == 0), place
            assert all(left <= x <= right for x in shape[::2]), place
            assert all(top <= y <= bottom for y in shape[1::2]), place
            if len(shape) == 4:
                assert shape[0] < shape[2] and shape[1] < shape[3], place
    assert set(region["inside"].values()) <= set(region["areas"])
    assert set(region.get("hints", {})) <= set(region["inside"]) | set(region["areas"])


def test_every_map_is_used():
    """Every map image: used by some game."""
    assert set(MAPS) == {key for game in settings.GAMES.values() for key in game["maps"]}


# ---------- the rest of the project ----------
def test_static_images_are_there():
    """Every image of app/static/images: there."""
    assert all(static.static_image(name) for name in settings.STATIC_IMAGES.values())


def _pyproject():
    with open(os.path.join(PROJECT, "pyproject.toml"), encoding="utf-8") as f:
        return f.read()


def test_every_mode_and_dev_command_is_a_script_and_a_module():
    """Every mode and dev command: a script of pyproject.toml and a module."""
    scripts = set(re.findall(r'^(\w+) = "app\.__main__:script"$', _pyproject(), re.M))
    assert scripts == {"soullocker", *cli.MODES, *cli.DEV_COMMANDS}
    assert set(cli.DEV_COMMAND_PACKAGES) == set(cli.DEV_COMMANDS)
    for folder, names in (("modes", cli.MODES), ("dev_commands", cli.DEV_COMMANDS)):
        assert all(os.path.exists(os.path.join(settings.APP, folder, name + ".py")) for name in names)


BEFORE_THE_PACKAGES = ["cli.py", "__main__.py", "core", "dev_commands/init.py", "dev_commands/install_dependencies.py",
                       "dev_commands/clean_project.py"]


@pytest.mark.parametrize("part", BEFORE_THE_PACKAGES)
def test_what_runs_before_the_packages_are_installed_uses_only_the_standard_library(part):
    """They run when Pillow and openpyxl may not be there yet: init installs them."""
    import ast
    import sys
    path = os.path.join(settings.APP, *part.split("/"))
    sources = [os.path.join(path, name) for name in os.listdir(path) if name.endswith(".py")] if os.path.isdir(path) \
        else [path]
    for source in sources:
        with open(source, encoding="utf-8") as f:
            tree = ast.parse(f.read())
        modules = {alias.name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import)
                   for alias in node.names}
        modules |= {node.module.split(".")[0] for node in ast.walk(tree)
                    if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module}
        assert modules <= set(sys.stdlib_module_names), (source, modules - set(sys.stdlib_module_names))


def test_packages_are_the_same_in_both_files():
    """The packages of config.json and pyproject.toml: the same."""
    text = _pyproject()
    for line, packages in (("dependencies", settings.REQUIRED_DEPENDENCIES),
                           ("optional", settings.OPTIONAL_DEPENDENCIES), ("docs", settings.DOCS_DEPENDENCIES)):
        listed = re.search(rf"^{line} = \[(.+)\]", text, re.M)[1]
        assert {re.match(r"[\w-]+", name)[0] for name in re.findall(r'"([^"]+)"', listed)} == set(packages)


def test_uv_version_is_in_the_range():
    """The uv version of config.json: inside pyproject.toml's range."""
    limits = re.search(r'required-version = ">=([\d.]+),<([\d.]+)"', _pyproject()).groups()
    low, version, high = (tuple(map(int, v.split("."))) for v in (limits[0], settings.UV_VERSION, limits[1]))
    assert low <= version < high


def test_the_git_hook_uses_the_ruff_range_of_pyproject():
    """.pre-commit-config.yaml installs Ruff on its own: its range is the one of the lint group of pyproject.toml."""
    with open(os.path.join(PROJECT, ".pre-commit-config.yaml"), encoding="utf-8") as f:
        hook = re.findall(r'"(ruff[<>=!~][^"]*)"', f.read())
    assert hook == re.findall(r'"(ruff[<>=!~][^"]*)"', _pyproject())
