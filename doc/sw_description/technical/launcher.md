# Launcher: `soullocke.py`

`soullocke.py` in the project folder is the **launcher**. It's the only file a user needs to run. The program itself lives in the `app/` package next to it.

## Ways to launch

| How | What happens |
|---|---|
| `python soullocke.py init` (or any other mode or command) | Starts it directly. |
| `python soullocke.py` | Shows the modes and commands and asks for one. |
| Double-click `soullocke.py` | Same as above, in a new window. The window stays open at the end (*Press Enter to close…*) so the messages can be read. |
| `python C:\path\to\soullocke.py box` | Works from any folder. All files are found relative to the project folder, not the current folder. |
| `python -m app <name>` | Runs the package directly, without the launcher. This is equivalent, and useful for development. |

## What the launcher does

1. **Checks the Python version.** Python 3.8 or newer is required. Otherwise it stops and links to the download page.
2. **Makes the `app/` package importable** from wherever it's launched, then calls `app.cli.main()`.
3. **Handles the end of the run:**
   - A deliberate stop shows its message and exits with code 1. Examples: Init hasn't been run, a Python package is missing, or an Excel list is missing.
   - Ctrl+C, or input ending in the middle of a question, prints *Cancelled.* instead of an error.
   - An unexpected error shows the full error instead of closing the window.
   - When launched without a name (menu or double-click), it waits for Enter before closing.

## From the launcher to the modes and commands

| File | Role |
|---|---|
| `soullocke.py` | The launcher described above. |
| `app/__main__.py` | The same entry point for `python -m app`. It only calls `cli.main()`. |
| `app/cli.py` | Reads the mode or command from the command line (or asks for it) and starts it. |
| `app/modes/` | One module per mode (`init.py`, `box.py`, `gym.py`, `encounters.py`, `reset.py`), each with a `run()` function. They work on the run. |
| `app/commands/` | The same for commands (`install_dependencies.py`, `regen_docsite.py`), which look after the program and never touch the run. |

`cli.main()` always does three things, in this order:

1. **Picks the mode or command:** the first argument that is one, otherwise it asks. Init also stops here if there's already a run.
2. **Checks the dependencies** (`app/core/dependencies.py`):
   - If a package it needs is missing, **the program stops** and asks the user to run `install_dependencies`. Every mode needs the `required` ones. `regen_docsite` needs the `docs` ones, and `install_dependencies` none.
   - In Init mode, it also mentions a missing **optional** package (`rembg[cpu]`) and goes on.
   - Nothing is installed here. Only `install_dependencies` uses pip.
3. **Starts it:** imports `app/modes/<name>.py` or `app/commands/<name>.py` and calls its `run()`. The modules that need those packages are imported only now. Box, Gym and Encounters stop with a message if Init hasn't been run yet, which they detect because `run_config.json` is missing.

The settings are read before anything else, from `app/config.json` and `app/static/data/games.json`, by `app/core/settings.py`. Everything in `app/core/` uses only the standard library, so it works even before the dependencies are installed.
