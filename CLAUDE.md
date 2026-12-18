# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A Python CLI (launcher `soullocke.py` + package `app/`) that renders PNG tables for a two-player Pokémon Soul Link Nuzlocke ("Soullocke"): each row is a linked pair `Pokémon 1 | Nickname | Pokémon 2 | Location`. `readme.md` is the user documentation (modes, the init steps, Excel conventions, folder layout).

## Commands

```bash
python soullocke.py init   # interactive: game, generation, both players (installs missing pip deps first)
python soullocke.py box    # interactive: level cap; all rows -> output/box.png
python soullocke.py gym    # interactive: 6 nicknames + "<n> <Leader>" -> output/gyms/gym<n>_<Leader>.png
python soullocke.py encounters  # rows missing a Pokémon -> output/encounters_left.png
python soullocke.py reset  # interactive: deletes resources/ and output/, optionally keeping run_data/ and output/ in backups/
```

There are no tests, linter, build step or offline mode: every mode can download.
- `box`, `gym` and `encounters` exit unless `resources/run_data/run_config.json` exists.
- `init` stops if `resources/` or `output/` exists (`cli.check_no_run`): `reset` has to be run first.
- `init`, `box` (level cap), `gym`, `reset`, and running with no mode read from stdin, so drive them with piped input. For example, `printf 'Emerald\n1\nboy\nA\ngirl\nB\n' | python soullocke.py init`. Generation 1 keeps the sprite download short.
- Test in a scratch folder holding a copy of `soullocke.py` and `app/`. All paths resolve from the package's parent folder, so the copy gets its own `resources/`.

## Architecture

- **`soullocke.py` (project root)** is a thin launcher for non-technical users:
  - It checks for Python 3.8+, puts the project folder on `sys.path` and calls `app.cli.main()`.
  - When started without a mode (menu or double-click), it pauses before closing and shows errors instead of losing them.
  - `python -m app` (`app/__main__.py`) is equivalent.

- **`app/config.json`** is the single source of every path, file name, URL, dependency, generation count, render style value and game's data.
  - `app/core/settings.py` loads it with the stdlib only and exposes constants. Other modules import those constants and never read the JSON directly.
  - Keys starting with `_` are comments.
  - Each game entry holds:
    - the trainer characters, plus their Showdown `trainer_tags`, which are sprite variants and not generations;
    - `generation`, the default offered by `init`: the generation of the Pokémon that can be caught, so remakes have the original game's (FireRed = 1);
    - `route_file` and `pokeapi_version` for fetching locations;
    - `gyms`, `elite_four` and `champion`.
  - A gym entry may be `{"name", "sprites": [...]}`, which is composed into one image.
- **Layout:** imports go one way, `core <- run, imaging <- downloads <- rendering <- modes <- cli`.
- **Dependency bootstrap:** `cli.main` calls `core.dependencies.ensure()`, which pip-installs any missing `config.dependencies.required`. Only after that does it import `modes.<mode>` and call its `run()`. Everything in `core/` and `cli.py`'s imports must stay standard-library only; that's why `cli.check_no_run` lives in `cli.py` and not in `modes/init.py`.
- **`core/`** (standard library only): `settings`, `dependencies`, `naming`, `progress`, `web` (makes all HTTP requests), `files` (`rel` for paths in messages; `retry_if_locked` asks the user to close a locked file or folder and retries, used for the lists, the output image and reset's moves) and `pairs`.
- **`core/pairs.py`** holds the nickname-column conventions: a trailing `+` means dead and `MISSED` means a missed encounter (drawn with `missed.png`). An empty or `?` Pokémon cell is drawn as Unown "?" (blank in encounters mode), while `Unown` is a normal sprite. Rendering treats a `*` suffix as shiny and adds stars (`rendering/sparkles.py`).
- **`modes/`** has one module per mode, each exposing `run()`.
  - `init.py` is the ordered `init` flow, documented in its module docstring and in `readme.md`. It asks every question first, then creates the folders and downloads unattended: don't add questions after that point. `run_config.json` is written last and holds everything later modes need: game, generations, players, leader images and the Elite Four.
  - `box.py` and `gym.py` load the run config and the list, then call `rendering.render`; `gym.py` also asks for the nicknames and the leader. `box.py` asks for the level cap, keeps it as `level_cap` in `run_config.json` (the only key written after `init`) and passes it as `render(title=...)`.
  - `encounters.py` draws the rows where either Pokémon cell is empty or `?`, with or without a nickname (`load_rows(need_nickname=False)`), except `MISSED` ones. Missing Pokémon are left blank (`render(draw_unknown=False)`). With none left it makes no image.
  - `reset.py` removes only `paths.resources` and `paths.output`, after a typed confirmation. The optional backup keeps `run_data` and `output` as a record of the run; restoring it isn't supported. `check_folders` refuses paths that would remove the program or anything outside the project.
- **`run/`** holds the run's own files: `lists.py` (both Excel lists) and `run_config.py` (`run_config.json`).
- **`downloads/`** holds everything fetched from outside and cached in `resources/`:
  - `pokemon.py`: Pokémon sprites, saved by species slug (shinies in `sprites/shiny` as `<slug>_shiny.png`) with ids cached in `sprites/pokemon/pokedex.json` (falling back to the PokeAPI `/pokemon/` endpoint for forms), plus greyscale sprites of dead Pokémon, made once and cached in `sprites/cemetery`;
  - `showdown.py`: Showdown trainer sprites, picked from Showdown's sprite index: the game's tags first, then the bare name, then any variant;
  - `leaders.py`: gym leaders and the Elite Four composite;
  - `locations.py`: uses nuzlocke.data and falls back to PokeAPI;
  - `static.py`: static images, which are committed in `app/static_im` and never downloaded.
- **`imaging.py`** holds the image operations shared by `downloads` and `rendering`: background removal, `fit` and `compose_row`. It stays at the top level because `rendering` imports `downloads`.
- **`rendering/`:** `table.render(rows, output_name, leader=None, draw_unknown=True, title=None)` draws the box, gym and encounters images, and gym mode adds `vs_banner`. Style values come from `config.json`.
- `resources/` and `output/` (rendered images) and `backups/` (old runs) are runtime output and are gitignored.

## Planned direction

`doc/Ideas.md` lists upcoming features. One still open: render a captured Unown with its real letter instead of always "A".
