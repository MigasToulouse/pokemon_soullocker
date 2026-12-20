# Folders

```
soullocke.py                        the launcher: run this
readme.md, LICENSE, doc/            documentation and licence
documentation.html                  opens the website of the documentation, once it's made
app/                                the program
    config.json                     settings
    static/                         files that come with the program
        images/                     Poké Ball, Pokémon Center, tombstone, Unown "?", missed encounter, winner
        data/                       games.json, leaders_levels.json, location_encounters.json
    core/ run/ downloads/           the code (see the modules diagram)
    rendering/ modes/ commands/

resources/                          created by init, deleted by reset
    run_data/
        pokemon_list.xlsx           the pairs, filled in by the players
        gym_list.xlsx               the team against each leader, filled in by gym mode
        run_config.json             the run's settings and progress
    sprites/
        pokemon/                    <pokemon>.png + pokedex.json (name -> number)
        shiny/                      <pokemon>_shiny.png
        leaders/                    gym<n>_<leader>.png + elite_four.png
        trainers/                   <game>_trainer_<gender>.png
        medals/                     gym<n>_<leader>.png, as in leaders/
        cemetery/                   greyscale Pokémon, for dead pairs
        winners/                    <pokemon>_winner.png, golden Pokémon

output/                             created by init, deleted by reset
    box.png
    encounters_left.png
    gyms/                           gym<n>_<leader>.png, elite_four.png or champion_cup.png

backups/                            created by reset, if a backup is wanted
    <yyyymmdd>_<name>_backup/       run_data/ and output/ of an old run
```

`resources`, `output` and `backups` aren't in the repository. `init` creates every folder in the first two. `shiny`, `cemetery` and `winners` start empty and fill up the first time each image is drawn.

[Modules](modules.md) explains how the code is split, and [Data flow](data-flow.md) which mode uses each file. The names and locations are set in [config.json](config.md).
