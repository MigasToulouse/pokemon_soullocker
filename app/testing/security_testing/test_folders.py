"""The program only changes its own files: the runs, the shared sprites, the history, .active_run and the log. Never
the program itself, .venv, .git, the settings of agents such as .claude, other folders of the computer or another run.
`watch` records every file it writes, creates, renames or deletes while each test runs."""
import os

import pytest
from conftest import COPY, fill, inside, library_temporary

from app.core import paths, settings
from app.modes import box, encounters, end_run, gym_finish, gym_start, switch_run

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
    """A whole run: only files of the run, shared_sprites and the log change."""
    with watch() as seen:
        new_run()
        fill()
        answers("")
        box.run()
        answers("", "Onyx, Bird")
        gym_start.run()
        answers("Bird")
        gym_finish.run()
        encounters.run()
        new_run("Red")
        switch_run.run("emerald")
        answers("", "", "yes", "end_run")
        end_run.run()
    assert seen and not outside_its_files(seen)
    assert not [what for kind, what in seen if kind in ("program", "internet")]


def test_the_program_itself_is_never_changed(new_run, answers, watch):
    """A whole run: nothing in app/ changes."""
    with watch() as seen:
        new_run()
        fill()
        answers("")
        box.run()
    assert not [path for kind, path in seen if kind == "write" and inside(path, settings.APP)]


def test_end_run_only_deletes_the_active_run(new_run, answers, watch):
    """end_run with two runs: the other one is untouched."""
    new_run("Red")
    new_run("Emerald")
    with watch() as seen:
        answers("no", "no", "end_run")
        end_run.run()
    deleted = [path for kind, path in seen if kind == "write" and not library_temporary(path)]
    assert deleted and all(inside(path, paths.new_run("Emerald")) or path == settings.ACTIVE_RUN for path in deleted)
    assert os.path.isdir(paths.new_run("Red"))


@pytest.mark.parametrize("folder", [
    pytest.param(settings.ROOT, id="project"), pytest.param(settings.APP, id="app"),
    pytest.param(os.path.join(settings.APP, "core"), id="inside app"),
    pytest.param(os.path.dirname(settings.ROOT), id="outside"), pytest.param(settings.HISTORY, id="history"),
    pytest.param(os.path.expanduser("~"), id="home"), pytest.param(os.path.abspath(os.sep), id="whole disk"),
    *[pytest.param(os.path.join(settings.ROOT, name), id=name)
      for name in (".venv", ".git", ".claude")],
    pytest.param(os.path.join(settings.ROOT, ".git", "objects"), id="inside .git")])
def test_end_run_never_removes_the_program_or_anything_outside(folder):
    """end_run pointed at the program or outside the project: refused."""
    with pytest.raises(SystemExit, match="isn't a safe folder"):
        end_run.check_folder(folder)


@pytest.mark.parametrize("target", ["project", "app", "outside"])
def test_end_run_refuses_if_the_paths_were_changed(new_run, answers, monkeypatch, watch, target):
    """As if somebody edited config.json so that the run is another folder."""
    new_run()
    folder = {"project": settings.ROOT, "app": settings.APP, "outside": os.path.dirname(settings.ROOT)}[target]
    monkeypatch.setattr(paths, "RUN", folder)
    with watch() as seen, pytest.raises(SystemExit, match="isn't a safe folder"):
        end_run.run()
    assert not seen


def test_the_active_run_is_always_a_run_of_the_project(new_run):
    """.active_run naming a folder outside: ignored."""
    new_run()
    new_run("Red")
    for written in ("..", "../..", "app", os.path.dirname(settings.ROOT), "C:\\Windows", ".venv"):
        with open(settings.ACTIVE_RUN, "w", encoding="utf-8") as f:
            f.write(written)
        assert paths.active_run() is None


@pytest.mark.parametrize("typed", ["..", "../app", "..\\..", "/", "C:\\", ".venv", "app"])
def test_switch_run_only_goes_to_runs(new_run, typed):
    """switch_run with a path or a folder that isn't a run: refused."""
    new_run()
    new_run("Red")
    with pytest.raises(SystemExit, match="Nothing was changed"):
        switch_run.run(typed)


# ---------- clean_project ----------
@pytest.mark.parametrize("target", ["project", "app", "outside", ".venv", ".git"])
def test_clean_project_refuses_if_the_paths_were_changed(new_run, answers, monkeypatch, watch, target):
    """As if somebody edited config.json so that the history is another folder: nothing is removed, not even the
    runs."""
    from app.dev_commands import clean_project
    new_run()
    folder = {"project": settings.ROOT, "app": settings.APP, "outside": os.path.dirname(settings.ROOT),
              ".venv": settings.VENV, ".git": os.path.join(settings.ROOT, ".git")}[target]
    os.makedirs(folder, exist_ok=True)
    monkeypatch.setattr(clean_project, "HISTORY", folder)
    left = answers()
    with watch() as seen, pytest.raises(SystemExit, match="isn't a safe folder"):
        clean_project.run()
    assert not seen and not left and len(paths.runs()) == 1


def test_clean_project_only_removes_what_the_program_made(new_run, answers, watch, computer):
    """clean_project: only what the program made is removed."""
    from app.dev_commands import clean_project
    new_run()
    mine = os.path.join(settings.ROOT, "my_notes.txt")       # something of the developer's, in the project folder
    with open(mine, "w") as f:
        f.write("notes")
    answers(clean_project.CONFIRM_WORD)
    with watch() as seen:
        clean_project.run()
    allowed = (paths.new_run("Emerald"), settings.SHARED_SPRITES, settings.ACTIVE_RUN)
    written = [path for kind, path in seen if kind == "write" and not library_temporary(path)]
    assert written and all(any(inside(path, folder) for folder in allowed) for path in written)
    assert os.path.exists(mine)
