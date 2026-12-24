"""Getting the program ready and starting it, as the player does: the launchers on a new computer, the dev commands
init, install_dependencies and build_docsite, the names of uv run and a double click. The programs they start (Python,
uv, PowerShell, MkDocs) are the pretend ones of the computer fixture."""
import builtins
import os
import runpy
import sys

import pytest
from conftest import fill

import app.__main__ as program
from app import cli
from app.core import environment, paths, settings


@pytest.fixture
def in_venv(monkeypatch):
    """Running in the Python of .venv, as the program does after starting itself again there."""
    monkeypatch.setattr(environment, "inside", lambda: True)


def started_in_venv(computer):
    """The modes and dev commands the program started in .venv, with their words."""
    return [command[3:] for command in computer.started if command[:3] == [environment.PYTHON, "-m", "app"]]


def arguments(monkeypatch, *words):
    monkeypatch.setattr(sys, "argv", ["app", *words])


# ---------- the launchers ----------
def test_a_new_computer_is_made_ready_and_starts_a_run(computer, monkeypatch, capsys):
    """The launcher on a new computer: init, then init_run."""
    arguments(monkeypatch, "--launcher")
    assert cli.main() == 0
    assert os.path.exists(environment.PYTHON)
    assert started_in_venv(computer) == [["init"], ["init_run"]]
    assert "There's no run yet: starting init_run." in capsys.readouterr().out


def test_a_ready_computer_with_a_run_goes_to_the_menu(computer, monkeypatch, answers, new_run):
    """The launcher with .venv ready and a run: the menu."""
    new_run()
    computer.make_venv(settings.REQUIRED_DEPENDENCIES)
    arguments(monkeypatch, "--launcher")
    left = answers("box")
    assert cli.main() == 0
    assert not left and started_in_venv(computer) == [["box"]]


def test_the_launcher_stops_if_init_fails(computer, monkeypatch):
    """The launcher when init fails: it stops there."""
    computer.program = 1                # init couldn't install the packages
    arguments(monkeypatch, "--launcher")
    assert cli.main() == 1
    assert started_in_venv(computer) == [["init"]]


def test_a_mode_runs_again_in_venv_with_its_words(computer, monkeypatch):
    """A mode started with another Python: run again in .venv with its arguments."""
    computer.make_venv(settings.REQUIRED_DEPENDENCIES)
    arguments(monkeypatch, "switch_run", "Radical", "Red", "--debug")
    assert cli.main() == 0
    assert started_in_venv(computer) == [["switch_run", "radical", "red", "--debug"]]


def test_ctrl_c_while_a_mode_runs_waits_for_it_to_end(computer, monkeypatch):
    """Ctrl+C while the mode runs in .venv: it waits for it to end."""
    computer.make_venv(settings.REQUIRED_DEPENDENCIES)
    computer.interrupted, computer.program = True, 1        # it says it's cancelled and ends with 1
    arguments(monkeypatch, "box")
    assert cli.main() == 1


def test_the_program_knows_when_it_runs_in_venv(monkeypatch):
    """Started with the Python of .venv: it isn't run again."""
    assert not environment.inside()         # the tests run in another Python
    monkeypatch.setattr(sys, "prefix", environment.VENV)
    assert environment.inside()


# ---------- the dev commands ----------
def test_init_installs_the_required_packages_and_only_offers_the_rest(computer, monkeypatch, answers, in_venv,
                                                                      capsys):
    """init: the required packages are installed, the optional ones asked."""
    computer.make_venv()
    computer.add_powershell("powershell", policy="RemoteSigned")
    arguments(monkeypatch, "init")
    left = answers("no", "no", "no")        # optional packages, docs, terminal
    assert cli.main() == 0
    assert not left
    assert computer.packages == set(settings.REQUIRED_DEPENDENCIES)
    assert not os.path.exists(computer.powershells["powershell"]["profile"])
    assert "The program is ready. Use init_run to set up a run." in capsys.readouterr().out


def test_init_from_another_python_creates_venv_first(computer, monkeypatch):
    """init with the system's Python: .venv is created first."""
    arguments(monkeypatch, "init")
    assert cli.main() == 0
    assert os.path.exists(environment.PYTHON) and started_in_venv(computer) == [["init"]]


