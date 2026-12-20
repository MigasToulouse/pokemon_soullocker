# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A Python CLI (package `app/` + one launcher per system) that renders PNG tables for a two-player Pokémon Soul Link Nuzlocke ("Soullocke"): each row is a linked pair `Pokémon 1 | Nickname | Pokémon 2 | Location`. `readme.md` is the guide for players (no requirements there: they are in `setup/requirements.md`). Its example images are in `doc/examples/`, made with the program and all of them 1700 px high and shown at the same height (the `width` of each in the readme): make them again if the design changes. `doc/README.md` is the home of the website: what a Soullocke is and an index of every section, without long explanations: `doc/sw_description/` holds `setup/` (uv, `.venv`, packages), `functional/` (what each mode does, one file per topic) and `technical/` (architecture, launcher, folders, config and data files), with Mermaid diagrams in the document they explain. Keep them in step with the code. `doc/doc_site/` makes their HTML version with MkDocs (`build_docsite`; output in `doc/doc_site/site/`, which is committed so `documentation.html` in the root works after a download: build it again and commit it with every change to the documentation); a new document has to be added to the `nav` of its `mkdocs.yml`.

## Commands

```bash
python -m app init_run   # interactive: game, generation, both players
python -m app box    # interactive: level cap; all rows -> <run>/images/box.png
python -m app gym    # interactive: leader, then 1-6 nicknames -> gym_list.xlsx + <run>/images/gyms/gym<n>_<Leader>.png
python -m app encounters  # rows missing a Pokémon -> <run>/images/encounters_left.png
python -m app switch_run [name]  # interactive without a name: changes the active run
python -m app reset  # interactive: deletes <run>/, optionally keeping run_data/ and images/ in history/
python -m app init                  # command: creates .venv/ and installs the packages (first time)
python -m app install_dependencies  # command: only the packages; asks before the optional and docs ones
python -m app build_docsite         # command: HTML of the documentation, with MkDocs
```

With uv: `uv run <mode or command>`, and `uv run soullocker` for the menu. They are the `[project.scripts]` of `pyproject.toml`, all calling `app.__main__.script`: add new modes and commands there too. `uv run` creates `.venv/` and installs the required packages and the project (editable) by itself. With `.venv/` activated, the modes and `soullocker` also work as bare names; `script` refuses commands there (no `UV` variable), on purpose.

There are no tests, linter, build step or offline mode: every mode can download.
- `box`, `gym` and `encounters` exit unless `<run>/resources/run_data/run_config.json` exists. `<run>` is `{romhack or base game}_run_generated`, in the project folder.
- There can be several `*_run_generated/`. The modes work on the active one (`paths.active_run`: the only one, or the one in `.active_run`, written by `init_run` and `switch_run`); `cli.check_active` stops if there are several and none is chosen.
- `init_run`, `box` (level cap), `gym`, `reset`, and running with no mode read from stdin, so drive them with piped input. For example, `printf 'Emerald\n\n1\nno\nmax\nboy\nA\ngirl\nB\n' | python -m app init_run`. Generation 1 keeps the sprite download short. Always give the mode as an argument when piping: from the menu, the first process may swallow the answers meant for the one in `.venv/`.
- Test in a scratch folder holding a copy of `app/`, and run it from there. All paths resolve from the package's parent folder, so the copy gets its own run.

## Architecture

- **Launchers (project root):** `soullocker_windows.bat` (Windows), `soullocker_linux` and `soullocker_macos` (sh, executable in git, LF) only go to the project folder, find Python and run `python -m app --launcher` with their arguments. With `--launcher`, `cli.main` runs `init` first unless `.venv/` works and has the required packages (`environment.ready`), and with no arguments it goes to `init_run` if there's no run, or to the menu.
- **`app/__main__.py`** is the entry point they share: checks for Python 3.8+, calls `app.cli.main()`, shows errors instead of losing them and, when started without a mode (menu or double-click), pauses before closing.

- **`app/config.json`** is the single source of every path, file name, URL, dependency, generation count, limit and render style value. The games are in `app/static/data/games.json`.
  - `app/core/settings.py` loads both with the stdlib only and exposes constants. Other modules import those constants and never read the JSON directly.
  - Keys starting with `_` are comments.
  - Each game entry holds:
    - the trainer characters, plus their Showdown `trainer_tags`, which are sprite variants and not generations, and `renders` (3D renders instead of sprites);
    - `generation`, the default offered by `init_run`: the generation of the Pokémon that can be caught, so remakes have the original game's (FireRed = 1);
    - `gyms`, `elite_four` and `champion`, plus `elite_four_after` when the Elite Four isn't last (the Johto games) and `elite_four_name` when the game calls it something else (Champion Cup in Sword/Shield). Runs use the name saved in `run_config.json` (the leader whose `number` is `null`); code comments say Elite Four for all.
  - A gym entry is `{"name", "medal"}`, plus `"sprites": [...]` when several leaders are composed into one image.
  - Paired versions use `same_as` (e.g. Blue = Red) and only hold what differs; `settings.GAMES` has them completed.
