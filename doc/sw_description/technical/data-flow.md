# Data flow

Which mode reads and writes each file of a run.

```mermaid
flowchart LR
    static[("app/static/data<br/>games, levels, locations")]
    web["Internet"]

    init_run(["init_run"])

    subgraph run_data["resources/run_data"]
        pokemon[("pokemon_list.xlsx")]
        gyms[("gym_list.xlsx")]
        config[("run_config.json")]
    end
    sprites[("resources/sprites")]
    players["Players, in Excel"]

    box(["box"])
    gym(["gym"])
    encounters(["encounters"])
    output[("output")]

    static --> init_run
    web --> init_run
    init_run --> run_data
    init_run --> sprites
    players -->|"pairs"| pokemon

    pokemon --> box & gym & encounters
    gyms -->|"next leader"| box
    gyms <-->|"teams"| gym
    config <-->|"level cap"| box
    config <-->|"winners"| gym
    config -->|"players"| encounters
    sprites --> box & gym & encounters
    box & gym & encounters --> output
```

`reset` isn't shown: it removes `resources` and `output`, after moving `run_data` and `output` to `backups` if you want a backup.

| File | init_run | box | gym | encounters |
|---|---|---|---|---|
| `pokemon_list.xlsx` | Creates | Reads | Reads | Reads |
| `gym_list.xlsx` | Creates | Reads | Reads, writes the team | – |
| `run_config.json` | Creates | Reads, writes `level_cap` | Reads, writes `winners` | Reads |
| `resources/sprites` | Fills | Reads, adds what's missing | Reads, adds what's missing | Reads, adds what's missing |

`gym_list.xlsx` decides who the winners are: `run_config.json` only keeps a copy of them, for box mode.

The level cap is how box and gym are connected: box suggests it from the first leader without a team in `gym_list.xlsx` and saves it, and gym shows it.
