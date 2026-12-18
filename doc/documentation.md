# Pokémon Soullocker: software documentation

> **Status:** partial. This document covers the program's entry point, `config.json`, and **Init mode**. Box mode, Gym mode, and the rendering and data modules will be added once their redefinition is finished.

## 1. Overview

Pokémon Soullocker is a Python command-line tool for a two-player **Soul Link Nuzlocke** ("Soullocke"). In this kind of run, every Pokémon one player catches is linked to the one the other player catches in the same location, and the pair lives or dies together.

The software:

1. Sets up a run: the folders, the Excel lists where the players record their pairs, and every image the run needs (**Init mode**).
2. Turns those lists into shareable images: the full box, and the team chosen for each gym (**Box** and **Gym** modes, documented later).

It needs only Python 3.8 or newer. Missing packages are installed automatically the first time it runs.

```
python soullocke.py [init | box | gym | encounters | reset]
```

If no mode is given, the program asks for one. You can also double-click `soullocke.py`.

## 2. Entry point: `soullocke.py`

`soullocke.py` in the project folder is the **launcher**. It's the only file a user needs to run. The program itself lives in the `app/` package next to it.

### Ways to launch

| How | What happens |
|---|---|
| `python soullocke.py init` (or `box` / `gym` / `encounters` / `reset`) | Starts that mode directly. |
| `python soullocke.py` | Asks for the mode (`init / box / gym / encounters / reset`). |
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
| `app/modes/` | One module per mode (`init.py`, `box.py`, `gym.py`, `encounters.py`, `reset.py`), each with a `run()` function. |

`cli.main()` always does three things, in this order:

1. **Picks the mode:** the first `init`, `box`, `gym`, `encounters` or `reset` argument, otherwise it asks.
2. **Checks the dependencies** (`app/core/dependencies.py`):
   - Missing **required** packages (`pillow`, `openpyxl`) are installed with pip.
   - In Init mode, it also offers each missing **optional** package (`rembg[cpu]`, which gives better background removal). The user can decline.
   - If any install fails, **the program stops** and prints the exact `pip install` command to run by hand.
3. **Starts the mode:** imports `app/modes/<mode>.py` and calls its `run()`. The modules that need those packages are imported only now. Box, Gym and Encounters stop with a message if Init hasn't been run yet, which they detect because `run_config.json` is missing.

The settings are read before anything else, from `app/config.json` and `app/static/data/games.json`, by `app/core/settings.py`. Everything in `app/core/` uses only the standard library, so it works even before the dependencies are installed.

## 3. `config.json`: project settings

`config.json` sits inside the `app/` package. It holds **every fixed value** the program uses: paths, file names, URLs and render style. The games are in `app/static/data/games.json`. Changing a folder, a download source or a game's leaders means editing these files, not the code.

- `core/settings.py` loads it once and exposes its values as constants to the rest of the program.
- Keys that start with `_` (e.g. `"_comment"`) are notes for whoever edits the file. The program ignores them.
- All paths are relative to the project folder and use `/`. They work on any operating system.

It's split into sections:

| Section | Contents |
|---|---|
| `paths` | The folders the program uses (see §4.2). |
| `files` | File names and name patterns, e.g. `gym{number}_{name}.png`, `{game}_trainer_{gender}.png`, `run_config.json`, both list names. |
| `lists` | The column headers of `pokemon_list.xlsx` and `gym_list.xlsx`. |
| `outputs` | Names of the output images. |
| `dependencies` | Python packages, as `required` and `optional` lists. Each entry maps the pip name to the module it provides. |
| `static_images` | Images that don't depend on the game (Poké Ball, Pokémon Center, tombstone, Unown "?", missed encounter, winner): their file names in `app/static/images`. They come with the program and are never downloaded. |
| `urls` | Download sources: PokeAPI, the PokeAPI sprite repository, Serebii trainer renders (`render_names` holds the names it writes differently), Pokémon Showdown trainer sprites, and the User-Agent sent with every request. |
| `downloads` | Download settings, e.g. how many sprites are downloaded in parallel. |
| `generations` | The total number of Pokémon when a run includes generations 1..N, e.g. `"3": 386`. |
| `style` | Sizes and colours of the generated images. |
| `limits` | The maximum team size (6) and the range of the level cap (1 to 100). |
| `location_fixes` | Corrections for misspelled places in the Nuzlocke Tracker data, used when `location_encounters.json` is made again. |

