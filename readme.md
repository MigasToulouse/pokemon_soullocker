# Pokémon Soullocker

Builds the Soullocke table, `Pokémon 1 | Nickname | Pokémon 2 | Location`, as an image for a two-player Soul Link Nuzlocke.

## Run

```bash
python soullocke.py             # asks which mode to use (or just double-click soullocke.py)
python soullocke.py init        # sets up a new run (see below)
python soullocke.py box         # every row in the list -> output/box.png
python soullocke.py gym         # asks for 6 nicknames and the gym leader -> output/gyms/gym<n>_<name>.png
python soullocke.py encounters  # the encounters still to be done -> output/encounters_left.png
python soullocke.py reset       # removes the current run to start a new one, with an optional backup
```

You only need Python 3.8+. The required packages (`pillow`, `openpyxl`) are installed automatically when missing. `init` also offers the optional `rembg[cpu]`, which gives much better background removal.

Run `init` first. `box` and `gym` stop with a message until it has been run.

## Folder layout

```
soullocke.py                    <- the launcher: run this
app/                            <- the program (python -m app also works)
    config.json                 <- settings: paths, file names, download sources, generations, style, games
    static_im/                  <- images that come with the program: pokeball.png, pokemon_center.png,
                                   tombstone.png, unown_question.png, missed.png
resources/
    run_data/
        pokemon_list.xlsx       <- the Pokémon list (see below)
        gym_list.xlsx           <- same columns + "Leader"
        run_config.json         <- everything init chose and generated for this run
    sprites/
        pokemon/                <- Pokémon sprites (+ pokedex.json with their numbers)
        shiny/                  <- <pokemon>_shiny.png, downloaded the first time they're drawn
        leaders/                <- gym<n>_<leader>.png and elite_four.png
        trainers/               <- <game>_trainer_<gender>.png
        cemetery/               <- greyscale sprites of dead Pokémon, made the first time they're drawn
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
| `outputs` | Output image names, the gym size and the range of the level cap. |
| `dependencies` | Required and optional Python packages. |
| `static_images` | File names of the images in `app/static_im`. |
| `urls` | Download sources. |
| `downloads` | Download settings. |
| `generations` | Total Pokémon for each generation. |
| `style` | Sizes and colours of the images. |
| `games` | For each game: the trainers, its default generation, the location source, the gym leaders, the Elite Four and the champion. |

A gym can be `{"name": ..., "sprites": [...]}` to put several leaders in one image, e.g. Black/White's Cilan, Chili & Cress.

## pokemon_list.xlsx

The first sheet is read. The first row is headers, then there is one Pokémon pair per row, with the columns `Pokemon 1 | Nickname | Pokemon 2 | Location`.

The lists `init` creates include these rules as hints, to the right of the columns.

- `*` after a Pokémon name means it's shiny. It's drawn with its shiny sprite and stars around it.
- A nickname ending in `+` (e.g. `Kaladink+`) means the pair is dead. Both Pokémon are drawn in greyscale, and the nickname is shown in blood red under a tombstone, without the `+`. In gym mode, type nicknames without the `+`.
- A nickname of exactly `MISSED` (in capitals) is a missed encounter. It's shown in grey with the Team Rocket balloon in both Pokémon cells. MISSED rows can't be picked in gym mode.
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
3. **Players.** Each player's gender (`boy` / `girl`, or just `b` / `g`) and name.

**Then, without asking anything more:**

4. **Folders and lists.** Creates the folders. Creates `pokemon_list.xlsx` and `gym_list.xlsx` with headers only.
5. **Gym leaders and locations.**
   - Downloads every gym leader as `sprites/leaders/gym<n>_<leader>.png`.
   - Downloads the Elite Four and champion together in one image, `elite_four.png`.
   - Fills the Location column of `pokemon_list.xlsx` with every place where Pokémon can be obtained (wild, gift or trade), in play order, from the [Nuzlocke Tracker data](https://github.com/domtronn/nuzlocke.data). If that fails it uses PokeAPI and warns you, because that list isn't in play order and may include places without Pokémon. In `gym_list.xlsx` the Location column is left empty, with only its header.
   - If you open a list in Excel meanwhile, it asks you to close it and retries.
6. **Pokémon sprites.** Downloads every Pokémon sprite up to the chosen generation.
7. **Trainer sprites.** Downloads the game's main character for each player's gender into `sprites/trainers`.
8. **Run config.** Writes `run_data/run_config.json` with everything chosen and generated: game, generations, players, leaders, Elite Four and lists. It's always written last.

In Sun/Moon and Ultra Sun/Ultra Moon the "gyms" are the four island kahunas. In Sword/Shield the "Elite Four" image shows the Champion Cup opponents and Leon.

### box

Asks for the level cap, then renders every Pokémon row and saves it as `output/box.png`. Rows without a nickname are skipped.

- The level cap is a whole number from 1 to 100, shown as `Lvl cap <n>` across the top of the image. It's saved in `run_config.json`, so next time you can press Enter to keep it or type a new one.
- Every 10 pairs start a new block to the right, and every 5 blocks start a new row of blocks below.
- If `box.png` is locked by another program, you're asked to close it and press Enter to retry. Gym mode does the same.
- The greyscale sprites are only made once. If you replace a Pokémon's sprite, delete its file in `sprites/cemetery` too.

### gym

1. Asks for 6 nicknames separated by `, ` and the gym leader as `<number> <name>` (e.g. `5 Norman`).
2. Renders those 6 rows in the order given, followed by a VS banner with the leader's image.
3. Saves it as `output/gyms/gym<number>_<name>.png`.

How the leader's image is found:
- It's taken from `sprites/leaders/gym<number>_<name>.png`, or else from the image `init` saved for that gym number.
- Use `Elite Four` as the name (e.g. `9 Elite Four`) to show `elite_four.png`.
- To use your own image, save it as `sprites/leaders/gym<number>_<name>.png`. White backgrounds are removed automatically.

### encounters

Renders the encounters you still have to do and saves them as `output/encounters_left.png`, in the same style as box mode.

- A row is drawn if Pokémon 1, Pokémon 2 or both are empty or `?`, whether or not it has a nickname. The missing Pokémon are left blank.
- Rows with both Pokémon aren't drawn, and neither are `MISSED` rows, because that encounter is already used.
- If no encounters are left, it says so and makes no image. An earlier `encounters_left.png` isn't removed.

### reset

Removes the current run so you can start a new one with `init`. It only touches `resources/` (including the downloaded sprites) and `output/`.

1. Shows the run: game, players, number of pairs and images.
2. Asks if you want a backup, and its name. The backup is `backups/<yyyymmdd>_<name>_backup`, e.g. `backups/20261217_Emerald_backup`. It keeps `run_data` (the lists and the run config) and the whole `output` folder, so you can look back at the run. The sprites aren't kept. Without a backup, everything is deleted for good.
3. Asks you to type `reset`. Anything else cancels without changing anything.

If a file is open in another program, you're asked to close it and press Enter to retry.
