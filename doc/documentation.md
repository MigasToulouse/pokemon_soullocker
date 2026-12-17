# Pokémon Soullocker: software documentation

> **Status:** partial. This document covers the program's entry point, `config.json`, and **Init mode**. Box mode, Gym mode, and the rendering and data modules will be added once their redefinition is finished.

## 1. Overview

Pokémon Soullocker is a Python command-line tool for a two-player **Soul Link Nuzlocke** ("Soullocke"). In this kind of run, every Pokémon one player catches is linked to the one the other player catches in the same location, and the pair lives or dies together.

The software:

1. Sets up a run: the folders, the Excel lists where the players record their pairs, and every image the run needs (**Init mode**).
2. Turns those lists into shareable images: the full box, and the team chosen for each gym (**Box** and **Gym** modes, documented later).

It needs only Python 3.8 or newer. Missing packages are installed automatically the first time it runs.

```
python soullocke.py [init | box | gym]
```

If no mode is given, the program asks for one. You can also double-click `soullocke.py`.

## 2. Entry point: `soullocke.py`

`soullocke.py` in the project folder is the **launcher**. It's the only file a user needs to run. The program itself lives in the `app/` package next to it.

### Ways to launch

| How | What happens |
|---|---|
| `python soullocke.py init` (or `box` / `gym`) | Starts that mode directly. |
| `python soullocke.py` | Asks for the mode (`init / box / gym`). |
| Double-click `soullocke.py` | Same as above, in a new window. The window stays open at the end (*Press Enter to close…*) so the messages can be read. |
| `python C:\path\to\soullocke.py box` | Works from any folder. All files are found relative to the project folder, not the current folder. |
| `python -m app <mode>` | Runs the package directly, without the launcher. This is equivalent, and useful for development. |

### What the launcher does

1. **Checks the Python version.** Python 3.8 or newer is required. Otherwise it stops and links to the download page.
2. **Makes the `app/` package importable** from wherever it's launched, then calls `app.cli.main()`.
3. **Handles the end of the run:**
   - A deliberate stop shows its message and exits with code 1. Examples: Init hasn't been run, a package install failed, or an Excel list is missing.
   - Ctrl+C, or input ending in the middle of a question, prints *Cancelled.* instead of an error.
   - An unexpected error shows the full error instead of closing the window.
   - When launched without a mode (menu or double-click), it waits for Enter before closing.

### From the launcher to the modes

| File | Role |
|---|---|
| `soullocke.py` | The launcher described above. |
| `app/__main__.py` | The same entry point for `python -m app`. It only calls `cli.main()`. |
| `app/cli.py` | Reads the mode from the command line (or asks for it) and starts that mode. |

`cli.main()` always does three things, in this order:

1. **Picks the mode:** the first `init`, `box` or `gym` argument, otherwise it asks.
2. **Checks the dependencies** (`app/dependencies.py`):
   - Missing **required** packages (`pillow`, `openpyxl`) are installed with pip.
   - In Init mode, it also offers each missing **optional** package (`rembg[cpu]`, which gives better background removal). The user can decline.
   - If any install fails, **the program stops** and prints the exact `pip install` command to run by hand.
3. **Starts the mode.** The modules that need those packages are imported only now. Box and Gym stop with a message if Init hasn't been run yet, which they detect because `run_config.json` is missing.

The settings are read before anything else, from `app/config.json`, by `app/settings.py`. That module uses only the standard library, so it works even before the dependencies are installed.

## 3. `config.json`: project settings

`config.json` sits inside the `app/` package. It holds **every fixed value** the program uses: paths, file names, URLs, game data and render style. Changing a folder, a download source or a game's leaders means editing this file, not the code.

- `settings.py` loads it once and exposes its values as constants to the rest of the program.
- Keys that start with `_` (e.g. `"_comment"`) are notes for whoever edits the file. The program ignores them.
- All paths are relative to the project folder and use `/`. They work on any operating system.

It's split into sections:

