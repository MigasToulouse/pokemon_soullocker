"""The parts that get the program ready and start it, function by function: .venv, the packages, the terminal settings,
the menu and the paths. Other programs are the pretend ones of the computer fixture."""
import os
import shlex
import sys

import pytest

from app import cli
from app.core import dependencies, environment, files, paths, settings, terminal
from app.core.progress import Progress
from app.run import run_config


# ---------- .venv ----------
def test_works_says_if_venv_can_be_used(computer):
    """.venv: whether it can be used."""
    assert not environment._works()
    computer.make_venv()
    assert environment._works()


def test_ready_needs_venv_and_the_required_packages(computer):
    """Ready: .venv and the required packages."""
    computer.make_venv()
    assert not environment.ready()
    computer.packages |= set(settings.REQUIRED_DEPENDENCIES)
    assert environment.ready()


def test_check_lets_a_working_venv_through(computer):
    """A working .venv: the check lets it through."""
    computer.make_venv()
    environment.check()


def test_create_uses_the_systems_uv_if_it_has_one(computer):
    """Creating .venv with the system's uv."""
    environment.create()
    assert computer.started[-2] == [computer.uv_path, "venv", "--quiet", "--clear", "--python", sys.executable,
                                    environment.VENV]


def test_create_uses_python_without_uv(computer):
    """Creating .venv without uv: with Python."""
    computer.uv = None
    environment.create()
    assert [sys.executable, "-m", "venv", "--clear", environment.VENV] in computer.started
    assert environment._works()


def test_the_systems_uv_is_used_only_if_its_version_is_accepted(computer):
    """The system's uv: only if its version is accepted."""
    assert environment._system_uv() == computer.uv_path
    computer.uv = "other version"
    assert environment._system_uv() is None
    computer.uv = None
    assert environment._system_uv() is None


def test_the_own_uv_is_installed_with_the_version_of_the_settings(computer):
    """The program's own uv: the version of config.json."""
    computer.make_venv()
    assert environment._own_uv() == environment.OWN_UV and computer.own_uv == settings.UV_VERSION
    assert [environment.PYTHON, "-m", "pip", "install", "--quiet", "--disable-pip-version-check",
            f"uv=={settings.UV_VERSION}"] in computer.started


def test_sync_installs_the_groups_asked_for_in_venv(computer):
    """Installing groups: only those asked, in .venv."""
    computer.make_venv()
    assert environment.sync("docs")
    assert computer.started[-1] == [computer.uv_path, "sync", "--frozen", "--inexact", "--group", "docs"]
    assert set(settings.DOCS_DEPENDENCIES) | set(settings.REQUIRED_DEPENDENCIES) <= computer.packages


def test_run_again_starts_the_mode_in_venv_and_gives_its_exit_code(computer):
    """Running in .venv: the mode starts, its exit code is given back."""
    computer.make_venv()
    computer.program = 3
    assert environment.run_again("switch_run", "red") == 3
    assert computer.started == [[environment.PYTHON, "-m", "app", "switch_run", "red"]]


def test_inside_compares_the_python_running_with_venv(monkeypatch):
    """Whether this Python is the one of .venv."""
    monkeypatch.setattr(sys, "prefix", os.path.join(environment.VENV, ""))         # the same folder, written otherwise
    assert environment.inside()


# ---------- packages ----------
def test_check_lets_the_program_go_on_when_nothing_is_missing(computer):
    """No package missing: the program goes on."""
    computer.packages |= set(settings.REQUIRED_DEPENDENCIES)
    dependencies.check(settings.REQUIRED_DEPENDENCIES)


def test_the_optional_package_is_only_mentioned_when_missing(computer, capsys):
    """The optional package: mentioned only when missing."""
    dependencies.mention_optional()
    assert "the optional package rembg isn't installed" in capsys.readouterr().out
    computer.packages |= set(settings.OPTIONAL_DEPENDENCIES)
    dependencies.mention_optional()
    assert not capsys.readouterr().out


def test_install_a_group(computer, capsys):
    """Installing the docs group: its packages, and what's said."""
    computer.make_venv()
    dependencies._install(settings.DOCS_DEPENDENCIES, "docs")
    assert set(settings.DOCS_DEPENDENCIES) <= computer.packages
    assert "Installing mkdocs, mkdocs-material" in capsys.readouterr().out


def test_install_with_everything_there_installs_nothing(computer, capsys):
    """Every package there: nothing installed."""
    computer.make_venv(set(settings.REQUIRED_DEPENDENCIES) | set(settings.OPTIONAL_DEPENDENCIES)
                       | set(settings.DOCS_DEPENDENCIES))
    dependencies.install()
    assert not computer.started and capsys.readouterr().out.count(": ready") == 3


# ---------- the terminal ----------
def test_the_powershell_lines_activate_venv_only_in_the_project():
    """PowerShell lines: .venv activated only in the project."""
    lines = terminal._powershell_lines()
    assert f"StartsWith('{os.path.join(settings.ROOT, '')}'" in lines
    assert os.path.join(settings.VENV, "Scripts", "activate.ps1") in lines


