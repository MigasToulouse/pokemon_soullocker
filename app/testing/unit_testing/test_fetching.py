"""What is downloaded, function by function: Pokémon, trainers, leaders, medals and the data files of the games.
The internet is the pretend one of the internet fixture."""
import json
import os

import pytest
from conftest import nuzlocke_files
from PIL import Image

from app.core import paths, settings
from app.downloads import leaders, medals, pokemon, static_data, trainers


@pytest.fixture
def run_folders():
    paths.use("Test")
    for folder in paths.FOLDERS:
        os.makedirs(folder)


def committed(path):
    with open(path, encoding="utf-8") as f:
        return {k: v for k, v in json.load(f).items() if not k.startswith("_")}


# ---------- Pokémon ----------
def test_download_all_pokemon_saves_their_sprites_and_numbers(internet, capsys):
    assert pokemon.download_all_pokemon(3) == ["pokemon-1", "pokemon-2", "pokemon-3"]
    assert sorted(os.listdir(settings.POKEMON_SPRITES)) == ["pokedex.json", "pokemon-1.png", "pokemon-2.png",
                                                             "pokemon-3.png"]
    with open(settings.POKEDEX, encoding="utf-8") as f:
        assert json.load(f) == {"pokemon-1": 1, "pokemon-2": 2, "pokemon-3": 3}
    assert "Pokémon sprites: 3/3 downloaded" in capsys.readouterr().out


def test_download_all_pokemon_keeps_the_ones_already_there(internet):
    pokemon.download_all_pokemon(2)
    before = len(internet)
    pokemon.download_all_pokemon(3)
    assert len(internet) - before == 2          # the Pokédex and the one new sprite


# ---------- trainers ----------
def test_download_trainers_saves_each_image_once(internet, run_folders, capsys):
    players = [{"name": "Ana", "gender": "girl", "image": "trainer_emerald_girl.png"},
               {"name": "Bea", "gender": "girl", "image": "trainer_emerald_girl.png"}]
    trainers.download_trainers("emerald", players, paths.TRAINER_SPRITES)
    assert os.listdir(paths.TRAINER_SPRITES) == ["trainer_emerald_girl.png"]
    assert "Trainer sprites: 1/1 downloaded" in capsys.readouterr().out
    assert [url for url in internet if url.endswith(".png")] == [settings.SHOWDOWN_TRAINER_URL.format("may-gen3")]


def test_report_sprites_names_each_trainer_once(capsys):
    trainers.report_sprites(["Tate", "Liza", "Tate"])
    assert capsys.readouterr().out == "No 3D render found, so a sprite is used for: Tate, Liza\n"
    trainers.report_sprites([])
    assert not capsys.readouterr().out


# ---------- leaders and medals ----------
def test_gym_entries_have_the_sprites_of_each_gym():
    entries = leaders.gym_entries("black")
    assert entries[0] == (1, "Cilan, Chili & Cress", ["Cilan", "Chili", "Cress"])
    assert entries[1][2] == [entries[1][1]]                     # one leader: its own name
    assert [number for number, _, _ in entries] == list(range(1, 9))


def test_elite_four_path_is_in_the_leaders_folder(run_folders):
    assert leaders.elite_four_path() == os.path.join(paths.LEADER_SPRITES, settings.ELITE_FOUR_SPRITE)


def test_download_group_gives_each_image_and_leaves_no_temporary_file(internet, run_folders):
    from app.core.progress import Progress
    progress, sprites = Progress("Gym leaders", 2), []
    dest = leaders.leader_path(7, "Tate & Liza")
    images = leaders._download_group("emerald", ["Tate", "Liza"], dest, "gym 7", progress, sprites)
    assert list(images) == ["Tate", "Liza"] and all(isinstance(im, Image.Image) for im in images.values())
    assert progress.ok == 2 and not sprites and not os.listdir(paths.LEADER_SPRITES)


