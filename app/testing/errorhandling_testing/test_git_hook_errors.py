"""What goes wrong while installing the git hook: no uv, no internet, pre-commit that fails, Ctrl+C, hooks of others.
The program says why and goes on, as it's never needed. Programs are the pretend ones of the computer fixture."""
import builtins
import os
import subprocess
import sys

import pytest
from conftest import write_hook

from app import cli
from app.core import environment, git_hook, settings, terminal

LATER = "Install it later with: uvx pre-commit install"
READY = "The program is ready."
HOOKS_PATH = ("[ERROR] Cowardly refusing to install hooks with `core.hooksPath` set.\n"       # pre-commit's own words,
              "hint: `git config --unset-all core.hooksPath`\n")                              # on its standard output
NO_GIT = ("An error has occurred: FatalError: git failed. Is it installed, and are you in a Git repository "
          "directory?\nCheck the log at [home]/pre-commit.log\n")


@pytest.fixture
def start(computer, git_copy, monkeypatch):
    """start(): init in a git copy without hook, in a .venv with every package."""
    computer.make_venv({**settings.REQUIRED_DEPENDENCIES, **settings.OPTIONAL_DEPENDENCIES,
                        **settings.DOCS_DEPENDENCIES})
    monkeypatch.setattr(environment, "inside", lambda: True)
    monkeypatch.setattr(terminal, "offer", lambda: None)
    monkeypatch.setattr(sys, "argv", ["app", "init"])

    def run():
        assert cli.main() == 0
    return run


def said(capsys):
    """The line about the hook not installed, checking that init went on to its end."""
    out = capsys.readouterr().out
    assert READY in out and "git commit runs the checks" not in out
    [line] = [line for line in out.splitlines() if line.startswith("Git hook: not installed")]
    assert line.endswith(LATER) and not os.path.exists(settings.GIT_HOOK)
    return line


def test_no_uv_that_works(start, computer, answers, capsys):
    """AC-6: no system uv, none of its own and no internet to get it: not installed (uv isn't available), and the
    program is ready."""
    computer.uv, computer.online = None, False
    answers("yes")
    start()
    assert said(capsys) == f"Git hook: not installed (uv isn't available). {LATER}"


def test_a_uv_of_another_version_gives_way_to_the_own_one(start, computer, answers, capsys):
    """R-3: the system's uv has a version that isn't accepted: the hook is installed with the program's own uv."""
    computer.uv = "other version"
    answers("yes")
    start()
    assert computer.started[-1] == [environment.OWN_UV, "tool", "run", "pre-commit", "install"]
    assert "Git hook: installed." in capsys.readouterr().out


def test_no_internet_to_get_pre_commit(start, computer, answers, capsys):
    """AC-6: uv works but there's no internet: not installed, with uv's reason, and the program is ready."""
    computer.online = False
    answers("yes")
    start()
    assert "Caused by: dns error)" in said(capsys)


def test_pre_commit_refuses_with_hooks_path_set(start, computer, answers, capsys):
    """AC-6: core.hooksPath is set in git, so pre-commit refuses: its reason is shown and the program is ready."""
    computer.hook_fails = (1, HOOKS_PATH, "")
    answers("yes")
    start()
    assert "core.hooksPath" in said(capsys)


def test_a_failure_that_says_nothing(start, computer, answers, capsys):
    """pre-commit install ends with an error and no output: the exit code is the reason."""
    computer.hook_fails = (3, "", "")
    answers("yes")
    start()
    assert said(capsys) == f"Git hook: not installed (exit code 3). {LATER}"


def test_ctrl_c_at_the_question(start, computer, monkeypatch, capsys):
    """Ctrl+C at the hook question: not installed (cancelled), and init goes on."""
    def interrupt(question=""):
        raise KeyboardInterrupt
    monkeypatch.setattr(builtins, "input", interrupt)
    start()
    assert said(capsys) == f"Git hook: not installed (cancelled). {LATER}"
    assert not [command for command in computer.started if "pre-commit" in command]


@pytest.mark.parametrize("during, uv", [("pre-commit", "accepted"), ("pip", None)],
                         ids=["while pre-commit installs", "while uv is downloaded"])
def test_ctrl_c_during_the_installation(start, computer, answers, monkeypatch, capsys, during, uv):
    """Ctrl+C while the hook is installed, or while uv is downloaded for it: not installed (cancelled), and init goes
    on."""
    computer.uv = uv
    pretend = subprocess.run

    def interrupted(command, **options):
        if during in command or (during == "pip" and "install" in command and "pip" in command):
            raise KeyboardInterrupt
        return pretend(command, **options)
    monkeypatch.setattr(subprocess, "run", interrupted)
    answers("yes")
    start()
    assert said(capsys) == f"Git hook: not installed (cancelled). {LATER}"


# ---------- found, not fixed ----------
def test_the_reason_the_first_time_uv_fetches_pre_commit(start, computer, answers, capsys):
    """R-6: pre-commit fails the first time uv fetches it (core.hooksPath set): the reason is pre-commit's error, not
    uv's progress."""
    computer.hook_fails = (1, HOOKS_PATH, "Installed 11 packages in 68ms\n")
    answers("yes")
    start()
    assert "core.hooksPath" in said(capsys)


def test_the_reason_has_no_indentation(start, computer, answers, capsys):
    """R-6: no internet, and uv's last line is indented: the reason is shown without the spaces."""
    computer.online = False
    answers("yes")
    start()
    assert "(Caused by: dns error)" in said(capsys)


def test_the_reason_when_git_is_not_found(start, computer, answers, capsys):
    """R-6: pre-commit can't run git (not installed, or not on the PATH): the reason says that git failed."""
    computer.hook_fails = (1, NO_GIT, "")
    answers("yes")
    start()
    assert "git failed" in said(capsys)


@pytest.mark.parametrize("content", [
    '#!/bin/sh\n#\n# An example hook script to verify what is about to be committed.\n# Called by "git commit" with '
    'no arguments.\n#\n# To enable this hook, rename this file to "pre-commit".\n\nexec git diff-index --check '
    "--cached HEAD --\n",
    "#!/bin/sh\n# my own pre-commit hook: the tests before committing\nnpm test\n"],
    ids=["git's sample, enabled", "written by hand"])
def test_a_hook_not_written_by_pre_commit_that_names_it(start, computer, answers, capsys, content):
    """AC-5: git's sample hook renamed to pre-commit, or a hand-written one that calls itself a pre-commit hook: it
    belongs to another tool, not ready."""
    write_hook(content)
    answers()
    start()
    assert "belongs to another tool" in capsys.readouterr().out


def test_a_git_worktree_on_linux(computer, monkeypatch, answers):
    """A git worktree on Linux (.git is a file): init offers the hook and goes on."""
    with open(settings.GIT_FOLDER, "w") as f:
        f.write("gitdir: ../main/.git/worktrees/copy\n")
    open(settings.HOOK_CONFIG, "w").close()
    if os.name == "nt":         # Windows says "not found" for a path through a file; Linux, "not a directory"
        real = builtins.open

        def linux_open(path, *args, **kwargs):
            if path == settings.GIT_HOOK:
                raise NotADirectoryError(20, "Not a directory", path)
            return real(path, *args, **kwargs)
        monkeypatch.setattr(git_hook, "open", linux_open, raising=False)
    answers("")
    git_hook.offer()
