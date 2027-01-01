# Packages

The Python packages are managed with [uv](uv.md) and installed in `.venv`, inside the project.

| File | Contents |
|---|---|
| `pyproject.toml` | The packages the project uses: the required ones in `dependencies`, and the rest in the groups `optional`, `docs`, [`lint`](code-style.md) and [`test`](tests.md) (the last two, only to change the code). It also has the names for [`uv run`](uv.md). |
| `uv.lock` | The exact version of each package and of those they need, for Windows and Linux (`environments` in `pyproject.toml`, ADR-14) and for Python 3.8 and newer. uv writes it: don't edit it. |
| `app/config.json`, `dependencies` | The same packages and groups, except `lint` and `test`, with the module each one provides. The program uses it to check that they're there. |

## How they're installed

`app/core/environment.py` does it, for the dev commands `init` and `install_dependencies`:

1. **Finds uv:** the one in the system, if its version is accepted. Otherwise, a copy that it installs in `.venv` with pip, always the same version.
2. **Creates `.venv`** (only `init`), with `uv venv`, or with Python's `venv` if the system's uv can't be used.
3. **Installs the packages** with `uv sync --frozen --inexact`, plus `--group optional` or `--group docs` if the user wants them.
   - `--frozen` installs exactly what `uv.lock` says, so everyone has the same versions.
   - `--inexact` keeps what's already in `.venv`, such as a group installed before.
   - It also installs the project in `.venv`, for [the names of the modes](uv.md#just-the-name-of-the-mode). It's a link to this folder: the program isn't copied, so changes in the code work right away.

`uv run` does all this on its own, with the required packages.

The [git hook of the checks](checks.md) is installed with the same uv (`uv tool run pre-commit install`). pre-commit isn't a package of the project: uv downloads it apart, so it isn't in `uv.lock`.

## The same for everyone

| What | Fixed in |
|---|---|
| The packages | `uv.lock`, with the exact version and the hash of each one. |
| The uv of the system | `required-version` in `pyproject.toml`: a range. With another version, `uv run` stops and says so, and the program uses its own copy. |
| The copy of uv in `.venv` | `uv_version` in `app/config.json`: an exact version, inside that range. |

Python itself isn't fixed: any version from 3.8 works. Some packages have a different version in `uv.lock` for older Pythons, so two computers get exactly the same ones if their Python is the same version (such as 3.12).

To move to a newer uv, change the range, `uv_version` and the range of `uv_build` (in `[build-system]`) together, then use `uv lock` and try the program.

## Changing them

With [uv installed](https://docs.astral.sh/uv/getting-started/installation/), from the project folder:

| To | Do |
|---|---|
| Add or remove one | `uv add <package> --no-sync` or `uv remove <package> --no-sync` (with `--group docs` for a group), then change `dependencies` in `app/config.json` too. |
| Update them all | `uv lock --upgrade` |
| Update one | `uv lock --upgrade-package <package>` |

Then use `uv sync --frozen --inexact`, with the groups you use, try the program and commit `pyproject.toml` and `uv.lock` together.
