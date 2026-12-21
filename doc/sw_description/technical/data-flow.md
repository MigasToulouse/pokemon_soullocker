# Data flow

Which mode reads and writes each file of a run. They're all in the folder of the run, `<name>_run_generated`, except the Pokémon images: every run shares the ones in `shared_sprites`.

```mermaid
flowchart LR
    static[("app/static<br/>games, levels, locations,<br/>maps")]
    web["Internet"]

    init_run(["init_run"])

    subgraph run_data["resources/run_data"]
        pokemon[("pokemon_list.xlsx")]
        gyms[("gym_list.xlsx")]
        config[("run_config.json")]
    end
    sprites[("resources/sprites<br/>shared_sprites")]
    players["Players, in Excel"]

    box(["box"])
    gym(["gym_start"])
    finish(["gym_finish"])
    encounters(["encounters"])
    images[("images")]

    static --> init_run
    static -->|"maps"| encounters
    web --> init_run
    init_run --> run_data
    init_run --> sprites
    players -->|"pairs"| pokemon

    pokemon --> box & gym & encounters
    gyms -->|"next leader"| box
    gyms <-->|"teams"| gym
    gyms -->|"team"| finish
    finish -->|"+ dead, # tributed"| pokemon
    config <-->|"level cap"| box
    config <-->|"level cap, started"| gym
    config <-->|"started, level cap"| finish
    config -->|"players"| encounters
    sprites --> box & gym & encounters
    box & gym & encounters --> images
```

`switch_run` isn't shown: it only writes `.active_run`, which says which run the others use. `end_run` isn't either: it makes `summary.png` from the gym images, then removes the folder of the run, and `shared_sprites` if you ask, after moving `run_data` and `images` to `history` if you want to keep them.

| File | init_run | box | gym_start | gym_finish | encounters |
|---|---|---|---|---|---|
| `pokemon_list.xlsx` | Creates | Reads | Reads | Reads, marks the dead (`+`) and tributed (`#`) | Reads |
| `gym_list.xlsx` | Creates | Reads | Reads, writes the team | Reads | – |
| `run_config.json` | Creates | Reads, writes `level_cap` | Reads, writes `started` | Reads, clears `started`, writes `level_cap` | Reads |
| `resources/sprites`, `shared_sprites` | Fills | Reads, adds what's missing | Reads, adds what's missing | – | Reads, adds what's missing |

`pokemon_list.xlsx` is the only file with the signals of a pair: `+` dead, `#` tributed. Box draws them from there.

The level cap is how box and the gym modes are connected: box suggests it from the started gym or else the first leader without a team in `gym_list.xlsx` and saves it, gym_start shows it, and gym_finish moves it on to the next leader.