def test_a_quote_in_the_folder_is_written_twice_for_powershell(monkeypatch):
    """A ' in the folder's name: doubled for PowerShell."""
    monkeypatch.setattr(terminal, "ROOT", "C:\\Users\\O'Brien\\soullocker")
    assert "O''Brien" in terminal._powershell_lines()


def test_the_sh_lines_activate_venv_only_in_the_project():
    """sh lines: .venv activated only in the project."""
    lines = terminal._sh_lines()
    assert lines.startswith('case "$PWD/" in ' + shlex.quote(os.path.join(settings.ROOT, "")) + "*)")
    assert shlex.quote(os.path.join(settings.VENV, "bin", "activate")) in lines


def test_powershell_answers_line_by_line(computer):
    """PowerShell's answer: read line by line."""
    computer.add_powershell("pwsh")
    assert terminal._powershell("pwsh", "$PROFILE.CurrentUserAllHosts") == [computer.powershells["pwsh"]["profile"]]


def test_policy(computer):
    """PowerShells as they come, allowed and blocked by a company: their policy."""
    computer.add_powershell("as it comes")
    computer.add_powershell("allowed", policy="RemoteSigned")
    computer.add_powershell("by a company", forced="AllSigned")
    assert [terminal._policy(name) for name in ("as it comes", "allowed", "by a company")] == \
        ["default", "allowed", "blocked"]


def test_allow_scripts_changes_only_the_users_policy(computer):
    """Allowing scripts: only the current user's policy."""
    computer.add_powershell("powershell")
    assert terminal._allow_scripts("powershell")
    assert computer.powershells["powershell"]["CurrentUser"] == "RemoteSigned"


def test_ask_allow_scripts_gives_the_ones_allowed(computer, answers):
    """Asking to allow scripts: the PowerShells allowed."""
    computer.add_powershell("powershell")
    computer.add_powershell("pwsh")
    answers("yes")
    assert terminal._ask_allow_scripts(["powershell", "pwsh"]) == ["powershell", "pwsh"]


def test_the_profile_of_each_powershell_that_allows_scripts(computer):
    """PowerShells that allow scripts: their profiles."""
    computer.add_powershell("pwsh", policy="RemoteSigned")
    computer.add_powershell("powershell", forced="AllSigned")
    assert terminal._powershells() == [(computer.powershells["pwsh"]["profile"], "utf-8")]


def test_files_on_windows_are_the_powershell_profiles(computer, monkeypatch):
    """Windows: the files are the PowerShell profiles."""
    monkeypatch.setattr(terminal.os, "name", "nt")
    computer.add_powershell("pwsh", policy="RemoteSigned")
    assert terminal._files() == [(computer.powershells["pwsh"]["profile"], "utf-8")]


def test_read_gives_nothing_for_a_file_that_is_not_there(tmp_path):
    """A settings file that doesn't exist: nothing read."""
    assert terminal._read(str(tmp_path / "missing.ps1")) == b""
    (tmp_path / "profile.ps1").write_bytes(b"# mine")
    assert terminal._read(str(tmp_path / "profile.ps1")) == b"# mine"


def test_encoded_follows_the_bom_of_the_file():
    """A file with or without BOM: written the same way."""
    assert terminal._encoded("é", "\ufeff# x".encode("utf-16-le"), "mbcs") == "é".encode("utf-16-le")
    assert terminal._encoded("é", b"\xef\xbb\xbf# x", "mbcs") == "é".encode("utf-8")
    assert terminal._encoded("é", b"# x", "utf-8") == "é".encode("utf-8")


# ---------- the menu ----------
def test_ask_name_takes_a_mode_or_a_command_in_any_case(answers, capsys):
    """The menu: a mode or a command, in any case."""
    answers(" BOX ")
    assert cli.ask_name() == "box"
    out = capsys.readouterr().out
    assert all(name in out for name in list(cli.MODES) + list(cli.DEV_COMMANDS))
    assert "was started" not in out


def test_the_menu_reminds_to_finish_a_started_gym(answers, capsys):
    """The menu with a started gym: the reminder."""
    paths.use("Test")
    os.makedirs(paths.RUN_DATA)
    with open(paths.RUN_CONFIG, "w", encoding="utf-8") as f:
        f.write('{"progress": {"started": "Roxanne"}}')
    answers("gym_finish")
    assert cli.ask_name() == "gym_finish"
    assert capsys.readouterr().out.startswith("The gym against Roxanne was started: use gym_finish after the fight.")


@pytest.mark.parametrize("text", [None, "not json", "[]", '{"progress": []}', '{"progress": {"started": 7}}'])
def test_started_gym_never_stops_the_menu(text):
    """No run, or a run_config.json that isn't valid: the menu has nothing to remind."""
    paths.use("Test")
    if text is not None:
        os.makedirs(paths.RUN_DATA)
        with open(paths.RUN_CONFIG, "w", encoding="utf-8") as f:
            f.write(text)
    assert run_config.started_gym() is None


