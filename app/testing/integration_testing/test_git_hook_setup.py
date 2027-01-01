"""The git hook of the checks, as the developer and the player meet it: init and install_dependencies in a git copy and
in a ZIP copy of the project (spec init-git-hook.md). git, uv and pre-commit are the pretend ones of the computer
fixture."""
import os
import sys

import pytest
from conftest import PRE_COMMIT_HOOK, fill, write_hook

from app import cli
from app.core import environment, settings, terminal
from app.modes import box

EVERYTHING = {**settings.REQUIRED_DEPENDENCIES, **settings.OPTIONAL_DEPENDENCIES, **settings.DOCS_DEPENDENCIES}
QUESTION = "Install? (yes / no, Enter = no): "
TITLE = "Git hook for developers: checks every commit for personal data, secrets and code style."
INSTALLED = "Git hook: installed. git commit runs the checks from now on."
READY = "The program is ready."


@pytest.fixture
def start(computer, monkeypatch):
    """start("init"): runs that dev command in a .venv with every package, so only the hook can be asked. The terminal
    question of init only says that it was reached."""
    computer.make_venv(EVERYTHING)
    monkeypatch.setattr(environment, "inside", lambda: True)
    monkeypatch.setattr(terminal, "offer", lambda: print("(the terminal question)"))

    def run(command="init"):
        monkeypatch.setattr(sys, "argv", ["app", command])
        assert cli.main() == 0
    return run


def installs(computer):
    """The times pre-commit install was run, as commands."""
    return [command for command in computer.started if "pre-commit" in command]


def hook():
    with open(settings.GIT_HOOK, "rb") as f:
        return f.read()


def test_init_with_a_yes_installs_the_hook_through_uv(start, computer, git_copy, answers, capsys):
    """AC-1: a git copy without hook, init and yes: pre-commit install runs once, through uv, in the project folder, and
    it says it's installed.

    The pretend computer checks the folder."""
    left = answers("yes")
    start()
    out = capsys.readouterr().out
    assert left.asked == [QUESTION] and TITLE in out and INSTALLED in out
    assert installs(computer) == [[computer.uv_path, "tool", "run", "pre-commit", "install"]]
    assert os.path.exists(settings.GIT_HOOK)


def test_the_hook_is_offered_after_the_packages_and_before_the_terminal(start, git_copy, answers, capsys):
    """R-1: init in a git copy asks about the hook after the packages and before the terminal question."""
    answers("")
    start()
    out = capsys.readouterr().out
    assert out.index("Required packages") < out.index(TITLE) < out.index("(the terminal question)") < out.index(READY)


@pytest.mark.parametrize("typed", ["", "no", "n", " NO "], ids=["Enter", "no", "n", "capitals and spaces"])
def test_without_a_yes_nothing_is_installed(start, computer, git_copy, answers, capsys, typed):
    """AC-2: a git copy and Enter or no: nothing runs, no hook, and the program is ready."""
    left = answers(typed)
    start()
    out = capsys.readouterr().out
    assert not left and not installs(computer) and not os.path.exists(settings.GIT_HOOK)
    assert "Git hook: " not in out and READY in out


@pytest.mark.parametrize("typed", ["y", "YES", " yes "])
def test_other_ways_of_saying_yes(start, computer, git_copy, answers, typed):
    """y, YES or yes with spaces at the hook question: installed."""
    answers(typed)
    start()
    assert len(installs(computer)) == 1


def test_a_wrong_answer_is_asked_again(start, computer, git_copy, answers, capsys):
    """Nonsense or a number at the hook question: asked again, and nothing runs until yes or no."""
    left = answers("maybe", "1", "yes")
    start()
    assert not left and left.asked == [QUESTION] * 3 and len(installs(computer)) == 1
    assert capsys.readouterr().out.count("Please type 'yes' or 'no'") == 2


@pytest.mark.parametrize("there", [(), ("git",), ("config",)],
                         ids=["a ZIP copy", ".git without the config", "the config without .git"])