| Section | Contents |
|---|---|
| `paths` | The folders the program uses (see §4.2). |
| `files` | File names and name patterns, e.g. `gym{number}_{name}.png`, `{game}_trainer_{gender}.png`, `run_config.json`, both list names. |
| `lists` | The column headers of `pokemon_list.xlsx` and `gym_list.xlsx`. |
| `outputs` | Output images and the gym team size (6). |
| `dependencies` | Python packages, as `required` and `optional` lists. Each entry maps the pip name to the module it provides. |
| `static_images` | Images that don't depend on the game (Poké Ball, Pokémon Center, tombstone, Unown "?", missed encounter): their file names in `app/static_im`. They come with the program and are never downloaded. |
| `urls` | Download sources: PokeAPI, the PokeAPI sprite repository, Pokémon Showdown trainer sprites, the Nuzlocke Tracker route data, and the User-Agent sent with every request. |
| `downloads` | Download settings, e.g. how many sprites are downloaded in parallel. |
| `generations` | The total number of Pokémon when a run includes generations 1..N, e.g. `"3": 386`. |
| `style` | Sizes and colours of the generated images. |
| `games` | One entry for each of the 34 supported games (see below). |

### Game entries

Each game in `games` describes everything Init mode needs for that game. Emerald, for example:

```json
"emerald": {
  "name": "Emerald",
  "boy": "brendan", "girl": "may",
  "generation": 3,
  "trainer_tags": ["gen3", "gen3rs"],
  "route_file": "em", "pokeapi_version": "emerald",
  "gyms": ["Roxanne", "Brawly", "Wattson", "Flannery", "Norman", "Winona", "Tate & Liza", "Juan"],
  "elite_four": ["Sidney", "Phoebe", "Glacia", "Drake"], "champion": "Wallace"
}
```

| Field | Meaning |
|---|---|
| `name` | The name shown to the user. |
| `boy` / `girl` | The main character for each gender (the Pokémon Showdown sprite name). |
| `generation` | The generation of the Pokémon that can be caught in the game. Remakes have the original game's: FireRed/LeafGreen 1, HeartGold/SoulSilver 2, Omega Ruby/Alpha Sapphire 3, Brilliant Diamond/Shining Pearl 4. This is only the **default** offered in Init mode; the players choose how many generations their run includes. |
| `trainer_tags` | Pokémon Showdown sprite variants, tried in order, so the trainers and leaders match the game's art style. These are not generations. |
| `route_file` | The game's file in the Nuzlocke Tracker data, used for the location list. |
| `pokeapi_version` | The game's PokeAPI name, used as a fallback for locations. |
| `gyms` | The gym leaders in order: gym 1 first. A gym can also be `{"name": ..., "sprites": [...]}` to put several trainers in one image, e.g. Black/White's Cilan, Chili & Cress. |
| `elite_four`, `champion` | The trainers combined into the Elite Four image. |

Some games need special handling:
- **Sun/Moon and Ultra Sun/Ultra Moon** have no gyms. Their "gyms" are the four island kahunas.
- **Sword/Shield** has no Elite Four. Its `elite_four` holds the Champion Cup opponents, and the champion is Leon.

## 4. Init mode

```
python soullocke.py init
```

Init mode prepares a new run. It asks four questions (game, generations, and the two players) and downloads everything the later modes need. It finishes by writing `run_config.json`, the file that records the run.

### 4.1 Flow

```
 dependencies checked (cli.py)
        │
 1. Folders and lists ─── create missing folders, pokemon_list.xlsx and gym_list.xlsx
        │
 2. Game ──────────────── ask the game → download leaders + Elite Four → fill locations
        │
 3. Generations ───────── ask up to which generation → download all those Pokémon sprites
        │
 4. Players ───────────── ask gender and name of player 1 and player 2
        │
 5. Trainer sprites ───── download each player's trainer (overwrites)
        │
 6. Run config ────────── write run_config.json (always last, overwrites)
```

| Step | What happens | Rules |
|---|---|---|
| **1. Folders and lists** | Creates any missing folders (§4.2). Creates `pokemon_list.xlsx` (`Pokemon 1 \| Nickname \| Pokemon 2 \| Location`) and `gym_list.xlsx` (the same columns plus `Leader`), with the headers and, to their right, hints on how to fill in the list. | An existing list is **never overwritten**: you get a warning and the file is left untouched. |
| **2. Game** | Asks for the game. Loose names are accepted ("emerald", "Pokémon Emerald", "Omega Ruby") and it asks again until the name is recognised. Then it does three things: <br>• Downloads each gym leader as `sprites/leaders/gym<n>_<leader>.png`, e.g. `gym7_tate_and_liza.png`. <br>• Downloads the Elite Four and the champion and joins them side by side in one image, `elite_four.png`. <br>• Fills the **Location** column of `pokemon_list.xlsx`, if step 1 created it, with every place where Pokémon can be obtained (wild, gift or trade), in play order. In `gym_list.xlsx` that column stays empty. | The locations come from the Nuzlocke Tracker data. If that fails, they come from PokeAPI, with a **warning** that they aren't in play order and may include places without Pokémon. If a list is open in Excel, it asks you to close it and retries. |
| **3. Generations** | Shows the options vertically, e.g. `3 - 3rd gen (386)`, and asks for a number. Enter keeps the default, which matches the Pokémon that can be caught in the game. Remakes use the original game's generation, e.g. FireRed is 1 (151). Then it downloads every Pokémon sprite up to that generation into `sprites/pokemon`, and records each Pokémon's name and number in `pokedex.json`. | Sprites already downloaded are kept. The downloads run in parallel. Shiny sprites aren't bulk-downloaded: they're fetched the first time they're needed. |
| **4. Players** | For each player, asks the gender (`boy` or `girl`, or just `b` or `g`) and the name. | It asks again until the answer is valid. Both players may have the same gender. |
| **5. Trainer sprites** | Downloads the game's main character for each player's gender into `sprites/trainers`, as `<game>_trainer_<gender>.png`. If both players have the same gender, it's downloaded once. | Always downloaded again, **overwriting** any previous file. |
| **6. Run config** | Writes `run_data/run_config.json` (§4.4). | Always written **last** and replaces any previous run config. If Init is interrupted, no run config is written and Box and Gym won't start. |

