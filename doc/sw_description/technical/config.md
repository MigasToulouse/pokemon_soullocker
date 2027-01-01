# Settings: `app/config.json`

`config.json` sits inside the `app/` package. It holds **every fixed value** the program uses: paths, file names, URLs and render style. The games are in `app/static/data/games.json` (see [Game data](game-data.md)). Changing a folder, a download source or a game's leaders means editing these files, not the code.

- `app/core/settings.py` loads it once and exposes its values as constants to the rest of the program.
- Keys that start with `_` (e.g. `"_comment"`) are notes for whoever edits the file. The program ignores them.
- All paths are relative to the project folder and use `/`. They work on any operating system.

It's split into sections:

| Section | Contents |
|---|---|
| `paths` | The folders that don't depend on the run, including `.venv` and the shared Pokémon images (see [Folders](folders.md)). |
| `run_paths` | The folder of a run, `{name}_run_generated`, and the ones inside it. `app/core/paths.py` works out the complete paths. |
| `files` | File names and name patterns, e.g. `gym{number}_{name}.png` (a leader's sprite), `{game}_trainer_{gender}.png`, `run_config.json`, both list names. |
| `lists` | The column headers of `pokemon_list.xlsx` and `gym_list.xlsx`. |
| `outputs` | Names of the output images. |
| `dependencies` | Python packages, as `required`, `optional` and `docs` (the website of the documentation) lists. Each entry maps the package to the module it provides, to check if it's there. Their versions are in `pyproject.toml` (see [Packages](../setup/packages.md)). |
| `git_hook` | The git hook that `init` and `install_dependencies` offer: the `.git` folder, `.pre-commit-config.yaml`, the hook's path, the text that tells it's pre-commit's (`marker`) and the command run after uv (see [Checks before a commit](../setup/checks.md)). |
| `static_images` | Images that don't depend on the game (Poké Ball, Pokémon Center, tombstone, Unown "?", missed encounter, the medal of a tribute, the soul overdrive spheres): their file names in `app/static/images`. They come with the program and are never downloaded. |
| `urls` | Download sources: PokeAPI, the PokeAPI sprite repository, Serebii trainer renders (`render_names` holds the names it writes differently), Pokémon Showdown trainer sprites, and the User-Agent sent with every request. |
| `downloads` | Download settings, e.g. how many sprites are downloaded in parallel. |
| `generations` | The total number of Pokémon when a run includes generations 1..N, e.g. `"3": 386`. |
| `style` | Sizes and colours of the generated images. For a pair in soul overdrive: `overdrive_w` and `overdrive_h` (the most its image above the nickname takes), `overdrive_outline` (the thickness of the line around its Pokémon, `0` = no line) and `overdrive_glow` (the glow around it), and in `colors`, `overdrive_violet` (its nickname) and `overdrive_outline` (the line around Pokémon 1 and Pokémon 2). |
| `limits` | The maximum team size (6), the range of the level cap (1 to 100), the size of the log and the length of a name that becomes a folder (50 characters: the romhack, the run and the history). |
| `location_fixes` | Corrections for misspelled places in the Nuzlocke Tracker data, used when `location_encounters.json` is made again. |
