"""The program only changes its own files: the runs, the shared sprites, the history, .active_run and the log. Never
the program itself, .venv, .git, the settings of agents such as .claude, other folders of the computer or another run.
`watch` records every file it writes, creates, renames or deletes while each test runs."""
import os

import pytest
from conftest import COPY, fill, inside, library_temporary

from app.core import paths, settings
from app.modes import box, encounters, gym, reset, switch_run

ALLOWED = [settings.SHARED_SPRITES, settings.HISTORY, settings.ACTIVE_RUN, settings.LOG_FILE]


def outside_its_files(seen):
    """What was written outside the files the program may change."""
    def allowed(path):
        if any(inside(path, folder) for folder in ALLOWED):
            return True
        relative = os.path.relpath(os.path.realpath(path), COPY)
        top = relative.split(os.sep)[0]
        return not relative.startswith("..") and top.endswith("_run_generated")

    return [path for kind, path in seen if kind == "write" and not allowed(path) and not library_temporary(path)]


def test_a_whole_run_only_changes_its_own_files(new_run, answers, watch):
    with watch() as seen:
        new_run()
        fill()
        answers("")
        box.run()
        answers("", "Onyx, Bird")
        gym.run()
        encounters.run()
        new_run("Red")
        switch_run.run("emerald")
        answers("", "", "yes", "reset")
        reset.run()
    assert seen and not outside_its_files(seen)
    assert not [what for kind, what in seen if kind in ("program", "internet")]


def test_the_program_itself_is_never_changed(new_run, answers, watch):
    with watch() as seen:
        new_run()
        fill()
        answers("")
        box.run()
    assert not [path for kind, path in seen if kind == "write" and inside(path, settings.APP)]


def test_reset_only_deletes_the_active_run(new_run, answers, watch):
    new_run("Red")
    new_run("Emerald")
    with watch() as seen:
        answers("no", "no", "reset")
        reset.run()
    deleted = [path for kind, path in seen if kind == "write" and not library_temporary(path)]
    assert deleted and all(inside(path, paths.new_run("Emerald")) or path == settings.ACTIVE_RUN for path in deleted)
    assert os.path.isdir(paths.new_run("Red"))


UNPROTECTED = pytest.mark.xfail(strict=True, reason="Finding: reset would delete .venv, .git or .claude if config.json "
                                                   "were edited to make them the folder of the run")


@pytest.mark.parametrize("folder", [
    pytest.param(settings.ROOT, id="project"), pytest.param(settings.APP, id="app"),
    pytest.param(os.path.join(settings.APP, "core"), id="inside app"),
    pytest.param(os.path.dirname(settings.ROOT), id="outside"), pytest.param(settings.HISTORY, id="history"),
    pytest.param(os.path.expanduser("~"), id="home"), pytest.param(os.path.abspath(os.sep), id="whole disk"),
    *[pytest.param(os.path.join(settings.ROOT, name), id=name, marks=UNPROTECTED)
      for name in (".venv", ".git", ".claude")]])
def test_reset_never_removes_the_program_or_anything_outside(folder):
    with pytest.raises(SystemExit, match="isn't a safe folder"):
        reset.check_folder(folder)


@pytest.mark.parametrize("target", ["project", "app", "outside"])
def test_reset_refuses_if_the_paths_were_changed(new_run, answers, monkeypatch, watch, target):
    """As if somebody edited config.json so that the run is another folder."""
    new_run()
    folder = {"project": settings.ROOT, "app": settings.APP, "outside": os.path.dirname(settings.ROOT)}[target]
    monkeypatch.setattr(paths, "RUN", folder)
    with watch() as seen, pytest.raises(SystemExit, match="isn't a safe folder"):
        reset.run()
    assert not seen


def test_the_active_run_is_always_a_run_of_the_project(new_run):
    new_run()
    new_run("Red")
    for written in ("..", "../..", "app", os.path.dirname(settings.ROOT), "C:\\Windows", ".venv"):
        with open(settings.ACTIVE_RUN, "w", encoding="utf-8") as f:
            f.write(written)
        assert paths.active_run() is None


@pytest.mark.parametrize("typed", ["..", "../app", "..\\..", "/", "C:\\", ".venv", "app"])
def test_switch_run_only_goes_to_runs(new_run, typed):
    new_run()
    new_run("Red")
    with pytest.raises(SystemExit, match="Nothing was changed"):
        switch_run.run(typed)
