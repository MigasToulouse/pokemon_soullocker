# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A Python CLI (launcher `soullocke.py` + package `app/`) that renders PNG tables for a two-player Pokémon Soul Link Nuzlocke ("Soullocke"): each row is a linked pair `Pokémon 1 | Nickname | Pokémon 2 | Location`. `readme.md` is the user documentation (modes, the init steps, Excel conventions, folder layout).

## Commands

```bash
python soullocke.py init   # interactive: game, generation, both players (installs missing pip deps first)
python soullocke.py box    # all rows -> output/box.png
python soullocke.py gym    # interactive: 6 nicknames + "<n> <Leader>" -> output/gyms/gym<n>_<Leader>.png
python soullocke.py reset  # interactive: deletes resources/ and output/, optionally keeping run_data/ and output/ in backups/
```

There are no tests, linter, build step or offline mode: every mode can download.
- `box` and `gym` exit unless `resources/run_data/run_config.json` exists.
- `init` stops if `resources/` or `output/` exists (`cli.check_no_run`): `reset` has to be run first.
- `init`, `gym`, `reset`, and running with no mode read from stdin, so drive them with piped input. For example, `printf 'Emerald\n1\nboy\nA\ngirl\nB\n' | python soullocke.py init`. Generation 1 keeps the sprite download short.
- Test in a scratch folder holding a copy of `soullocke.py` and `app/`. All paths resolve from the package's parent folder, so the copy gets its own `resources/`.

## Architecture

- **`soullocke.py` (project root)** is a thin launcher for non-technical users:
  - It checks for Python 3.8+, puts the project folder on `sys.path` and calls `app.cli.main()`.
  - When started without a mode (menu or double-click), it pauses before closing and shows errors instead of losing them.
  - `python -m app` (`app/__main__.py`) is equivalent.

- **`app/config.json`** is the single source of every path, file name, URL, dependency, generation count, render style value and game's data.
  - `app/settings.py` loads it with the stdlib only and exposes constants. Other modules import those constants and never read the JSON directly.
  - Keys starting with `_` are comments.
  - Each game entry holds:
    - the trainer characters, plus their Showdown `trainer_tags`, which are sprite variants and not generations;
    - `generation`, the default offered by `init`: the generation of the Pokémon that can be caught, so remakes have the original game's (FireRed = 1);
    - `route_file` and `pokeapi_version` for fetching locations;
    - `gyms`, `elite_four` and `champion`.
  - A gym entry may be `{"name", "sprites": [...]}`, which is composed into one image.
- **Dependency bootstrap:** `cli.main` calls `dependencies.ensure()`, which pip-installs any missing `config.dependencies.required`. Only after that does it import the modules that need Pillow or openpyxl. Keep `settings`, `dependencies`, `pairs` and `cli`'s top-level imports free of third-party packages.
- **`initialize.py`** is the ordered `init` flow, documented in its module docstring and in `readme.md`. `run_config.json` is written last and holds everything later modes need: game, generations, players, leader images and the Elite Four.
- **`reset.py`** removes only `paths.resources` and `paths.output`, after a typed confirmation. The optional backup keeps `run_data` and `output` as a record of the run; restoring it isn't supported. `check_folders` refuses paths that would remove the program or anything outside the project.
- **`data/`** reads, creates or updates files.
  - `lists.py` handles both Excel lists. `retry_if_locked` asks the user to close the file and retries; rendering uses it for the output image too.
  - `run_config.py` handles `run_config.json`.
  - `assets.py` covers:
    - Pokémon sprites, saved by species slug (shinies in `sprites/shiny` as `<slug>_shiny.png`) with ids cached in `sprites/pokemon/pokedex.json` (falling back to the PokeAPI `/pokemon/` endpoint for forms);
    - Showdown trainer and leader sprites, picked from Showdown's sprite index: the game's tags first, then the bare name, then any variant;
    - the Elite Four composite;
    - greyscale sprites of dead Pokémon, made once and cached in `sprites/cemetery`;
    - static images, which are committed in `app/static_im` and never downloaded.
  - `locations.py` uses nuzlocke.data and falls back to PokeAPI.
  - `web.py` makes all HTTP requests.
- **`imaging.py`** holds the image operations shared by `data` and `rendering`: background removal, `fit` and `compose_row`.
- **`rendering/`:** `table.render(rows, output_name, leader=None)` draws both modes, and gym mode adds `vs_banner`. Style values come from `config.json`.
- **`pairs.py`** holds the nickname-column conventions: a trailing `+` means dead and `MISSED` means a missed encounter (drawn with `missed.png`). An empty or `?` Pokémon cell is drawn as Unown "?", while `Unown` is a normal sprite. Rendering treats a `*` suffix as shiny and adds stars (`rendering/sparkles.py`).
- `resources/` and `output/` (rendered images) and `backups/` (old runs) are runtime output and are gitignored.

## Planned direction

`doc/Ideas.md` lists upcoming features. One still open: render a captured Unown with its real letter instead of always "A".
