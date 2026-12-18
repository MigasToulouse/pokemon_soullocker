# Pokémon Soullocker

Builds the Soullocke table, `Pokémon 1 | Nickname | Pokémon 2 | Location`, as an image for a two-player Soul Link Nuzlocke.

## Run

```bash
python soullocke.py             # asks which mode to use (or just double-click soullocke.py)
python soullocke.py init        # sets up a new run (see below)
python soullocke.py box         # every row in the list -> output/box.png
python soullocke.py gym         # asks for the gym leader and the team (1 to 6 pairs) -> output/gyms/gym<n>_<name>.png
python soullocke.py encounters  # the encounters still to be done -> output/encounters_left.png
python soullocke.py reset       # removes the current run to start a new one, with an optional backup
```

You only need Python 3.8+. The required packages (`pillow`, `openpyxl`) are installed automatically when missing. `init` also offers the optional `rembg[cpu]`, which gives much better background removal.

Run `init` first. `box` and `gym` stop with a message until it has been run.

## Folder layout

```
soullocke.py                    <- the launcher: run this
app/                            <- the program (python -m app also works)
    config.json                 <- settings: paths, file names, download sources, generations, style
    static/                     <- files that come with the program
        images/                 <- pokeball.png, pokemon_center.png, tombstone.png, unown_question.png, missed.png,
                                   winner.png
        data/
            games.json                <- every game: trainers, gyms, medals, Elite Four
            leaders_levels.json       <- lowest and highest level of every leader, for every game
            location_encounters.json  <- locations where Pokémon can be obtained, for every game
resources/
    run_data/
        pokemon_list.xlsx       <- the Pokémon list (see below)
        gym_list.xlsx           <- the team used against each leader (same columns + "Leader")
        run_config.json         <- everything init chose and generated for this run
    sprites/
        pokemon/                <- Pokémon sprites (+ pokedex.json with their numbers)
        shiny/                  <- <pokemon>_shiny.png, downloaded the first time they're drawn
        leaders/                <- gym<n>_<leader>.png and elite_four.png
        trainers/               <- <game>_trainer_<gender>.png
        cemetery/               <- greyscale sprites of dead Pokémon, made the first time they're drawn
        winners/                <- <pokemon>_winner.png, golden sprites of winners, made the first time they're drawn
        medals/                 <- each leader's medal, with the same file name as the leader's image
output/                         <- the images the program makes
    box.png                     <- box image
    encounters_left.png         <- encounters image
    gyms/                       <- gym images
backups/                        <- lists and images of old runs, kept by reset as <yyyymmdd>_<name>_backup
```

## config.json

`app/config.json` holds every path, file name and setting, grouped into sections:

| Section | What it holds |
|---|---|
| `paths` | Folders, relative to the project folder. |
| `files` | File names and patterns. |
| `lists` | Column headers of the two Excel lists. |
| `outputs` | Output image names. |
| `dependencies` | Required and optional Python packages. |
| `static_images` | File names of the images in `app/static/images`. |
| `urls` | Download sources. |
| `downloads` | Download settings. |
| `generations` | Total Pokémon for each generation. |
| `style` | Sizes and colours of the images. |
| `limits` | The maximum team size and the range of the level cap. |
| `location_fixes` | Corrections for misspelled places in the downloaded data. |

The games are in `app/static/data/games.json`. Each one has its trainers, default generation, gyms (each leader with their medal), Elite Four and champion. Optional fields:
- `same_as`: for paired versions, e.g. `"blue": {"same_as": "red", ...}`. The game has everything of the other one, except what's written.
- `sprites` in a gym: several leaders in one image, e.g. Black/White's Cilan, Chili & Cress.
- `elite_four_after`: the gym the Elite Four comes after, when it isn't the last one.
- `elite_four_name`: what the game calls it, when it isn't "Elite Four".
- `renders`: `true` in the games that use 3D renders for trainers and leaders.

## pokemon_list.xlsx

The first sheet is read. The first row is headers, then there is one Pokémon pair per row, with the columns `Pokemon 1 | Nickname | Pokemon 2 | Location`.

The lists `init` creates include these rules as hints, to the right of the columns.

- In the rows `init` fills with a location, both Pokémon cells have a drop-down list with every Pokémon of the run, in alphabetical order. You can also type anything else, such as `Onix*`, `?` or `Rotom-Wash`. The names are in a hidden, read-only sheet called `Pokemon`, which Excel doesn't show in its Unhide menu.
- `*` after a Pokémon name means it's shiny. It's drawn with its shiny sprite and stars around it.
- A nickname ending in `+` (e.g. `Kaladink+`) means the pair is dead. Both Pokémon are drawn in greyscale, and the nickname is shown in blood red under a tombstone, without the `+`.
- A nickname of exactly `MISSED` (in capitals) is a missed encounter. It's shown in grey with the Team Rocket balloon in both Pokémon cells. MISSED rows can't be picked in gym mode, and neither can dead pairs.
- Rows without a nickname are only drawn in encounters mode. An empty Pokémon cell, or one with `?`, is drawn as Unown "?" (left blank in encounters mode).
- `Unown` is a normal Pokémon, drawn with its "A" sprite.

