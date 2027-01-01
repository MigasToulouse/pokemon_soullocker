# Code style

Only for changing the program's code. The code follows [PEP 8](https://peps.python.org/pep-0008/), the usual style of Python, but with lines of up to 120 characters instead of 79.

## Check it

[Ruff](https://docs.astral.sh/ruff/) does it. With [uv installed](uv.md), from the project folder:

| To | Do |
|---|---|
| Check the code | `uv run --group lint ruff check` |
| Look for dead code | `uv run --group lint vulture` |
| Fix what Ruff can fix by itself | `uv run --group lint ruff check --fix` |
| Know more about a rule, such as `E501` | `uv run --group lint ruff rule E501` |

The first time, uv installs Ruff in `.venv`. If everything is right, it says `All checks passed!`. Otherwise it shows each problem, with its file, line and rule. Do it after every change, before the commit. The [git hook](checks.md) also runs Ruff (not Vulture) on every commit with a Python file, and Claude Code runs it on each Python file it edits.

## What it checks

| Rules | What they find |
|---|---|
| `E`, `W` | What isn't written as PEP 8 says, such as lines that are too long |
| `F` | Mistakes, and imports and variables that aren't used |
| `I` | Imports that aren't in order |
| `N` | Names that don't follow PEP 8 |
| `B` | Code that works but often hides a bug |
| `S` | Code that could be a security risk, such as running a program or opening an address: the rules of Bandit |
| `ANN` | Functions without [type hints](#type-hints) |
| `FA` | Type hints that would fail in Python 3.8 |

They're in `pyproject.toml`, under `[tool.ruff]`. It's also told that the code has to work with Python 3.8.

**Exceptions:** some security rules warn about code that's safe here. Each exception says why:

- In a line, with `# noqa: <rule> (reason)`, such as the random numbers of the grass, which only have to give the same pattern every time.
- For a whole file, in `[tool.ruff.lint.per-file-ignores]`: starting programs in the four files that do it (always a list, never with a shell, which the [security tests](tests.md) check too), and `assert` in the tests, as it's how pytest checks.
- Ruff also checks the scripts of the skills (`.claude/skills/`) and the hooks (`.claude/hooks/`). Starting git, uv and Python is what they're for, always from fixed lists, so `S603` and `S607` are off for them (and `assert` in the skills, which check that a scratch copy runs its own `app/`). Vulture only looks at `app/`.

## Type hints

Each function says what it takes and what it gives back (PEP 484), so tools can find values of the wrong type:

```python
def run_name(folder: str | None = None) -> str:
```

- **Python 3.8:** every file with hints starts with `from __future__ import annotations`. Python then keeps the hints as text, so the newer forms such as `list[str]` and `str | None` work in 3.8 too. Ruff's `FA` rules check it.
- **`Any`** is used for what comes from the JSON files, which can hold anything.
- **Every function** has them, except in the tests. Ruff's `ANN` rules check it.
- **`__main__.py`** doesn't have the `__future__` line: it checks the version of Python first, and an older Python would fail on that line before it could say so. Its hints are simple enough not to need it.

The types used in several places have a name:

| Name | What it is | Where |
|---|---|---|
| `Row` | A row of a list: Pokémon 1, Nickname, Pokémon 2, Location (and Leader in `gym_list.xlsx`) | `core/pairs.py` |
| `Config` | The content of `run_config.json` | `run/run_config.py` |
| `Leader` | (gym number, name). The Elite Four has no number | `run/run_config.py` |
| `Color`, `Point` | A colour as numbers, and a point of an image | `imaging.py` |
| `Font` | A font of Pillow | `rendering/text.py` |

## Dead code

[Vulture](https://github.com/jendrikseipp/vulture) finds functions, variables and imports that nothing uses. If there's none, it says nothing. Its settings are in `pyproject.toml`, under `[tool.vulture]`:

- It leaves out the tests, as pytest finds them by their name.
- `ignore_names` holds the names that seem unused but aren't, such as `freeze_panes`, which the program sets and openpyxl reads. Add one there only after checking it.

A function that only the tests use counts as dead code: the program doesn't need it.

## What it doesn't check

- **Docstrings:** a function has one when its name doesn't explain enough.
- **Format:** Ruff can also rewrite the files with its own format (`ruff format`), but it isn't used here: it would change almost every file.
- **That the program works:** the [tests](tests.md) do that.

Ruff and Vulture are in the group `lint` of the [packages](packages.md). The program never installs it or offers it.
