# Launchers

There's one file to open the program on each system, in the project folder. They only find Python and run `python -m app --launcher`: the program itself is the `app/` package next to them, the same for all.

| System | File |
|---|---|
| Windows | `soullocke_windows.bat` |
| Linux | `soullocke_linux` |
| macOS | `soullocke_macos` |

## Ways to launch

| How | What happens |
|---|---|
| Double-click the file | Opens a terminal. The first time it starts `init`, and without a run, `init_run`. Otherwise it shows the modes and commands and asks for one. The window stays open at the end (*Press Enter to close...*) so the messages can be read. |
| `.\soullocke_windows box`, `./soullocke_linux box`, `./soullocke_macos box` | Starts that mode or command directly, after `init` if it was never done. It works from any folder, writing the path to the file. |
| `uv run box`, or `uv run soullocke` for the menu | Without the launcher, from the project folder, if you have uv. See [Using uv](../setup/uv.md). |
| `box` | With `.venv` active in the terminal. See [Just the name of the mode](../setup/uv.md#just-the-name-of-the-mode). |
| `python -m app box` | Without the launcher, from the project folder. Useful for development. Any Python will do: it continues with the one in `.venv`. |

## What each launcher does

1. **Goes to the project folder,** wherever it's launched from.
2. **Finds Python.** If it isn't installed, it says where to get it.
3. **Runs `python -m app --launcher`** with the same arguments. `--launcher` is what makes `init` and `init_run` start by themselves.

On Linux, if the desktop runs the file without a terminal, it opens one first.

## What `app/__main__.py` does

1. **Checks the Python version.** Python 3.8 or newer is required. Otherwise it stops and links to the download page.
2. **Calls `app.cli.main()`,** described below.
3. **Handles the end:**
   - A deliberate stop shows its message and exits with code 1. Examples: init_run hasn't been run, a Python package is missing, or an Excel list is missing.
   - Ctrl+C, or input ending in the middle of a question, prints *Cancelled.* instead of an error.
   - An unexpected error shows the full error instead of closing the window.
   - When launched without a name (menu or double-click), it waits for Enter before closing.

## From the launcher to the modes and commands

| File | Role |
|---|---|
| The launchers | Described above. |
| `app/__main__.py` | The entry point of the program, described above. |
| `app/cli.py` | Reads the mode or command from the command line (or asks for it) and starts it. |
| `app/modes/` | One module per mode (`init_run.py`, `box.py`, `gym.py`, `encounters.py`, `reset.py`), each with a `run()` function. They work on the run. |
| `app/commands/` | The same for commands (`init.py`, `install_dependencies.py`, `build_docsite.py`), which look after the program and never touch the run. |

`cli.main()` always does the same, in this order:

1. **Picks the mode or command:** the first argument that is one, otherwise it asks. With `--launcher`, it first runs `init` if `.venv` or a required package is missing (`prepare`), and without a name or a run it picks `init_run` instead of asking. See the diagram in [Project setup](../setup/overview.md#how-it-works).
2. **Moves to `.venv`** (`app/core/environment.py`), the project's own Python environment, unless it's already in it:
   - `init` creates it if it isn't there or no longer works. This needs no internet.
   - Anything else stops if it isn't there, and asks the user to use `init`.
   - The mode or command is run with the Python of `.venv`, as `python -m app <name>`, and its exit code is returned. The system's Python does nothing more.
3. **Checks there's no run,** only in init_run.
4. **Checks the dependencies** (`app/core/dependencies.py`):
   - If a package it needs is missing, **the program stops** and asks the user to use `install_dependencies`. Every mode needs the `required` ones. `build_docsite` needs the `docs` ones, and `init` and `install_dependencies` none.
   - In init_run mode, it also mentions a missing **optional** package (`rembg`) and goes on.
   - Nothing is installed here. Only `init` and `install_dependencies` install packages, with uv (see [Packages](../setup/packages.md)).
5. **Starts it:** imports `app/modes/<name>.py` or `app/commands/<name>.py` and calls its `run()`. The modules that need those packages are imported only now. Box, Gym and Encounters stop with a message if init_run hasn't been used yet, which they detect because `run_config.json` is missing.

The settings are read before anything else, from `app/config.json` and `app/static/data/games.json`, by `app/core/settings.py`. Everything in `app/core/` uses only the standard library, so it works even before the dependencies are installed.
