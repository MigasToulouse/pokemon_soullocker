# ToDo List

- Elite four team full description by reading images
- Run statistics
  - Top 3 most powerful Pokémon, by their base stat total (BST)
  - Most used Pokémon
  - Number of dead Pokémon
  - Number of tributed Pokémon (with the tributes clause)
  - Tributes chosen by each player, and drawn at random
  - Number of missed Pokémon
  - Number of captured Pokémon
  - Number of missed encounters (maybe on the encounters map)
  - Most used Pokémon types
  - Type coverage of the Elite Four team (attacks and types)
  - Worst gym (most deaths)
  - Average Pokémon per gym
- Pyright and GitHub Actions, from the [plan](#plan)
- Improve efficiency
  - Make static images (backgrounds, headers, banners...) once and reuse them, so the modes do less work when they output images
- Start front-end
- Best moments, based on videos.
- Defeat: the feature for a lost gym, and its image (the counterpart of gym_finish's Victory!)
- Make `doc/examples/summary.png` again from a whole run of X: its gym images still have the old banner, without Get Ready!, the Poké Ball over the medal or the end images of gym_finish
- Review the content and the images of the website: some example images don't show every case they explain
- Run states diagram to vertical view

## Maps of encounters mode

### Positions to check

- Sword and Shield: Rock Peak Ruins and Iron Ruins, at the two entrances of Giant's Bed, which could be swapped
- Alola: Melemele Meadow, Seaward Cave, Verdant Cavern, Ruins of Conflict, Diglett's Tunnel and Dividing Peak Tunnel
- Scarlet and Violet: where Glaseado Mountain is split into North and South, now a straight line just below Montenevera
- Scarlet and Violet: the four Paldean Seas, only a patch of sea near each coast

## Testing tools and structure

### Plan

Only the tools that find problems the others can't. Each step is useful by itself:

1. **Ruff:** done, with its security rules (`S`), which make Bandit unnecessary.
2. **pytest:** done. Four types of test, with reports and coverage, in `app/testing` (see `setup/tests.md`).
3. **GitHub Actions:** run everything on each push, also on Linux and macOS, where the program hasn't been tested.
4. **Pyright:** start with its `basic` level. The type hints are already in every function, checked by Ruff (`ANN`, `FA`).

- **Vulture:** done, it finds dead code.
- **Now and then:** pip-audit.
- **Not needed:** a formatter, which would rewrite almost every file, and pre-commit, as GitHub Actions does its job.

### Tools to choose from

The ones most used in professional Python projects:

| Type | What it does | Most used | Others | In this project |
|---|---|---|---|---|
| Linter | Finds mistakes, unused code and bad style | Ruff | Flake8, Pylint | Ruff |
| Formatter | Rewrites the code in one fixed format | Ruff format, Black | isort (only imports) | No |
| Type checker | Checks that values are of the right type | Pyright | mypy, ty, Pyrefly | Not yet: Pyright is the one chosen |
| Tests | Run the tests and measure how much of the code they go through | pytest, pytest-cov | unittest, coverage.py | pytest, pytest-cov, pytest-html |
| Security | Finds risky code, or packages with known problems | Bandit (Ruff has many of its rules), pip-audit | Semgrep, CodeQL | Ruff's `S` rules |
| Dead code | Finds functions nobody uses | Vulture | | Vulture |
| Automation | Runs all of these by itself | pre-commit, GitHub Actions | | No |

### Standards

| Standard | What it's about | In this project |
|---|---|---|
| PEP 8 | Code style | Yes, with lines of up to 120 characters |
| PEP 257 | How to write docstrings, usually with the Google or NumPy style | Not checked |
| PEP 484 | Type hints | Yes, in every function |
| PEP 621 | The project's details in `pyproject.toml` | Yes |
| Google Python Style Guide | A complete guide that many companies follow or adapt | No |