def test_download_leaders_gives_them_in_the_order_they_are_fought(internet, run_folders):
    fought = leaders.download_leaders("crystal")
    names = [leader["name"] for leader in fought]
    johto = [gym["name"] for gym in settings.GAMES["crystal"]["gyms"]]
    assert names == johto[:8] + ["Elite Four"] + johto[8:]          # the Elite Four comes before Kanto
    elite = fought[8]
    assert elite["number"] is None and elite["members"] == settings.GAMES["crystal"]["elite_four"]
    assert all(os.path.exists(os.path.join(paths.LEADER_SPRITES, leader["image"])) for leader in fought)


def test_download_medals_saves_one_per_gym(internet, run_folders, capsys):
    medals.download_medals("emerald")
    assert len(os.listdir(paths.MEDAL_SPRITES)) == 8
    assert "Medals: 8/8 downloaded" in capsys.readouterr().out


# ---------- the data files of the games ----------
@pytest.mark.parametrize("name, trainer, same", [
    ("Hala", "Island Kahuna Hala", True), ("Erika", "Erica", True), ("Cilan", "Chili, Cress or Cilan", True),
    ("Tate & Liza", "Tate and Liza", True), ("Brock", "Misty", False), ("", "Brock", False)])
def test_same_trainer_accepts_the_ways_the_files_write_names(name, trainer, same):
    assert static_data._same_trainer(name, trainer) is same


def test_game_levels_are_the_lowest_and_highest_of_each_leader():
    leagues, _ = nuzlocke_files()
    levels = static_data.game_levels("emerald", leagues[settings.GAMES["emerald"]["league_file"]])
    assert levels == committed(settings.LEADERS_LEVELS)["emerald"]


def test_dump_keeps_the_letters():
    assert static_data._dump("Pokémon") == '"Pokémon"'


def test_write_makes_the_whole_file_at_once(tmp_path, capsys):
    path = tmp_path / "data" / "levels.json"
    static_data._write(str(path), "What this is", ['  "red": {}'])
    assert json.loads(path.read_text(encoding="utf-8")) == {"_comment": "What this is", "red": {}}
    assert not (tmp_path / "data" / "levels.json.tmp").exists() and "Created" in capsys.readouterr().out


def test_fetch_downloads_a_shared_file_once(internet):
    leagues, _ = nuzlocke_files()
    for name, text in leagues.items():
        internet.answers[settings.LEAGUES_URL.format(name)] = text.encode()
    texts = static_data._fetch(settings.LEAGUES_URL, "league_file")
    assert set(texts) == set(settings.GAMES)
    assert texts["red"] == texts["blue"] and len(internet) == len(leagues)


@pytest.mark.parametrize("create, url, files, path", [
    (static_data.create_levels, settings.LEAGUES_URL, 0, "LEADERS_LEVELS"),
    (static_data.create_locations, settings.ROUTES_URL, 1, "LOCATION_ENCOUNTERS")], ids=["levels", "locations"])
def test_create_makes_the_file_of_every_game(internet, monkeypatch, tmp_path, create, url, files, path):
    for name, text in nuzlocke_files()[files].items():
        internet.answers[url.format(name)] = text.encode()
    monkeypatch.setattr(static_data, path, str(tmp_path / "made.json"))
    create()
    assert committed(str(tmp_path / "made.json")) == committed(getattr(settings, path))


def test_restore_missing_leaves_the_files_that_are_there(internet):
    static_data.restore_missing()
    assert not internet


# ---------- the gender mark ----------
@pytest.fixture
def sprites_folder():
    """As init_run leaves it."""
    os.makedirs(settings.POKEMON_SPRITES)


def not_found(url):
    from urllib.error import HTTPError
    return HTTPError(url, 404, "Not Found", None, None)


def test_a_female_with_a_form_of_its_own_gets_that_form(internet, sprites_folder):
    """Meowstic-f: PokeAPI has meowstic-female, with its own number."""
    internet.answers["/pokemon/meowstic-female"] = b'{"id": 10025}'
    assert pokemon.pokemon_id("Meowstic-f") == 10025


