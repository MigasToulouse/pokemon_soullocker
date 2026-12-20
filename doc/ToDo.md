# ToDo List

- Elite four team full description by reading images
- Run statistics
- Design the testing tools and structure: which [tools](#tools-to-choose-from) to use, what to test and how to organise it
- Create tests and reports -> Check for bugs, dead code and code coverage.
- Improve efficiency
- Start front-end
- Best moments, based on videos.

## Maps of encounters mode

### Positions to check

- Sword and Shield: Rock Peak Ruins and Iron Ruins, at the two entrances of Giant's Bed, which could be swapped
- Alola: Melemele Meadow, Seaward Cave, Verdant Cavern, Ruins of Conflict, Diglett's Tunnel and Dividing Peak Tunnel
- Scarlet and Violet: where Glaseado Mountain is split into North and South, now a straight line just below Montenevera
- Scarlet and Violet: the four Paldean Seas, only a patch of sea near each coast

## Testing tools and structure

### Plan

Only the tools that find problems the others can't. Each step is useful by itself:

1. **Ruff**, already in use: add its security rules (`S`), which make Bandit unnecessary.
2. **pytest:** decide what to test, starting with the rules of the run and with `reset`, because it deletes folders.
3. **GitHub Actions:** run everything on each push, also on Linux and macOS, where the program hasn't been tested.
4. **Pyright:** start with its `basic` level, and add type hints one folder at a time, starting with `core/`.

- **Now and then:** Vulture before a big change, and pip-audit.
- **Not needed:** a formatter, which would rewrite almost every file, and pre-commit, as GitHub Actions does its job.

### Tools to choose from

The ones most used in professional Python projects:

| Type | What it does | Most used | Others | In this project |
|---|---|---|---|---|
| Linter | Finds mistakes, unused code and bad style | Ruff | Flake8, Pylint | Ruff |
| Formatter | Rewrites the code in one fixed format | Ruff format, Black | isort (only imports) | No |
| Type checker | Checks that values are of the right type | Pyright | mypy, ty, Pyrefly | Not yet: Pyright is the one chosen |
| Security | Finds risky code, or packages with known problems | Bandit (Ruff has many of its rules), pip-audit | Semgrep, CodeQL | No |
| Dead code | Finds functions nobody uses | Vulture | | No |
| Automation | Runs all of these by itself | pre-commit, GitHub Actions | | No |

### Standards

| Standard | What it's about | In this project |
|---|---|---|
| PEP 8 | Code style | Yes, with lines of up to 120 characters |
| PEP 257 | How to write docstrings, usually with the Google or NumPy style | Not checked |
| PEP 484 | Type hints | No |
| PEP 621 | The project's details in `pyproject.toml` | Yes |
| Google Python Style Guide | A complete guide that many companies follow or adapt | No |
