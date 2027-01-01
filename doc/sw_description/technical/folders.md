# Folders

```
soullocker_windows.bat              opens the program on Windows
soullocker_linux                    open it on Linux
readme.md, LICENSE, doc/            documentation and licence; doc/examples/ has the images of the readme
documentation.html                  opens the website of the documentation
pyproject.toml, uv.lock             the Python packages and their exact versions, for uv, and the rules of the code style
.pre-commit-config.yaml             the checks git runs before every commit, for developers
.claude/                            for Claude Code
    settings.json                   what it may do without asking, must ask and can't; its hooks
    hooks/                          run_guard.py (protects the runs) and lint_after_edit.py (Ruff after an edit)
    skills/ agents/                 the project's procedures, as scripts, and its agents
app/                                the program
    config.json                     settings
    static/                         files that come with the program
        images/                     Poké Ball, Pokémon Center, tombstone, Unown "?", missed encounter, medal of a tribute,
                                    soul overdrive, broken Poké Ball and laurel (a gym lost)
        maps/                       the region maps of encounters mode
        data/                       games.json, leaders_levels.json, location_encounters.json,
                                    encounters_milestones.json, pokemon_forms.json, region_maps.json
    core/ run/ downloads/           the code (see the modules diagram)
    rendering/ modes/ dev_commands/
    testing/                        the tests, only to change the program; reports/ is made by run_tests.py

<name>_run_generated/               created by init_run, deleted by end_run or clean_project; the name of the romhack or the base game
    resources/
        run_data/
            pokemon_list.xlsx       the pairs, filled in by the players
            gym_list.xlsx           the team against each leader and its result, filled in by gym_start and gym_finish
            run_config.json         the run's settings and progress
        sprites/
            leaders/                gym<n>_<leader>.png + elite_four.png
            trainers/               <game>_trainer_<gender>.png
            medals/                 gym<n>_<leader>.png, as in leaders/
    images/
        box.png
        encounters_left.png
        encounters_map.png
        gyms/                       gym<n>_<leader>_start.png (gym_start) and _end.png (gym_finish); elite_four_ or champion_cup_ for the last fight
    backups/<date and time>/        copies made by the backup-run skill, before changing a run by hand
    videos/                         empty: the players put the recordings of their gyms here; kept in the history

shared_sprites/                     the Pokémon, shared by every run; filled by init_run, deleted by end_run only if you ask, and by clean_project
    pokemon/                        <pokemon>.png + pokedex.json (name -> number) + evolutions.json (species ->
                                    evolution chain, for the soul overdrive clause)
    shiny/                          <pokemon>_shiny.png
    cemetery/                       greyscale Pokémon, for dead pairs
    winners/                        <pokemon>_winner.png, golden Pokémon (tributes)

.active_run                         the run in use, written by init_run and switch_run; end_run deletes it with its run, clean_project always

soullocker.log                      the technical details of the errors, to find their cause

.venv/                              the project's own Python environment, with its packages; created by init

history/                            created by end_run, if the run is kept; only to look back at; deleted by clean_project
    <yyyymmdd>_<name>_history/      run_data/, images/ and videos/ of an old run
```

`<name>_run_generated`, `shared_sprites`, `.active_run`, `soullocker.log`, `.venv` and `history` aren't in the repository. `init_run` creates every folder in the first two. `shiny`, `cemetery` and `winners` start empty and fill up the first time each image is drawn.

[Modules](modules.md) explains how the code is split, and [Data flow](data-flow.md) which mode uses each file. The names and locations are set in [config.json](config.md).