def test_a_female_without_a_form_gets_the_female_image_of_the_species(internet, sprites_folder, tmp_path):
    """Pikachu-f: no pikachu-female on PokeAPI, so the species, and its female image first."""
    internet.answers["/pokemon/pikachu-female"] = not_found("pikachu-female")
    internet.answers["/pokemon/pikachu"] = b'{"id": 25}'
    pid = pokemon.pokemon_id("Pikachu-f")
    assert pid == 25 and pokemon.is_female("Pikachu-f")
    pokemon.download_pokemon_sprite(pid, str(tmp_path / "pikachu-f.png"), female=True)
    assert internet[-1].endswith("/other/home/female/25.png")


def test_a_female_that_looks_like_the_male_gets_the_normal_image(internet, tmp_path):
    """Onix-f: PokeAPI has no female image of Onix, so the next source is the normal one."""
    internet.answers["/female/"] = not_found("female")
    pokemon.download_pokemon_sprite(95, str(tmp_path / "onix-f.png"), female=True)
    assert [url.split("/pokemon/")[-1] for url in internet] == ["other/home/female/95.png", "female/95.png",
                                                               "other/home/95.png"]


def test_a_male_is_the_species(internet, sprites_folder):
    """Pyroar-m: /pokemon/ only knows pyroar-male, but the species pyroar has the same number."""
    internet.answers["/pokemon/pyroar"] = not_found("pyroar")
    internet.answers["/pokemon-species/pyroar"] = b'{"id": 668}'
    assert pokemon.pokemon_id("Pyroar-m") == 668
    assert not pokemon.is_female("Pyroar-m")


def test_the_two_nidoran_are_species_and_not_genders(internet, sprites_folder):
    internet.answers["/pokemon/nidoran-f"] = b'{"id": 29}'
    internet.answers["/pokemon/nidoran-m"] = b'{"id": 32}'
    assert (pokemon.pokemon_id("Nidoran♀"), pokemon.pokemon_id("Nidoran-m")) == (29, 32)
    assert not pokemon.is_female("Nidoran♀")


def test_a_name_unknown_as_pokemon_and_as_species_is_reported(internet, sprites_folder):
    internet.answers["/pokemon"] = not_found("pokemon")
    with pytest.raises(RuntimeError, match="not found on PokeAPI as 'missingno-f'"):
        pokemon.pokemon_id("Missingno-f")


def test_a_shiny_female_is_drawn_with_its_shiny_female_image(draw, internet):
    internet.answers["/pokemon/pikachu-female"] = not_found("pikachu-female")
    draw([("Pikachu-f*", "Volt", "Zubat", "Route 1")])
    assert any(url.endswith("/other/home/shiny/female/1.png") for url in internet)     # 1: the pretend PokeAPI's
    assert os.path.exists(pokemon.sprite_path("Pikachu-f", shiny=True))


# ---------- the regional mark ----------
def test_a_regional_mark_gets_the_form_of_that_region(internet, sprites_folder):
    """Meowth-g: PokeAPI has meowth-galar, with its own number."""
    internet.answers["/pokemon/meowth-galar"] = b'{"id": 10161}'
    assert pokemon.pokemon_id("Meowth-g") == 10161
    assert any(url.endswith("/pokemon/meowth-galar") for url in internet)


@pytest.mark.parametrize("name, form", [("Diglett-A", "diglett-alola"), ("Growlithe-h", "growlithe-hisui"),
                                        ("Wooper-P", "wooper-paldea")])
def test_every_region_has_its_mark_in_capitals_or_not(internet, sprites_folder, name, form):
    pokemon.pokemon_id(name)
    assert any(url.endswith(f"/pokemon/{form}") for url in internet)


