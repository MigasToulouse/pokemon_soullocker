# Packages

The Python packages are managed with [uv](uv.md) and installed in `.venv`, inside the project.

| File | Contents |
|---|---|
| `pyproject.toml` | The packages the project uses: the required ones in `dependencies`, and the rest in the groups `optional` and `docs`. It also has the names for [`uv run`](uv.md). |
| `uv.lock` | The exact version of each package and of those they need, for every system and for Python 3.8 and newer. uv writes it: don't edit it. |
| `app/config.json`, `dependencies` | The same packages and groups, with the module each one provides. The program uses it to check that they're there. |

## How they're installed

`app/core/environment.py` does it, for the commands `init` and `install_dependencies`:

1. **Finds uv:** the one in the system or, without one, a copy that it installs in `.venv` with pip.
2. **Creates `.venv`** (only `init`), with `uv venv`, or with Python's `venv` if uv isn't in the system.
3. **Installs the packages** with `uv sync --frozen --inexact`, plus `--group optional` or `--group docs` if the user wants them.
   - `--frozen` installs exactly what `uv.lock` says, so everyone has the same versions.
   - `--inexact` keeps what's already in `.venv`, such as a group installed before.
   - It also installs the project in `.venv`, for [the names of the modes](uv.md#just-the-name-of-the-mode). It's a link to this folder: the program isn't copied, so changes in the code work right away.

`uv run` does all this on its own, with the required packages.

## Changing them

With [uv installed](https://docs.astral.sh/uv/getting-started/installation/), from the project folder:

| To | Do |
|---|---|
| Add or remove one | `uv add <package> --no-sync` or `uv remove <package> --no-sync` (with `--group docs` for a group), then change `dependencies` in `app/config.json` too. |
| Update them all | `uv lock --upgrade` |
| Update one | `uv lock --upgrade-package <package>` |

Then use `uv sync --frozen --inexact`, with the groups you use, try the program and commit `pyproject.toml` and `uv.lock` together.
