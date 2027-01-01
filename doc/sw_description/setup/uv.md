# Using uv

[Install uv](https://docs.astral.sh/uv/getting-started/installation/) to use these commands, always from the project folder. The version has to be in the range of `required-version` in `pyproject.toml` (see [Packages](packages.md#the-same-for-everyone)). The launchers don't need it.

## Run the program

| Command | What it does |
|---|---|
| `uv run soullocker` | Opens the menu |
| `uv run init_run`, `box`, `gym_start`, `gym_finish`, `encounters`, `switch_run`, `end_run` | Starts that mode. `uv run switch_run emerald` goes straight to that run. |
| `uv run init` | Gets the program ready, and offers the optional packages and, in a git copy, the [git hook](checks.md) |
| `uv run install_dependencies` | Installs the packages that are missing, and offers the optional ones and, in a git copy, the [git hook](checks.md) |
| `uv run build_docsite` | Builds the website of the documentation |

- **They don't need `init` first.** uv creates `.venv` and installs the required packages by itself if they aren't there. The optional ones still need `init` or `install_dependencies`.
- **They don't start `init_run` by themselves,** as the launchers do.

The names are in `pyproject.toml`, under `[project.scripts]`. They all call `script()` in `app/__main__.py`, which takes the mode or dev command from the name used. A new mode or dev command has to be added there too.

## Just the name of the mode

With `.venv` active in the terminal, a mode starts with its name alone, from any folder: `init_run`, `box`, `gym_start`, `gym_finish`, `encounters`, `switch_run` or `end_run`. `soullocker` opens the menu.

**To have it always active,** say yes when `init` offers it: see [By itself](#by-itself). Otherwise, activate it once in each terminal, from the project folder:

| Terminal | Activate |
|---|---|
| PowerShell or cmd | `.venv\Scripts\activate` |
| Linux | `source .venv/bin/activate` |

- **`.venv` has to be there:** open a launcher, or use `uv run init`, before.
- **The names only exist in that terminal.** `deactivate`, or closing it, removes them. Nothing is installed in the system.
- **Only for modes.** The dev commands `init`, `install_dependencies`, `build_docsite` and `clean_project` need `uv run` or `soullocker` in front: `soullocker build_docsite`.

### By itself

`init` offers to activate `.venv` in every terminal **opened in the project folder**, or in one inside it. If you say yes, it adds two lines to the end of your terminal's settings file, and changes nothing else in it:

| Terminal | File |
|---|---|
| PowerShell | `profile.ps1`, in `PowerShell` and `WindowsPowerShell` of your Documents: one for version 7 and one for the version in Windows |
| bash | `~/.bashrc` |
| zsh | `~/.zshrc` |

- **It's a personal setting, outside the project.** Each person chooses, and Enter means no. To add it later, use `init` again.
- **It works when the terminal opens.** If you open it somewhere else and then move to the project with `cd`, activate it by hand.
- **To stop it,** delete those lines from the file: the one that starts with `# Pokemon Soullocker` and the next one. The dev command `clean_project` offers to do it. Deleting the project doesn't remove them, but then they do nothing.
- **If you move the project,** use `init` again: the lines hold its path.
- **It isn't offered** in cmd or other shells.

**PowerShell has to allow scripts,** and Windows blocks them by default. In that case `init` asks first if you want to allow them:

- **It's a security setting of Windows.** With a yes, it becomes `RemoteSigned` for your user only: scripts made on your computer can run, and downloaded ones only if they're signed. Enter means no, and nothing changes.
- **To undo it,** type `Set-ExecutionPolicy Undefined -Scope CurrentUser` in PowerShell. Delete the two lines above too, or PowerShell will show an error each time it opens.
- **If somebody has blocked them on purpose,** such as your company, `init` doesn't offer to change it, or the two lines.

## Look after the packages

| Command | What it does |
|---|---|
| `uv sync --frozen --inexact` | Installs the required packages, with the versions in `uv.lock` |
| `uv sync --frozen --inexact --group docs` | The same, plus a group: `docs`, `optional`, `lint` or `test` |
| `uv tree` | Shows the packages and what each one needs |
| `uv run --group lint ruff check` | Checks the [style of the code](code-style.md) |
| `uv run --group test python app/testing/run_tests.py` | Runs the [tests](tests.md) and makes their reports |
| `uvx pre-commit run --all-files` | Runs the [checks before a commit](checks.md#run-it-by-hand) |
| `uv lock --check` | Says whether `uv.lock` matches `pyproject.toml` |

Without `--inexact`, `uv sync` removes the optional packages you had installed. To add, remove or update packages, see [Packages](packages.md#changing-them).
