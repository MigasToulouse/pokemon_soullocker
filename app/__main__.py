"""Entry point: "python -m app [mode or dev command]", from the project folder. The launchers in the project folder
(soullocker_windows.bat, soullocker_linux, soullocker_macos) run it after finding Python.
Any Python can start it: cli.main runs the mode or dev command with the one in .venv.
With --launcher, which they add, init and init_run start by themselves if they're needed.
"uv run <mode or dev command>" comes in through script().
With no mode given it asks for one and keeps the window open at the end, so the messages can be read."""
import os
import sys

if sys.version_info < (3, 8):
    sys.exit("Python 3.8 or newer is needed. Download it from https://www.python.org/downloads/")

from .cli import DEBUG, DEV_COMMANDS, LAUNCHER, main  # noqa: E402
from .core.files import rel  # noqa: E402
from .core.log import log, log_started  # noqa: E402
from .core.settings import LOG_FILE  # noqa: E402


def run() -> int:
    """Runs the program and returns its exit code."""
    try:
        return main()
    except SystemExit as e:              # the program stopped on purpose, with a message
        if e.code in (None, 0):
            return 0
        log.warning("Stopped: %s", e.code)
        print(e.code if isinstance(e.code, str) else "")
    except (KeyboardInterrupt, EOFError):  # Ctrl+C, or the input ended in the middle of a question
        log.info("Cancelled")
        print("\nCancelled.")
    except Exception as e:               # unexpected error: the details go to the log
        log.exception("Unexpected error")
        if log_started():
            print(f"\nSomething went wrong: {type(e).__name__}: {e}\n"
                  f"The details are in {rel(LOG_FILE)}: send that file if you ask for help.")
        else:                            # not in .venv yet, or the log can't be written
            import traceback
            traceback.print_exc()
    return 1


def script() -> int:
    """For "uv run <name>", or just the name of a mode with .venv active (project.scripts in pyproject.toml): the
    name of the script is the mode or dev command, and soullocker asks for one. It's always typed in a terminal, so it
    doesn't wait before closing."""
    name = os.path.splitext(os.path.basename(sys.argv[0]))[0]
    if name in DEV_COMMANDS and "UV" not in os.environ:     # uv sets it in what it runs
        print(f"{name} isn't a mode: it looks after the project. Use: soullocker {name}")
        return 1
    if name != "soullocker":
        sys.argv[1:] = [name] + sys.argv[1:]
    return run()


if __name__ == "__main__":
    code = run()
    if not set(sys.argv[1:]) - {LAUNCHER, DEBUG}:
        try:
            input("\nPress Enter to close...")
        except (KeyboardInterrupt, EOFError):
            pass
    sys.exit(code)
