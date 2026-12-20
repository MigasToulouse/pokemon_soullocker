# Code style

Only for changing the program's code. The code follows [PEP 8](https://peps.python.org/pep-0008/), the usual style of Python, but with lines of up to 120 characters instead of 79.

## Check it

[Ruff](https://docs.astral.sh/ruff/) does it. With [uv installed](uv.md), from the project folder:

| To | Do |
|---|---|
| Check the code | `uv run --group lint ruff check` |
| Fix what Ruff can fix by itself | `uv run --group lint ruff check --fix` |
| Know more about a rule, such as `E501` | `uv run --group lint ruff rule E501` |

The first time, uv installs Ruff in `.venv`. If everything is right, it says `All checks passed!`. Otherwise it shows each problem, with its file, line and rule. Do it after every change, before the commit.

## What it checks

| Rules | What they find |
|---|---|
| `E`, `W` | What isn't written as PEP 8 says, such as lines that are too long |
| `F` | Mistakes, and imports and variables that aren't used |
| `I` | Imports that aren't in order |
| `N` | Names that don't follow PEP 8 |
| `B` | Code that works but often hides a bug |

They're in `pyproject.toml`, under `[tool.ruff]`. It's also told that the code has to work with Python 3.8.

## What it doesn't check

- **Docstrings:** a function has one when its name doesn't explain enough.
- **Format:** Ruff can also rewrite the files with its own format (`ruff format`), but it isn't used here: it would change almost every file.
- **That the program works:** there are no tests yet. After a change, try the modes it affects.

Ruff is in the group `lint` of the [packages](packages.md). The program never installs it or offers it.