- **`app/static/`** comes with the program. `core/static.py` reads it. Only `init_run` writes there, and only `leaders_levels.json` or `location_encounters.json` when missing (`games.json` can't be rebuilt): `downloads/static_data.py` makes it again for every game, identical to the committed one (check this after changing either).
  - `images/`: `config.static_images`.
  - `data/leaders_levels.json`: `{game: {leader: {min, max}}}`, with the Elite Four as one leader. The names must match the game's `gyms` and `elite_four_name`.
  - `data/location_encounters.json`: `{game: [locations where Pokémon can be obtained, in play order]}`.
  - A new game in `games.json` needs an entry in both other files, plus `route_file` and `league_file` (and `level_fixes` where the source is wrong). `init_run` looks them up after the questions.
- **Layout:** imports go one way, `core <- run, imaging <- downloads <- rendering <- modes <- cli`, and `core <- commands <- cli`.
- **`.venv/` (`core/environment.py`):** everything runs with its Python. `cli.main` picks the mode or command with any Python and runs it again in `.venv/`. In the program, only the command `init` creates it (`uv run` does too); anything else stops and points to `init`. So a test copy needs its own (`init`), or a copy of one.
- **`core/terminal.py`:** at the end of `init`, offers to add two lines to the user's shell settings (PowerShell profiles, `.bashrc`, `.zshrc`...) that activate `.venv/` in terminals opened in the project. Only with a yes, only appending. If a PowerShell has the default `Restricted` policy, it first asks to set `RemoteSigned` for the current user; a policy set on purpose is never changed. Never test it on the real files: replace `_powershell`/`_files` with fakes.
- **Packages are managed with uv:** `pyproject.toml` (required ones, and the groups `optional` and `docs`) and `uv.lock`, installed with `uv sync --frozen --inexact` (`environment.sync`). uv is the system's, if it's in `required-version` (`pyproject.toml`), or a copy of exactly `config.dependencies.uv_version` put in `.venv/`: change both and the `uv_build` range together. `config.dependencies` repeats the names with their modules, for the checks: change both, then `uv lock`. The root `readme.md` must not mention uv.
- **Dependency bootstrap:** `cli.main` then calls `core.dependencies.check()` with the packages needed (`config.dependencies`: `required` for every mode, `cli.COMMAND_PACKAGES` for commands), which stops and points to `install_dependencies` if any is missing. Only `init` and `install_dependencies` install packages. Only after that does it import `modes.<name>` or `commands.<name>` and call its `run()`. `commands/init.py` and `commands/install_dependencies.py` must stay standard-library only too. Everything in `core/` and `cli.py`'s imports must stay standard-library only.
- **`core/paths.py`:** every path of the run. They depend on its name, so use `paths.X` through the module and never import the names: `init_run` sets them with `paths.use(name)` after the questions. When the program starts they point to the `*_run_generated/` there is, or to a folder that doesn't exist.
- **`core/`** (standard library only): `settings`, `paths`, `environment`, `terminal`, `dependencies`, `naming`, `prompts` (yes/no questions, lists in columns), `progress`, `web` (makes all HTTP requests), `files` (`rel` for paths in messages; `retry_if_locked` asks the user to close a locked file or folder and retries, used for the lists, the output image and reset's moves) `pairs` and `static` (the files in `app/static`).
- **`core/pairs.py`** holds the nickname-column conventions: a trailing `+` means dead and `MISSED` means a missed encounter (drawn with `missed.png`). An empty or `?` Pokémon cell is drawn as Unown "?" (blank in encounters mode), while `Unown` is a normal sprite. Rendering treats a `*` suffix as shiny and adds stars (`rendering/sparkles.py`).
- **`commands/`** (`init`, `install_dependencies`, `build_docsite`) looks after the program itself and never touches the run. Same shape as `modes/`: one module each, with `run()`. `cli.MODES` and `cli.COMMANDS` list them for the menu.
- **`modes/`** has one module per mode, each exposing `run()`.
  - `init_run.py` is the ordered `init_run` flow, documented in its module docstring and in `doc/sw_description/functional/init_run.md`. It asks every question first, then creates the folders and downloads unattended: don't add questions after that point. `run_config.json` is written last and holds everything later modes need: base game, `romhack_name` (or `null`), generations, players, `rules` (`winners_banned`; `upper_cap`: cap = max or min), `progress` (`level_cap` from box, `winners` from gym: nicknames) and `leaders` in the order they're fought, each with `number`, `name`, `levels` ({min, max}) and `image`. The Elite Four is the leader with `number: null`, plus `members` and `champion`. `run_config.load` refuses files without this structure.
  - `box.py` and `gym.py` load the run config and the list, then call `rendering.render`. `box.py` asks for the level cap (default: `levels` of `lists.next_leader`, by `upper_cap`, else the saved cap), keeps it as `progress.level_cap` in `run_config.json` and passes it as `render(level_cap=...)`.
  - `gym.py` asks for the leader first (default: `lists.next_leader`, the first one without a saved team; with none left it warns and stops), then the team, because the banned winners depend on the leader: its own saved team is being replaced, so it isn't banned. It saves the team before rendering and recomputes `winners` from `gym_list.xlsx`, which is the source of truth. `run_config.leader_order` gives the order; the Elite Four is the entry whose number is `None`.
  - `encounters.py` draws the rows where either Pokémon cell is empty or `?`, with or without a nickname (`load_rows(need_nickname=False)`), except `MISSED` ones. Missing Pokémon are left blank (`render(draw_unknown=False)`). With none left it makes no image.
  - `switch_run.py` shows the runs and changes the active one; its `run(*words)` takes the run's name from the command line. It isn't called `switch` because that's a PowerShell keyword.
  - `reset.py` removes only the folder of the active run, and `shared_sprites/` if the user asks, after a typed confirmation. The optional copy in `history/` (`{date}_{name}_history`, by default with the run's name; not called a backup, so nobody expects to play from it) keeps `run_data`, `images` and anything the user put in that folder, as a record of the run; restoring it isn't supported. `check_folder` refuses paths that would remove the program or anything outside the project.
- **`run/`** holds the run's own files: `lists.py` (both Excel lists; `gym_list.xlsx` has `GYM_SIZE` rows per leader, added by `init_run` only and found by the Leader column; gym mode stops if any are missing; `pokemon_list.xlsx` has a drop-down list in the Pokémon cells, fed by the hidden sheet `Pokemon`, so the list itself must stay the first sheet) and `run_config.py` (`run_config.json`).
- **`downloads/`** holds everything fetched from outside and cached in `<run>/resources/`, or in `shared_sprites/` the Pokémon, which every run uses and `reset` only deletes if asked. Save cached files with `files.save_whole`, so an interruption never leaves half a file:
  - `pokemon.py`: Pokémon sprites, saved by species slug (shinies in `shared_sprites/shiny` as `<slug>_shiny.png`) with ids cached in `shared_sprites/pokemon/pokedex.json` (falling back to the PokeAPI `/pokemon/` endpoint for forms), plus greyscale sprites of dead Pokémon, made once and cached in `shared_sprites/cemetery`;
  - `trainers.py`: `download_trainer(game, name, dest)`. Games with `renders: true` (X/Y on) use Serebii's Pokémon Masters 3D renders, with the sprite as fallback. Sprites are Showdown's, picked from Showdown's sprite index: the game's tags first, then the bare name, then any variant;
  - `leaders.py`: gym leaders and the Elite Four composite;
  - `medals.py`: each gym's medal (`medal` of the gym in `games.json`), drawn as an emblem on the cut of the VS banner;
  - `static_data.py`: fallback for missing files in `app/static/data`.
- **Winners:** banning them (`rules.winners_banned`) is an optional rule made up for this program, off by default; the documentation must not present it as part of every run. Without it they aren't marked either: only box mode, and only with the rule, passes `progress.winners` from `run_config.json` to `render(winners=...)`, which draws them in gold (`get_winner_sprite`, cached in `shared_sprites/winners`) with `winner.png` above the nickname. Dead wins over winner.
- **`imaging.py`** holds the image operations shared by `downloads` and `rendering`: background removal, `fit`, `compose_row` (gyms with several leaders) and `compose_wheel` (Elite Four around the champion; the square result is drawn exactly over the circle of the VS banner, which is its outer circle). `fit_in_circle` keeps a leader's image strictly inside that circle. It stays at the top level because `rendering` imports `downloads`.
- **`rendering/`:** `table.render(rows, output_name, leader=None, draw_unknown=True, level_cap=None, winners=())` draws the box, gym and encounters images, always with the name of the game on top (`run_config.game_name`: the romhack's, else the base game's), and gym mode adds `vs_banner`. Style values come from `config.json`.
- `shared_sprites/`, `.active_run`, `*_run_generated/` (the run, with its rendered `images/`) and `history/` (old runs) are runtime output and are gitignored.

## Planned direction

`doc/ToDo.md` lists upcoming features or changes.