### Game entries: `games.json`

`app/static/data/games.json` has one entry for each of the 34 supported games, with everything Init mode needs for it. Emerald, for example:

```json
"emerald": {
  "name": "Emerald", "generation": 3,
  "boy": "brendan", "girl": "may",
  "trainer_tags": ["gen3", "gen3rs"],
  "gyms": [
    {"name": "Roxanne", "medal": "badges/17"},
    ...
    {"name": "Juan", "medal": "badges/24"}
  ],
  "elite_four": ["Sidney", "Phoebe", "Glacia", "Drake"], "champion": "Wallace",
  "route_file": "em", "league_file": "em"
}
```

Paired versions only say what's different: `"sapphire": {"same_as": "ruby", "name": "Sapphire", "route_file": "saph"}`.

| Field | Meaning |
|---|---|
| `name` | The name shown to the user. |
| `same_as` | Another game whose data this one has, except for the fields written here. That game can't have a `same_as` itself. |
| `boy` / `girl` | The main character for each gender (the Pokémon Showdown sprite name). |
| `generation` | The generation of the Pokémon that can be caught in the game. Remakes have the original game's: FireRed/LeafGreen 1, HeartGold/SoulSilver 2, Omega Ruby/Alpha Sapphire 3, Brilliant Diamond/Shining Pearl 4. This is only the **default** offered in Init mode; the players choose how many generations their run includes. |
| `trainer_tags` | Pokémon Showdown sprite variants, tried in order, so the trainers and leaders match the game's art style. These are not generations. |
| `renders` | `true` in the games with 3D characters (X/Y and later, including Omega Ruby/Alpha Sapphire and Brilliant Diamond/Shining Pearl): trainers and leaders use 3D renders instead of sprites. |
| `route_file`, `league_file` | The game's files in the Nuzlocke Tracker data. Only used to make the data files again. |
| `level_fixes` | Levels, `[min, max]`, that replace the wrong or unsuitable ones in that data. |
| `gyms` | The gyms in order: gym 1 first. Each has the leader's `name` and the image of its `medal` in the PokeAPI sprites. `sprites` lists several trainers to put in one image, e.g. Black/White's Cilan, Chili & Cress. |
| `elite_four`, `champion` | The trainers combined into the Elite Four image. |
| `elite_four_after` | Only in Gold, Silver, Crystal, HeartGold and SoulSilver: the gym the Elite Four comes after (8). Otherwise it comes after the last gym. |
| `elite_four_name` | Only in Sword/Shield: what the game calls the Elite Four (`Champion Cup`). It's the name shown in Gym mode, its image and `gym_list.xlsx`, and the one used in `leaders_levels.json`. |

The game's key (`emerald`) also finds its entry in the other two files in `app/static/data`. They come with the program. If one of those two is missing, Init mode downloads the data and makes it again for every game, right after the questions. If it can't, it stops without creating a run.

| File | Contents |
|---|---|
| `leaders_levels.json` | The lowest and highest level among each leader's Pokémon, e.g. `"Roxanne": {"min": 12, "max": 15}`. The Elite Four is one leader and includes the champion, except in Black/White, where Alder is only fought after the story. |
| `location_encounters.json` | The locations where Pokémon can be obtained (wild, gift or trade), in play order. Made with the Nuzlocke Tracker data, with some misspellings corrected. |

Some games need special handling:
- **Sun/Moon and Ultra Sun/Ultra Moon** have no gyms. Their "gyms" are the four island kahunas.
- **Sword/Shield** has no Elite Four. Its `elite_four` holds the Champion Cup opponents, the champion is Leon, and `elite_four_name` is Champion Cup.

## 4. Init mode

```
python soullocke.py init
```

Init mode prepares a new run. It asks everything it needs (game, generations, the rules, and the two players) and then downloads everything the later modes need, with no more questions. It finishes by writing `run_config.json`, the file that records the run.

### 4.1 Flow