def test_a_copy_without_both_says_nothing_about_the_hook(start, computer, answers, capsys, there):
    """AC-3: init without .git (a ZIP copy, as players have it) or without .pre-commit-config.yaml: no question and no
    message about the hook (R-2)."""
    if "git" in there:
        os.makedirs(settings.GIT_FOLDER)
    if "config" in there:
        open(settings.HOOK_CONFIG, "w").close()
    left = answers()
    start()
    out = capsys.readouterr().out
    assert not left.asked and not installs(computer) and READY in out
    assert "hook" not in out.lower()


def test_a_hook_of_pre_commit_is_ready(start, computer, git_copy, answers, capsys):
    """AC-4: a hook written by pre-commit: init says Git hook: ready and asks nothing."""
    write_hook()
    left = answers()
    start()
    assert not left.asked and not installs(computer) and "Git hook: ready" in capsys.readouterr().out
    assert hook() == PRE_COMMIT_HOOK.encode()


@pytest.mark.parametrize("content", ["#!/bin/sh\nnpx lint-staged\n", b"\x7fELF\x02\x01\x01\x00\xff\xfe\x80",
                                     ""], ids=["a script", "a compiled program", "an empty file"])
def test_the_hook_of_another_tool_is_not_changed(start, computer, git_copy, answers, capsys, content):
    """AC-5: another tool's hook (a script, a compiled program or an empty file): the file is unchanged, the message
    says it belongs to another tool and nothing is asked."""
    write_hook(content)
    before = hook()
    left = answers()
    start()
    out = capsys.readouterr().out
    assert not left.asked and not installs(computer) and hook() == before
    assert "Git hook: .git/hooks/pre-commit belongs to another tool, so it wasn't changed." in out and READY in out


def test_init_again_after_installing_it_asks_nothing(start, computer, git_copy, answers, capsys):
    """init, yes, and init again: the second time it says the hook is ready and asks nothing."""
    answers("yes")
    start()
    capsys.readouterr()
    left = answers()
    start()
    assert not left.asked and len(installs(computer)) == 1 and "Git hook: ready" in capsys.readouterr().out


def test_a_hook_removed_by_hand_is_offered_again(start, computer, git_copy, answers):
    """The hook deleted by hand, then init: asked again."""
    answers("yes")
    start()
    os.remove(settings.GIT_HOOK)
    left = answers("yes")
    start()
    assert not left and len(installs(computer)) == 2 and os.path.exists(settings.GIT_HOOK)


def test_install_dependencies_offers_it_too(start, computer, git_copy, answers, capsys):
    """install_dependencies in a git copy and yes: the hook is installed."""
    left = answers("yes")
    start("install_dependencies")
    out = capsys.readouterr().out
    assert left.asked == [QUESTION] and INSTALLED in out and len(installs(computer)) == 1
    assert "(the terminal question)" not in out


def test_install_dependencies_in_a_zip_copy_says_nothing_of_it(start, computer, answers, capsys):
    """install_dependencies in a ZIP copy: nothing about the hook."""
    left = answers()
    start("install_dependencies")
    assert not left.asked and not installs(computer) and "hook" not in capsys.readouterr().out.lower()


def test_a_git_worktree_is_a_git_copy(start, computer, answers, capsys):
    """.git is a file (a git worktree) and yes: offered, and pre-commit installs it where it knows."""
    with open(settings.GIT_FOLDER, "w") as f:
        f.write("gitdir: ../main/.git/worktrees/copy\n")
    open(settings.HOOK_CONFIG, "w").close()
    answers("yes")
    start()
    assert len(installs(computer)) == 1 and INSTALLED in capsys.readouterr().out


def test_modes_work_in_a_git_copy_without_the_hook(git_copy, new_run, answers, capsys):
    """R-7: a git copy where the hook was never installed: init_run and box work and never mention it."""
    new_run()
    fill()
    answers("")
    box.run()
    assert "hook" not in capsys.readouterr().out.lower() and not os.path.exists(settings.GIT_HOOK)


def test_clean_project_leaves_the_hook(git_copy, computer, new_run, answers):
    """clean_project in a git copy with the hook: the runs go, the hook stays."""
    from app.dev_commands import clean_project
    new_run()
    write_hook()
    answers("clean_project")
    clean_project.run()
    assert hook() == PRE_COMMIT_HOOK.encode() and os.path.exists(settings.HOOK_CONFIG)