def test_check_active_with_one_run_says_nothing(capsys):
    """One run: nothing said."""
    os.makedirs(paths.new_run("Red"))
    cli.check_active()
    assert not capsys.readouterr().out


def test_prepare_does_nothing_when_init_was_done(computer):
    """init done: prepare does nothing."""
    computer.make_venv(settings.REQUIRED_DEPENDENCIES)
    assert cli.prepare() == 0
    assert not [command for command in computer.started if command[:3] == [environment.PYTHON, "-m", "app"]]


# ---------- paths, files and progress ----------
def test_run_config_of_any_run():
    """A run's folder: the path of its run_config.json."""
    folder = paths.new_run("Red")
    assert paths.run_config_of(folder) == os.path.join(folder, "resources", "run_data", "run_config.json")


def test_forget_only_deletes_the_choice_of_that_run():
    """A run removed: .active_run deleted only if it names it."""
    for name in ("Red", "Gold"):
        os.makedirs(paths.new_run(name))
    paths.activate(paths.new_run("Red"))
    paths.forget(paths.new_run("Gold"))
    assert os.path.exists(settings.ACTIVE_RUN)
    paths.forget(paths.new_run("Red"))
    assert not os.path.exists(settings.ACTIVE_RUN)


def test_rel_is_the_path_from_the_project_folder():
    """A path in a message: from the project folder."""
    assert files.rel(os.path.join(settings.ROOT, "history", "x")) == os.path.join("history", "x")


def test_progress_counts_and_lists_the_failures(capsys):
    """Progress with failures: counted and listed."""
    progress = Progress("Medals", 3)
    progress.success()
    progress.fail("gym 2: Brawly", OSError("HTTP Error 404: Not Found"))
    progress.fail("gym 3: Wattson", TimeoutError())
    progress.finish(hint="Save your own images.")
    out = capsys.readouterr().out
    assert "Medals: 1/3 downloaded (2 failed)" in out
    assert "- gym 2: Brawly: HTTP Error 404: Not Found" in out and "- gym 3: Wattson: TimeoutError" in out
    assert "Save your own images." in out


def test_offer_adds_the_lines_once(monkeypatch, tmp_path, answers):
    """The terminal lines offered twice: added once."""
    settings_file = tmp_path / ".bashrc"
    monkeypatch.setattr(terminal, "_files", lambda: [(str(settings_file), "utf-8")])     # never the real ones
    answers("yes")
    terminal.offer()
    assert settings_file.read_text(encoding="utf-8").count(terminal.NOTE) == 1
    left = answers()
    terminal.offer()                                    # already there: nothing asked
    assert not left and settings_file.read_text(encoding="utf-8").count(terminal.NOTE) == 1


# ---------- clean_project ----------
def test_to_remove_is_what_the_program_made():
    """clean_project: what the program made."""
    from app.dev_commands import clean_project
    assert clean_project.to_remove() == ([], [])
    run = paths.new_run("Red")
    for folder in (run, settings.SHARED_SPRITES, settings.HISTORY):
        os.makedirs(folder)
    for file in (settings.ACTIVE_RUN, settings.LOG_FILE, settings.LOG_FILE + ".1"):
        open(file, "w").close()
    assert clean_project.to_remove() == ([run, settings.SHARED_SPRITES, settings.HISTORY],
                                         [settings.ACTIVE_RUN, settings.LOG_FILE, settings.LOG_FILE + ".1"])


def test_venv_note_asks_to_delete_venv_by_hand(computer, capsys):
    """clean_project: .venv must be deleted by hand."""
    from app.dev_commands import clean_project
    clean_project.venv_note()
    assert not capsys.readouterr().out                      # without .venv, nothing to say
    computer.make_venv()
    clean_project.venv_note()
    assert "delete the folder .venv by hand" in capsys.readouterr().out


def test_stop_log_closes_the_file_so_it_can_be_deleted():
    """The log stopped: its file can be deleted."""
    from app.core.log import log_started, start_log, stop_log
    start_log("box")
    assert log_started()
    stop_log()
    assert not log_started()
    os.remove(settings.LOG_FILE)


def test_remove_takes_off_the_lines_offer_added(tmp_path, monkeypatch, answers):
    """The lines added: removed exactly."""
    profile = tmp_path / "profile.ps1"
    profile.write_bytes(b"# the user's own settings\n")
    monkeypatch.setattr(terminal, "_files", lambda to_add=True: [(str(profile), "utf-8")])
    monkeypatch.setattr(terminal.shutil, "which", lambda name: None)       # no PowerShell to ask about the policy
    answers("yes")
    terminal.offer()
    answers("yes")
    terminal.remove()
    assert profile.read_bytes() == b"# the user's own settings\n"