### 4.2 Folders and files it creates

```
<project>/
├── soullocke.py                     (the launcher, §2)
├── app/                             (the program; not created by Init)
│   ├── config.json                  (settings, §3)
│   └── static_im/                   (images that come with the program)
├── resources/
│   ├── run_data/
│   │   ├── pokemon_list.xlsx        step 1, Location column filled in step 2
│   │   ├── gym_list.xlsx            step 1, headers only
│   │   └── run_config.json          step 6
│   └── sprites/
│       ├── pokemon/                 step 3: <pokemon>.png + pokedex.json
│       ├── shiny/                   (empty; <pokemon>_shiny.png, downloaded when first drawn)
│       ├── leaders/                 step 2: gym<n>_<leader>.png + elite_four.png
│       ├── trainers/                step 5: <game>_trainer_<gender>.png
│       └── cemetery/                (empty; greyscale sprites of dead Pokémon, made when first drawn)
└── output/                          (empty; Box mode saves box.png here)
    └── gyms/                        (empty; Gym mode saves its images here)
```

### 4.3 Downloads and errors

Init mode downloads from public sources:

| Source | Used for |
|---|---|
| PokeAPI | The Pokédex list, and locations as a fallback. |
| The PokeAPI sprite repository | Pokémon sprites: the Pokémon HOME render first, then the official artwork, then the game sprite. |
| Pokémon Showdown | Trainer and leader sprites. |
| The Nuzlocke Tracker data | Locations. |

How a trainer's sprite is chosen: the program reads Showdown's sprite index and picks the best match. That's the game's own art style first (`trainer_tags`), then the plain sprite, then any other version of that trainer.

How downloads are reported:
- **One self-updating line per group.** The groups are: gym leaders and Elite Four, Pokémon sprites, and trainer sprites. For example: `Pokémon sprites: 213/386 downloaded (1 failed)`.
- **Failures don't stop the run.** At the end of the group, a warning lists exactly which item failed and why, and how to provide it yourself (e.g. save your own image with that name).
- **One case does stop the program:** a failed install of a Python package (§2).

### 4.4 `run_config.json`

This file records everything Init mode chose and generated. Box and Gym modes read it instead of asking again.

| Key | Contents |
|---|---|
| `created` | Date and time of the Init run. |
| `game`, `game_name` | The game key (e.g. `emerald`) and its display name. |
| `generations`, `total_pokemon` | The generation chosen, and how many Pokémon that includes. |
| `players` | For each player: `name`, `gender`, and `image` (the trainer sprite file). |
| `leaders` | For each gym: `number`, `name`, and `image` (the file in `sprites/leaders`). |
| `elite_four` | The `members`, the `champion`, and the `image` (`elite_four.png`). |
| `lists` | The paths of both lists, which ones this run created, and where the locations came from. |

### 4.5 Running Init again

Init can be run again at any time, for example to start a new run or to change the players:

- **Kept:**
  - Existing Excel lists. You get a warning, and no locations are added to them.
  - Pokémon sprites already downloaded.
- **Overwritten:**
  - The trainer sprites.
  - The current game's leader images.
  - `run_config.json`.
- **Not removed:** leader images from a previous game stay in `sprites/leaders`. Gym mode still uses the right ones, because it reads them from `run_config.json`.

To start a run completely from scratch, delete or rename the lists in `resources/run_data` before running Init.