A Pokémon that isn't in `sprites/pokemon` yet is downloaded the first time it's drawn. That covers shinies, forms such as `Rotom-Wash`, and Pokémon from later generations. If no sprite can be found, an empty slot with the name is drawn instead.

## Modes

### init

It needs a clean project. If there's already a run, even one whose `init` was interrupted, it warns you and stops without changing anything: run `reset` first.

First it checks the packages: it installs the missing ones and offers the optional `rembg[cpu]`. Then it asks everything it needs, so you can answer and leave it running. No folder is created and nothing is downloaded for the run until you've answered, so cancelling during the questions leaves the project clean.

**Questions:**

1. **Game.** Which game will be played.
2. **Generations.** Shows the options vertically, e.g. `3 - 3rd gen (386)`. Type a number, or press Enter to keep the default, which matches the Pokémon that can be caught in the game. Remakes use the original game's generation, e.g. FireRed is 1 (151).
3. **Rules.**
   - Whether the winners of a gym are banned from the other gyms (`yes` / `no`, or `y` / `n`). Enter means no.
   - Whether the level cap is the lowest or the highest level among each leader's Pokémon (`min` / `max`, or `-` / `+`). Enter means max.
4. **Players.** Each player's gender (`boy` / `girl`, or just `b` / `g`) and name.

**Then, without asking anything more:**