```
 dependencies checked and installed, optional package offered (cli.py)
        │
 1. Game ──────────────── ask the game
        │
 2. Generations ───────── ask up to which generation
        │
 3. Rules ─────────────── ask if gym winners are banned, and if the level cap is min or max
        │
 4. Players ───────────── ask gender and name of player 1 and player 2
        │
 ═══════ no more questions: the user can leave it running ═══════
        │
 5. Folders and lists ─── create missing folders, pokemon_list.xlsx and gym_list.xlsx
        │
 6. Leaders, locations ── download leaders + Elite Four → fill locations and leaders
        │
 7. Pokémon sprites ───── download every sprite up to the chosen generation
        │
 8. Trainer sprites ───── download each player's trainer
        │
 9. Run config ────────── write run_config.json (always last)
```

All the steps are in `app/modes/init.py`. Cancelling during the questions (steps 1 to 4) leaves the project untouched, apart from any packages installed.

| Step | What happens | Rules |
|---|---|---|
| **1. Game** | Asks for the game. Loose names are accepted ("emerald", "Pokémon Emerald", "Omega Ruby"). | It asks again until the name is recognised. |
| **2. Generations** | Shows the options vertically, e.g. `3 - 3rd gen (386)`, and asks for a number. Enter keeps the default, which matches the Pokémon that can be caught in the game. Remakes use the original game's generation, e.g. FireRed is 1 (151). | It asks again until the answer is one of the options. |
| **3. Rules** | • Asks if the winners of a gym are banned: a pair used against a leader can't be used against another one. Answers: `yes`, `no`, `y` or `n`. Enter means no. <br>• Asks if the level cap is the lowest or the highest level among each leader's Pokémon. Answers: `min`, `max`, `-` or `+`. Enter means max. | It asks again until the answer is valid. |
| **4. Players** | For each player, asks the gender (`boy` or `girl`, or just `b` or `g`) and the name. | It asks again until the answer is valid. Both players may have the same gender. |
| **5. Folders and lists** | Creates any missing folders (§4.2). Creates `pokemon_list.xlsx` (`Pokemon 1 \| Nickname \| Pokemon 2 \| Location`) and `gym_list.xlsx` (the same columns plus `Leader`), with the headers and, to their right, hints on how to fill in the list. | Init only starts if there's no run yet (§4.5). |
| **6. Gym leaders and locations** | • Downloads each gym leader as `sprites/leaders/gym<n>_<leader>.png`, e.g. `gym7_tate_and_liza.png`. <br>• Downloads each leader's medal into `sprites/medals`, with the same file name. Alola has no badges, so it's the kahuna's Z-Crystal. <br>• Downloads the Elite Four and the champion and joins them in one image, `elite_four.png`: a wheel with the champion in the inner circle and the members around it, clockwise from the top, each in an equal sector (four, or six in Sword/Shield). <br>• Fills the **Location** column of `pokemon_list.xlsx`, if step 5 created it, with every place where Pokémon can be obtained (wild, gift or trade), in play order. <br>• Prepares `gym_list.xlsx`, if step 5 created it, with 6 rows for each leader in the order they're fought, with only the **Leader** column filled. | The locations come from `location_encounters.json` (§3). If you open a list in Excel meanwhile, it asks you to close it and retries. |
| **7. Pokémon sprites** | Downloads every Pokémon sprite up to the chosen generation into `sprites/pokemon`, and records each Pokémon's name and number in `pokedex.json`. Adds a drop-down list with their names to both Pokémon cells of every row with a location in `pokemon_list.xlsx`. The names are in its sheet `Pokemon`, which is read-only and hidden even from Excel's Unhide menu, and other texts are still accepted. | Sprites already downloaded are kept. The downloads run in parallel. Shiny sprites aren't bulk-downloaded: they're fetched the first time they're needed. |
| **8. Trainer sprites** | Downloads the game's main character for each player's gender into `sprites/trainers`, as `<game>_trainer_<gender>.png`. If both players have the same gender, it's downloaded once. | If a download fails, the run continues with a warning. |
| **9. Run config** | Writes `run_data/run_config.json` (§4.4). | Always written **last**. If Init is interrupted after the questions, no run config is written and Box, Gym and Encounters won't start: run Reset and then Init again. |

### 4.2 Folders and files it creates

