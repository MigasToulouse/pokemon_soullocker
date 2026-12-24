"""How the program ends when something goes wrong: a clear message and a code that isn't 0, the details in the log,
and the window kept open. It's what the player sees when a test of the other files would fail."""
import logging
import os
import sys

import pytest

import app.__main__ as program
from app import cli
from app.core import environment, log, paths


@pytest.fixture
def log_file(monkeypatch, tmp_path):
    """The log, written in a temporary folder. Closed at the end, as Windows can't delete an open file."""
    path = tmp_path / "soullocker.log"
    monkeypatch.setattr(log, "LOG_FILE", str(path))
    yield path
    for handler in list(log.log.handlers):
        if not isinstance(handler, logging.NullHandler):
            handler.close()
            log.log.removeHandler(handler)


def fails_with(monkeypatch, error):
    def main():
        raise error
    monkeypatch.setattr(program, "main", main)


def test_an_unexpected_error_points_to_the_log(monkeypatch, log_file, capsys):
    """An unexpected error in a mode: a short message pointing to soullocker.log."""
    log.start_log("test")
    fails_with(monkeypatch, KeyError("broken"))
    assert program.run() == 1
    assert "Something went wrong: KeyError: 'broken'" in capsys.readouterr().out
    text = log_file.read_text(encoding="utf-8")
    assert "ERROR" in text and "Traceback" in text and "KeyError: 'broken'" in text


def test_without_a_log_the_error_is_shown_whole(monkeypatch, capsys):
    """An unexpected error without a log: the whole error is shown."""
    fails_with(monkeypatch, KeyError("broken"))
    assert program.run() == 1
    assert "Traceback" in capsys.readouterr().err


def test_a_log_that_cannot_be_written_is_left_out(monkeypatch, tmp_path, capsys):
    """soullocker.log can't be written: the program works without it."""
    monkeypatch.setattr(log, "LOG_FILE", str(tmp_path))          # a folder: it can't be opened as a file
    log.start_log("test")
    assert not log.log_started()
    fails_with(monkeypatch, KeyError("broken"))
    assert program.run() == 1
    assert "Traceback" in capsys.readouterr().err


def test_a_stop_shows_its_message_and_logs_it(monkeypatch, log_file, capsys):
    """A mode stops on purpose: its message is shown and logged."""
    log.start_log("test")
    fails_with(monkeypatch, SystemExit("There's no run yet."))
    assert program.run() == 1
    assert "There's no run yet." in capsys.readouterr().out
    assert "WARNING" in log_file.read_text(encoding="utf-8")


@pytest.mark.parametrize("error", [KeyboardInterrupt(), EOFError()], ids=["Ctrl+C", "input ended"])
def test_cancelling_is_not_an_error(monkeypatch, capsys, error):
    """Ctrl+C: the program ends quietly, without an error."""
    fails_with(monkeypatch, error)
    assert program.run() == 1
    assert "Cancelled." in capsys.readouterr().out


def test_a_normal_end_is_0(monkeypatch):
    """A mode that ends normally: exit code 0."""
    fails_with(monkeypatch, SystemExit(0))
    assert program.run() == 0


def test_the_log_does_not_grow_without_end(monkeypatch, log_file):
    """A log that reaches its limit: it's rotated."""
    monkeypatch.setattr(log, "LOG_SIZE", 2000)
    log.start_log("test")
    for _ in range(100):
        log.log.info("x" * 100)
    assert os.path.getsize(log_file) <= 2200 and os.path.exists(str(log_file) + ".1")


def test_modes_stop_with_several_runs_and_none_chosen(monkeypatch):
    """Several runs and none chosen: the modes stop and point to switch_run."""
    monkeypatch.setattr(environment, "inside", lambda: True)
    for name in ("Red", "Gold"):
        os.makedirs(paths.new_run(name))
    monkeypatch.setattr(sys, "argv", ["app", "box"])
    with pytest.raises(SystemExit, match="several runs"):
        cli.main()


def test_an_unknown_mode_is_asked_again(monkeypatch, answers, capsys):
    """A mode that doesn't exist typed in the menu: asked again."""
    monkeypatch.setattr(environment, "inside", lambda: True)
    monkeypatch.setattr(sys, "argv", ["app"])
    left = answers("bocs", "", "end_run")
    assert cli.main() == 0
    assert not left and "Please type one of the names above" in capsys.readouterr().out
