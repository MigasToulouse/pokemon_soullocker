# System context

What the program talks to. It runs on the players' computer, without a server or an account.

```mermaid
flowchart LR
    players(["The two players"])
    excel["Excel or similar"]

    subgraph computer["Project folder"]
        app["Pokémon Soullocker<br/>(Python, command line)"]
        lists[("Excel lists<br/>resources/run_data")]
        sprites[("Downloaded images<br/>resources/sprites, shared_sprites")]
        images[("Images made<br/>images")]
    end

    subgraph internet["Internet (download only)"]
        pokeapi["PokeAPI<br/>Pokédex, Pokémon, medals"]
        serebii["Serebii<br/>3D renders of trainers"]
        showdown["Pokémon Showdown<br/>trainer sprites"]
        tracker["Nuzlocke Tracker data<br/>levels, locations<br/>(if a data file is missing)"]
        pypi["PyPI<br/>Python packages, with uv<br/>(init, install_dependencies)"]
    end

    players -->|"write the pairs"| excel
    players -->|"mode and answers"| app
    excel <--> lists
    lists <--> app
    app <--> sprites
    app --> images

    pokeapi --> app
    serebii --> app
    showdown --> app
    tracker -.-> app
    pypi -.-> app
```

`init_run` makes nearly all the downloads. The other modes only download an image the first time it's needed.