def test_init_again_only_says_what_is_ready(computer, monkeypatch, answers, in_venv, capsys):
    """init on a ready computer: it says so and installs nothing."""
    computer.make_venv(set(settings.REQUIRED_DEPENDENCIES) | set(settings.OPTIONAL_DEPENDENCIES)
                       | set(settings.DOCS_DEPENDENCIES))
    environment.create()
    arguments(monkeypatch, "init")
    left = answers()                        # nothing to ask: no PowerShell either
    assert cli.main() == 0
    out = capsys.readouterr().out
    assert not left and "Python environment (.venv): ready" in out and out.count(": ready") >= 3
    assert not [command for command in computer.started if "sync" in command]


def test_install_dependencies_adds_the_optional_ones_if_wanted(computer, monkeypatch, answers, in_venv):
    """install_dependencies with a yes: the optional packages are installed."""
    computer.make_venv(settings.REQUIRED_DEPENDENCIES)
    arguments(monkeypatch, "install_dependencies")
    answers("yes", "no")
    assert cli.main() == 0
    syncs = [command for command in computer.started if "sync" in command]
    assert syncs == [[computer.uv_path, "sync", "--frozen", "--inexact", "--group", "optional"]]
    assert set(settings.OPTIONAL_DEPENDENCIES) <= computer.packages
    assert not set(settings.DOCS_DEPENDENCIES) <= computer.packages


def test_build_docsite_makes_the_website(computer, monkeypatch, in_venv, capsys):
    """build_docsite: MkDocs makes the website."""
    computer.make_venv(set(settings.REQUIRED_DEPENDENCIES) | set(settings.DOCS_DEPENDENCIES))
    os.makedirs(settings.DOC_SITE)
    open(os.path.join(settings.DOC_SITE, "mkdocs.yml"), "w").close()
    arguments(monkeypatch, "build_docsite")
    assert cli.main() == 0
    assert os.path.exists(os.path.join(settings.DOC_SITE, "site", "index.html"))
    assert "Done. Open documentation.html to read it." in capsys.readouterr().out


def test_init_run_mentions_the_optional_package(computer, monkeypatch, in_venv, internet, answers, capsys):
    """init_run without the optional package: it mentions what it would improve."""
    computer.make_venv(settings.REQUIRED_DEPENDENCIES)
    arguments(monkeypatch, "init_run")
    answers("Emerald", "", "1", "", "", "", "b", "Ana", "g", "Beto")
    assert cli.main() == 0
    assert paths.runs() and "the optional package" in capsys.readouterr().out


def test_a_mode_says_which_run_it_uses_when_there_are_several(computer, monkeypatch, in_venv, new_run, answers,
                                                              capsys):
    """A mode with several runs and one chosen: it names the one it uses."""
    computer.make_venv(settings.REQUIRED_DEPENDENCIES)
    new_run("Red")
    new_run("Emerald")
    fill()
    arguments(monkeypatch, "box")
    answers("")
    assert cli.main() == 0
    assert "Active run: Emerald (use switch_run to change it)" in capsys.readouterr().out


# ---------- uv run and the names of the modes ----------
@pytest.mark.parametrize("name, words", [("box", ["box"]), ("soullocker", [])])
def test_the_names_of_uv_run(computer, monkeypatch, answers, name, words):
    """The scripts of uv run (soullocker, box...): each starts its mode."""
    computer.make_venv(settings.REQUIRED_DEPENDENCIES)
    monkeypatch.setattr(sys, "argv", [os.path.join(environment.VENV, "Scripts", name + ".exe")])
    answers("box")                          # soullocker asks for one
    assert program.script() == 0
    assert started_in_venv(computer) == [["box"]]
    assert sys.argv[1:] == words


def test_dev_commands_only_run_through_uv(computer, monkeypatch, capsys):
    """A dev command started outside uv run: refused."""
    computer.make_venv(settings.REQUIRED_DEPENDENCIES)
    monkeypatch.delenv("UV", raising=False)
    monkeypatch.setattr(sys, "argv", ["init"])
    assert program.script() == 1
    assert "Use: soullocker init" in capsys.readouterr().out
    monkeypatch.setenv("UV", "uv")          # uv run sets it
    assert program.script() == 0 and started_in_venv(computer) == [["init"]]


# ---------- a double click ----------
@pytest.fixture
def as_a_program(monkeypatch):
    """Runs app/__main__.py as Python does with "python -m app", not as the module these tests imported."""
    def start():
        monkeypatch.delitem(sys.modules, "app.__main__", raising=False)
        runpy.run_module("app", run_name="__main__")
    return start


