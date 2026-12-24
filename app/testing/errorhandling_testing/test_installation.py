"""What goes wrong when the program gets the computer ready: a Python that can't make .venv, a .venv whose Python was
removed, a uv of another version, no internet, an interrupted installation, the website that can't be built.
The program stops saying what to do, or finds another way. Programs are the pretend ones of the computer fixture."""
import os
import sys

import pytest

from app import cli
from app.core import dependencies, environment, settings


def syncs(computer):
    return [command for command in computer.started if "sync" in command]


def test_a_python_without_venv_says_what_to_install(computer):
    """A Python without the venv module: it says what to install."""
    computer.uv, computer.makes_venvs = None, False         # Ubuntu without python3-venv, and no uv
    with pytest.raises(SystemExit, match="sudo apt install python3-venv"):
        environment.create()
    assert not os.path.exists(environment.VENV)            # what was half made is removed


def test_a_venv_whose_python_was_removed_is_not_ready(computer, monkeypatch):
    """.venv whose Python was removed: it isn't used, and init is needed."""
    computer.make_venv(settings.REQUIRED_DEPENDENCIES)
    os.remove(environment.PYTHON)                           # e.g. that version of Python was uninstalled
    assert not environment.ready()
    monkeypatch.setattr(sys, "argv", ["app", "box"])
    with pytest.raises(SystemExit, match="Type soullocker init first"):
        cli.main()


def test_init_makes_a_broken_venv_again(computer):
    """init with a broken .venv: it's made again."""
    computer.make_venv(settings.REQUIRED_DEPENDENCIES)
    os.remove(environment.PYTHON)
    environment.create()
    assert os.path.exists(environment.PYTHON)


def test_a_uv_of_another_version_is_not_used(computer, answers):
    """The computer's uv has a version outside the range: the program's own copy is used."""
    computer.uv = "other version"                          # required-version in pyproject.toml doesn't accept it
    computer.make_venv()
    answers("no", "no")                                     # the optional packages
    dependencies.install()
    assert [environment.PYTHON, "-m", "ensurepip"] in computer.started    # uv made .venv without pip
    assert computer.own_uv == settings.UV_VERSION
    assert syncs(computer) and all(command[0] == environment.OWN_UV for command in syncs(computer))
    assert set(settings.REQUIRED_DEPENDENCIES) <= computer.packages


def test_the_own_uv_is_installed_only_once(computer, answers):
    """init twice: the program's own uv is installed once."""
    computer.uv = None
    computer.make_venv()
    answers("no", "no", "no", "no")
    dependencies.install()
    computer.packages.clear()
    dependencies.install()
    installs = [command for command in computer.started if command[1:4] == ["-m", "pip", "install"]]
    assert len(installs) == 1 and len(syncs(computer)) == 2


@pytest.mark.parametrize("uv", ["accepted", None], ids=["system uv", "no uv"])
def test_without_internet_nothing_is_installed_and_it_says_so(computer, uv, capsys):
    """init without internet: nothing is installed, and it says so."""
    computer.uv, computer.online = uv, False
    computer.make_venv()
    with pytest.raises(SystemExit, match="your internet connection"):
        dependencies.install()
    assert not computer.packages


def test_a_package_that_still_cannot_be_used_is_named(computer):
    """A package installed but not importable: it's named."""
    computer.make_venv()
    computer.unusable = {"openpyxl"}                        # its files were left half installed
    with pytest.raises(SystemExit, match="couldn't install openpyxl"):
        dependencies.install()


def test_a_mode_without_its_packages_points_to_install_dependencies(computer, monkeypatch):
    """A mode with a required package missing: it points to install_dependencies."""
    computer.make_venv({"pillow"})
    monkeypatch.setattr(environment, "inside", lambda: True)
    monkeypatch.setattr(sys, "argv", ["app", "box"])
    with pytest.raises(SystemExit, match="Type soullocker install_dependencies first"):
        cli.main()


def test_build_docsite_without_the_documentation_folder(computer, monkeypatch):
    """build_docsite with the documentation folder missing: it stops and says so."""
    from app.dev_commands import build_docsite
    with pytest.raises(SystemExit, match="restore it from the repository"):
        build_docsite.run()


def test_a_website_that_cannot_be_built(computer):
    """MkDocs fails: build_docsite says it and shows MkDocs' message."""
    from app.dev_commands import build_docsite
    computer.make_venv(settings.DOCS_DEPENDENCIES)
    computer.mkdocs_works = False                           # e.g. a page that isn't in the nav (--strict)
    os.makedirs(settings.DOC_SITE)
    open(os.path.join(settings.DOC_SITE, "mkdocs.yml"), "w").close()
    with pytest.raises(SystemExit, match="couldn't build the website"):
        build_docsite.run()