def test_a_regional_form_with_a_longer_name_is_found_among_the_forms_of_the_species(internet, sprites_folder):
    """Tauros-p: PokeAPI has no tauros-paldea, only its three breeds; the first one is taken."""
    internet.answers["/pokemon/tauros-paldea"] = not_found("tauros-paldea")
    internet.answers["/pokemon-species/tauros"] = json.dumps({"varieties": [
        {"pokemon": {"name": "tauros", "url": "https://pokeapi.co/api/v2/pokemon/128/"}},
        {"pokemon": {"name": "tauros-paldea-combat-breed", "url": "https://pokeapi.co/api/v2/pokemon/10250/"}},
        {"pokemon": {"name": "tauros-paldea-blaze-breed", "url": "https://pokeapi.co/api/v2/pokemon/10251/"}},
    ]}).encode()
    assert pokemon.pokemon_id("Tauros-p") == 10250


def test_a_species_without_that_regional_form_is_reported(internet, sprites_folder):
    internet.answers["/pokemon/onix-galar"] = not_found("onix-galar")
    internet.answers["/pokemon-species/onix"] = json.dumps({"varieties": [
        {"pokemon": {"name": "onix", "url": "https://pokeapi.co/api/v2/pokemon/95/"}}]}).encode()
    with pytest.raises(RuntimeError, match="not found on PokeAPI as 'onix-g' .*onix has no Galar form"):
        pokemon.pokemon_id("Onix-g")


def test_a_regional_female_gets_the_regional_form_and_its_female_image(draw, internet):
    """Meowth-g-f: the region's form, with the female image tried first, and the shiny one if it's shiny."""
    internet.answers["/pokemon/meowth-galar"] = b'{"id": 10161}'
    draw([("Meowth-g-f*", "Coin", "Zubat", "Route 1")])
    assert any(url.endswith("/other/home/shiny/female/10161.png") for url in internet)
    assert os.path.exists(pokemon.sprite_path("Meowth-g-f", shiny=True))


def test_the_full_name_of_a_form_still_works(internet, sprites_folder):
    """Diglett-Alola, as PokeAPI writes it, isn't a regional mark: it's looked up as it is."""
    internet.answers["/pokemon/diglett-alola"] = b'{"id": 10105}'
    assert pokemon.pokemon_id("Diglett-Alola") == 10105


# ---------- evolution lines (soul overdrive clause) ----------
def chain(number):
    return json.dumps({"evolution_chain": {"url": f"https://pokeapi.co/api/v2/evolution-chain/{number}/"}}).encode()


def test_same_line_compares_the_evolution_chains_once(internet):
    internet.answers.update({"species/mudkip": chain(3), "species/marshtomp": chain(3), "species/onix": chain(41)})
    assert pokemon.same_line("Mudkip*", "Marshtomp-f") is True and pokemon.same_line("Onix", "Mudkip") is False
    asked = len(internet)
    assert pokemon.same_line("Marshtomp", "Onix") is False and len(internet) == asked       # kept in evolutions.json
    with open(settings.EVOLUTIONS, encoding="utf-8") as f:
        assert json.load(f) == {"mudkip": 3, "marshtomp": 3, "onix": 41}


def test_same_species_and_regional_forms_need_no_internet(internet):
    assert pokemon.same_line("Pidgey", "pidgey*") is True and pokemon.same_line("Meowth-g", "Meowth") is False
    assert pokemon.same_line("Meowth-g", "Meowth-G-f") is True and not internet


def test_a_form_is_looked_up_by_its_species(internet):
    internet.answers.update({"species/rotom-wash": OSError("not a species"), "species/rotom": chain(200),
                             "pokemon/rotom-wash": b'{"species": {"name": "rotom"}}'})
    assert pokemon.same_line("Rotom-wash", "Rotom") is True       # same line: the form is the species'


def test_same_line_without_internet_is_unknown(internet):
    internet.answers["pokemon-species/"] = OSError("no internet")
    internet.answers["pokemon/"] = OSError("no internet")
    assert pokemon.same_line("Mudkip", "Marshtomp") is None