def test_a_double_click_asks_for_a_mode_and_waits_before_closing(computer, monkeypatch, answers, as_a_program):
    """Started without a mode: the menu, and a pause before closing."""
    computer.make_venv(settings.REQUIRED_DEPENDENCIES)
    arguments(monkeypatch)
    left = answers("box", "")               # the mode, then Enter to close
    with pytest.raises(SystemExit) as end:
        as_a_program()
    assert end.value.code == 0 and not left


def test_closing_the_window_while_it_waits_is_not_an_error(computer, monkeypatch, answers, as_a_program):
    """The window closed during that pause: no error."""
    computer.make_venv(settings.REQUIRED_DEPENDENCIES)
    arguments(monkeypatch)
    answers("box")
    original = builtins.input

    def closed(question=""):
        if "Press Enter" in question:
            raise EOFError
        return original(question)

    monkeypatch.setattr("builtins.input", closed)
    with pytest.raises(SystemExit) as end:
        as_a_program()
    assert end.value.code == 0


def test_an_old_python_is_told_what_to_do(monkeypatch, as_a_program):
    """Python older than 3.8: it says which version is needed."""
    monkeypatch.setattr(sys, "version_info", (3, 7, 9))
    with pytest.raises(SystemExit, match="Python 3.8 or newer is needed"):
        as_a_program()


# ---------- runs made in other ways ----------
def test_end_run_of_a_run_copied_without_its_choice(new_run, answers):
    """end_run of a run copied in without .active_run: it's found and removed."""
    new_run()
    os.remove(settings.ACTIVE_RUN)          # copied from another computer: only the folder of the run
    answers("no", "no", "end_run")
    from app.modes import end_run
    end_run.run()
    assert not paths.runs()


def test_end_run_without_a_run_can_still_delete_the_pokemon(new_run, answers, capsys):
    """end_run without a run: it offers to delete shared_sprites."""
    new_run()
    answers("no", "no", "end_run")
    from app.modes import end_run
    end_run.run()
    assert os.path.isdir(settings.SHARED_SPRITES)
    answers("yes")
    end_run.run()
    assert not os.path.exists(settings.SHARED_SPRITES)
    assert "There's no run to end." in capsys.readouterr().out


def test_switch_run_with_only_one_run_changes_nothing(new_run, capsys):
    """switch_run with only one run: it says it's already active."""
    new_run()
    from app.modes import switch_run
    switch_run.run()
    assert "There's only one" in capsys.readouterr().out


# ---------- games with something different ----------
def test_a_gym_of_several_leaders_is_one_image(new_run):
    """A gym of several leaders (Tate & Liza): one image with both."""
    new_run("Black")
    from PIL import Image

    from app.downloads.leaders import leader_path
    with Image.open(leader_path(1, settings.GAMES["black"]["gyms"][0]["name"])) as image:
        assert image.width > 2 * image.height       # the three side by side


def test_without_a_3d_render_the_sprite_is_used(new_run, internet, capsys):
    """A game with 3D renders whose render is missing: the sprite is used."""
    internet.answers[settings.TRAINER_RENDER_URL.split("{")[0]] = OSError("HTTP Error 404: Not Found")
    new_run("Omega Ruby")
    out = capsys.readouterr().out
    assert "No 3D render found, so a sprite is used for:" in out
    assert "Brendan, May" in out and "Tate, Liza" in out and "Roxanne" in out
    assert len(os.listdir(paths.TRAINER_SPRITES)) == 2 and len(os.listdir(paths.LEADER_SPRITES)) == 9


def test_the_data_files_are_made_again_the_same(internet, monkeypatch, tmp_path):
    """If app/static/data loses leaders_levels.json or location_encounters.json, init_run makes them again from the
    Nuzlocke Tracker files: they must be the same as the ones that come with the program."""
    import json

    from conftest import nuzlocke_files

    from app.downloads import static_data
    leagues, routes = nuzlocke_files()
    for files, url in ((leagues, settings.LEAGUES_URL), (routes, settings.ROUTES_URL)):
        for name, text in files.items():
            internet.answers[url.format(name)] = text.encode()
    for name in ("LEADERS_LEVELS", "LOCATION_ENCOUNTERS"):
        monkeypatch.setattr(static_data, name, str(tmp_path / f"{name.lower()}.json"))
    static_data.restore_missing()
    for name, real in (("LEADERS_LEVELS", settings.LEADERS_LEVELS), ("LOCATION_ENCOUNTERS",
                                                                     settings.LOCATION_ENCOUNTERS)):
        with open(getattr(static_data, name), encoding="utf-8") as made, open(real, encoding="utf-8") as kept:
            assert json.load(made) == json.load(kept)
