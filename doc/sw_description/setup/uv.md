# Using uv

[Install uv](https://docs.astral.sh/uv/getting-started/installation/) to use these commands, always from the project folder. The version has to be in the range of `required-version` in `pyproject.toml` (see [Packages](packages.md#the-same-for-everyone)). The launchers don't need it.

## Run the program

| Command | What it does |
|---|---|
| `uv run soullocke` | Opens the menu |
| `uv run init_run`, `box`, `gym`, `encounters`, `reset` | Starts that mode |
| `uv run init` | Gets the program ready, and offers the optional packages |
| `uv run install_dependencies` | Installs the packages that are missing, and offers the optional ones |
| `uv run build_docsite` | Builds the website of the documentation |

- **They don't need `init` first.** uv creates `.venv` and installs the required packages by itself if they aren't there. The optional ones still need `init` or `install_dependencies`.
- **They don't start `init_run` by themselves,** as the launchers do.

The names are in `pyproject.toml`, under `[project.scripts]`. They all call `script()` in `app/__main__.py`, which takes the mode or command from the name used. A new mode or command has to be added there too.

## Just the name of the mode

With `.venv` active in the terminal, a mode starts with its name alone, from any folder: `init_run`, `box`, `gym`, `encounters` or `reset`. `soullocke` opens the menu. Activate it once in each terminal, from the project folder:

| Terminal | Activate |
|---|---|
| PowerShell or cmd | `.venv\Scripts\activate` |
| Linux, macOS | `source .venv/bin/activate` |

- **`.venv` has to be there:** open a launcher, or use `uv run init`, before.
- **The names only exist in that terminal.** `deactivate`, or closing it, removes them. Nothing is installed in the system.
- **Only for modes.** The commands `init`, `install_dependencies` and `build_docsite` answer that they need `uv run` in front.
- **On Linux and macOS,** `reset` hides the system's command of that name while `.venv` is active.

## Look after the packages

| Command | What it does |
|---|---|
| `uv sync --frozen --inexact` | Installs the required packages, with the versions in `uv.lock` |
| `uv sync --frozen --inexact --group docs` | The same, plus a group: `docs` or `optional` |
| `uv tree` | Shows the packages and what each one needs |
| `uv lock --check` | Says whether `uv.lock` matches `pyproject.toml` |

Without `--inexact`, `uv sync` removes the optional packages you had installed. To add, remove or update packages, see [Packages](packages.md#changing-them).