5. **Folders and lists.** Creates the folders. Creates `pokemon_list.xlsx` and `gym_list.xlsx` with headers only.
6. **Gym leaders and locations.**
   - Downloads every gym leader as `sprites/leaders/gym<n>_<leader>.png`. From X/Y on, where the characters are 3D, it's a 3D render (from Pokémon Masters). Older games use their sprites. Wattson, Opal, Katy, Kofu, Ryme and Tulip have no render, so they keep a sprite, and `init` says so.
   - Downloads each leader's medal into `sprites/medals`: the gym badge or, in Sun/Moon and Ultra Sun/Ultra Moon, which have no badges, the kahuna's Z-Crystal.
   - Downloads the Elite Four and champion together in one image, `elite_four.png`: a wheel with the champion in the centre and the members around it, clockwise from the top, each in an equal sector separated by zigzag lines.
   - Fills the Location column of `pokemon_list.xlsx` with every place where Pokémon can be obtained (wild, gift or trade), in play order. They come from `app/static/data/location_encounters.json`, made with the [Nuzlocke Tracker data](https://github.com/domtronn/nuzlocke.data).
   - If that file or `leaders_levels.json` is missing, `init` downloads the data and makes it again, for every game, before creating anything. If it can't, it stops and the project stays clean.
   - Prepares `gym_list.xlsx` with 6 rows for each leader, in the order they're fought, with only the Leader column filled. Gym mode writes the teams in these rows and never adds any, so don't delete them.
   - If you open a list in Excel meanwhile, it asks you to close it and retries.
7. **Pokémon sprites.** Downloads every Pokémon sprite up to the chosen generation, and adds the drop-down lists with their names to `pokemon_list.xlsx`. Without the Pokédex from PokeAPI there are no drop-down lists.
8. **Trainer sprites.** Downloads the game's main character for each player's gender into `sprites/trainers`: a 3D render from X/Y on, else a sprite.
9. **Run config.** Writes `run_data/run_config.json` with everything chosen and generated: game, generations, players, whether winners are banned, whether the level cap is the highest level, and the leaders (with the Elite Four) in the order they're fought, with their levels. It's always written last.

In Sun/Moon and Ultra Sun/Ultra Moon the "gyms" are the four island kahunas. Sword/Shield have no Elite Four: it's the Champion Cup, with its opponents and Leon, and it has that name everywhere in the run.

### box

Asks for the level cap, then renders every Pokémon row and saves it as `output/box.png`. Rows without a nickname are skipped.

- The level cap is a whole number from 1 to 100, shown as `Lvl cap <n>` across the top of the image. It's saved in `run_config.json` (`level_cap`, under `progress`), and gym mode uses it too.
- Press Enter to use the default: the highest level among the next leader's Pokémon, or the lowest if you chose `min` in `init`. The next leader is the first one without a saved team in `gym_list.xlsx`. Once every leader has one, the default is the last cap used.
- The leaders' levels come from `app/static/data/leaders_levels.json`. `init` copies the game's to `run_config.json` (`levels` of each leader, with `min` and `max`). You can change them there for this run only. `upper_cap` is there too, under `rules`: `true` for max, `false` for min. The Elite Four's levels include the champion's, except in Black/White, where Alder is only fought after the story.
- Every 10 pairs start a new block to the right, and every 5 blocks start a new row of blocks below.
- If `box.png` is locked by another program, you're asked to close it and press Enter to retry. Gym mode does the same.
- Winners, the pairs already used against a leader (`winners` in `run_config.json`, under `progress`), are drawn in shades of gold, with a golden nickname under `winner.png`. If the pair is dead, it's drawn as dead.
- The greyscale and golden sprites are only made once. If you replace a Pokémon's sprite, delete its files in `sprites/cemetery` and `sprites/winners` too.

### gym

1. **Leader.** Shows the game's leaders in order and asks for one, by number or name (`5` or `Norman`; `E` for the Elite Four, `C` for the Champion Cup in Sword/Shield). Press Enter for the next one: the first leader without a saved team. When every leader has one, gym mode says so and stops. To repeat a leader then, empty its pairs in `gym_list.xlsx`, keeping the Leader column.
2. **Team.** Shows the nicknames you can use and asks for 1 to 6 nicknames separated by `, `. If any can't be used, it says why and asks again, keeping the valid ones. These can't be used:
   - dead pairs and `MISSED` rows
   - pairs without Pokémon 1 or Pokémon 2 (empty or `?`)
   - if winners are banned, pairs already used against another leader
3. **Saves the team** in that leader's rows of `gym_list.xlsx`. Choosing a leader again replaces its whole team.
4. **Renders the team** in the order given, with the level cap from box mode on top and a VS banner below with the leader, and their medal between the VS and them. The Elite Four has no medal. It's saved as `output/gyms/gym<number>_<name>.png`, or `output/gyms/elite_four.png` for the Elite Four (`champion_cup.png` in Sword/Shield).

- The Elite Four is one fight, with its members and the champion in one image. It's the last one, except in Gold, Silver, Crystal, HeartGold and SoulSilver, where it comes after gym 8 and is followed by gyms 9 to 16.
- `run_config.json` keeps `winners_banned` (`true` or `false`, from `init`) under `rules`, and `winners` under `progress`: the nicknames in `gym_list.xlsx` without repeating any. Gym mode updates `winners` every time.
- If box mode hasn't been used yet there's no level cap, so the image is made without it.
- The leader's image is `sprites/leaders/gym<number>_<name>.png`, or `elite_four.png`. To use your own, replace that file. White backgrounds are removed automatically.

### encounters

Renders the encounters you still have to do and saves them as `output/encounters_left.png`, in the same style as box mode.

- A row is drawn if Pokémon 1, Pokémon 2 or both are empty or `?`, whether or not it has a nickname. The missing Pokémon are left blank.
- Rows with both Pokémon aren't drawn, and neither are `MISSED` rows, because that encounter is already used.
- If no encounters are left, it says so and makes no image. An earlier `encounters_left.png` isn't removed.

### reset

Removes the current run so you can start a new one with `init`. It only touches `resources/` (including the downloaded sprites) and `output/`.

1. Shows the run: game, players, number of pairs and images.
2. Asks if you want a backup (Enter = yes) and its name (Enter = the game's name, unless there's already one from today). The backup is `backups/<yyyymmdd>_<name>_backup`, e.g. `backups/20261217_Emerald_backup`. It keeps `run_data` (the lists and the run config) and the whole `output` folder, so you can look back at the run. The sprites aren't kept. Without a backup, everything is deleted for good.
3. Asks you to type `reset`. Anything else cancels without changing anything.

If a file is open in another program, you're asked to close it and press Enter to retry.

## License and credits

Copyright (C) 2026 Juan Francisco Mateo

The code and documentation of this project are free software under the [GNU General Public License, version 3](LICENSE) (GPL-3.0). You can use, change and share them, but if you share a modified version it must have the same license and include its source code. They come without any warranty.

This is an unofficial fan project, not affiliated with or endorsed by Nintendo, Game Freak, Creatures or The Pokémon Company. Pokémon and its names, characters and images belong to them.

The license doesn't cover what isn't part of this project's own work, which belongs to its owners:
- **Images in `app/static/images`**, and the ones the program downloads: Pokémon images and medals from [PokeAPI](https://github.com/PokeAPI/sprites), trainer sprites from [Pokémon Showdown](https://pokemonshowdown.com) and 3D renders of the trainers (from Pokémon Masters) from [Serebii](https://www.serebii.net).
- **Locations and levels in `app/static/data`**, based on the [Nuzlocke Tracker data](https://github.com/domtronn/nuzlocke.data). The levels were checked against [Pokémon Database](https://pokemondb.net).

If something here is yours and you want it credited differently or removed, please open an issue.