```
<project>/
├── soullocke.py                     (the launcher, §2)
├── app/                             (the program; not created by Init)
│   ├── config.json                  (settings, §3)
│   └── static/                      (images and data that come with the program, §3)
├── resources/
│   ├── run_data/
│   │   ├── pokemon_list.xlsx        step 5, Location column filled in step 6
│   │   ├── gym_list.xlsx            step 5, Leader column filled in step 6
│   │   └── run_config.json          step 9
│   └── sprites/
│       ├── pokemon/                 step 7: <pokemon>.png + pokedex.json
│       ├── shiny/                   (empty; <pokemon>_shiny.png, downloaded when first drawn)
│       ├── leaders/                 step 6: gym<n>_<leader>.png + elite_four.png
│       ├── trainers/                step 8: <game>_trainer_<gender>.png
│       ├── medals/                  step 6: one per leader, with the same file name as its image
│       ├── winners/                 (empty; golden sprites of winners, made when first drawn)
│       └── cemetery/                (empty; greyscale sprites of dead Pokémon, made when first drawn)
└── output/                          (empty; Box mode saves box.png here, and Encounters mode encounters_left.png)
    └── gyms/                        (empty; Gym mode saves its images here)
```

### 4.3 Downloads and errors

Init mode downloads from public sources:

| Source | Used for |
|---|---|
| PokeAPI | The Pokédex list. |
| The PokeAPI sprite repository | Pokémon sprites: the Pokémon HOME render first, then the official artwork, then the game sprite. Also the gym medals. |
| Serebii | 3D renders of the trainers and leaders (from Pokémon Masters), for the games with `renders`. |
| Pokémon Showdown | Trainer and leader sprites, for the other games and for trainers without a render. |
| The Nuzlocke Tracker data | Only if a file in `app/static/data` is missing: leader levels and locations. |

How a trainer's image is chosen: in the games with 3D characters (`renders`, from X/Y on), it's their 3D render. Wattson, Opal, Katy, Kofu, Ryme and Tulip don't have one, so they get a sprite, and Init mode lists them. For sprites, the program reads Showdown's sprite index and picks the best match. That's the game's own art style first (`trainer_tags`), then the plain sprite, then any other version of that trainer.

How downloads are reported:
- **One self-updating line per group.** The groups are: gym leaders and Elite Four, Pokémon sprites, and trainer sprites. For example: `Pokémon sprites: 213/386 downloaded (1 failed)`.
- **Failures don't stop the run.** At the end of the group, a warning lists exactly which item failed and why, and how to provide it yourself (e.g. save your own image with that name).
- **One case does stop the program:** a failed install of a Python package (§2).

### 4.4 `run_config.json`

This file records everything Init mode chose and generated. Box, Gym and Encounters modes read it instead of asking again.

| Key | Contents |
|---|---|
| `created` | Date and time of the Init run. |
| `game`, `game_name` | The game key (e.g. `emerald`) and its display name. |
| `generations` | The generation chosen: the run includes every Pokémon up to it. |
| `players` | For each player: `name`, `gender`, and `image` (the trainer image's file). |
| `rules` | What was chosen in Init. It doesn't change during the run. |
| `rules.winners_banned` | `true` if a pair used against a leader can't be used against another one. |
| `rules.upper_cap` | `true` if the level cap is the highest level among each leader's Pokémon, `false` if it's the lowest. |
| `progress` | What the other modes keep up to date. |
| `progress.level_cap` | The last level cap entered in Box mode. `null` until Box is used. |
| `progress.winners` | The nicknames in `gym_list.xlsx`, without repeating any. Init writes it empty, and Gym mode updates it. |
| `leaders` | The leaders in the order they're fought, one per line: `number`, `name`, `levels` and `image` (the file in `sprites/leaders`). The Elite Four is one of them, with `number` `null`, its name in the game, its `members` and the `champion`. |

`levels` is the lowest and highest level among the leader's Pokémon, e.g. `{"min": 7, "max": 9}`, copied from `leaders_levels.json`. Box mode offers one of the next leader's as the default level cap, depending on `upper_cap`. Changing them here only affects this run.

A run made by an earlier version, with another structure, can't be used: the modes say so and stop. Reset still works on it.

### 4.5 Running Init again

Init only starts on a clean project. If `resources/` or `output/` exists, it shows a warning and stops before asking or changing anything. This includes a run whose Init was interrupted.

To start a new run, or to set up the current one differently:

1. Run `python soullocke.py reset`. It removes the current run and can keep a backup of its lists and images.
2. Run `python soullocke.py init`.
