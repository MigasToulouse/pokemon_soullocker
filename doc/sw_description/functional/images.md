# Images

Every mode draws the same table, in PNG (encounters mode also makes [a map](encounters.md#the-map)): `Pokémon 1 | Nickname | Pokémon 2 | Location`, with the players' characters and names in the header.

## Layout

- Ten pairs make a block. The next ten go in a new block on the right, and after five blocks a new row of blocks starts below.
- The name of the game goes across the top: the romhack's or, without one, the base game's. A long name is drawn smaller, to fit. Below it, in box and gym_start, goes the level cap.
- gym_start adds a banner below with the leader in a circle, a Poké Ball covering the medal, and **Get Ready!** under the VS. In gym_finish's image the medal is uncovered. In gym_finish's image the leader is in greyscale with **Victory!** across it. The Elite Four has no medal: it's a wheel with the champion in the centre and the members around them, clockwise from the top.

## How a pair is drawn

If several apply, the first one in the table wins.

| Pair | Pokémon | Nickname |
|---|---|---|
| Missed | Team Rocket's balloon, twice | `MISSED` in grey |
| Dead | Greyscale | Dark red, under a tombstone |
| Tributed, `#` after the nickname ([tributes clause](init_run.md#the-optional-clauses)) | Golden | Golden, under a medal |
| Any other | In colour | Green |

And for each Pokémon:

| Pokémon | Drawn as |
|---|---|
| Shiny | Its shiny colours with stars around it (grey if dead, golden if it's tributed) |
| Female or male (`-f`, `-m`) | The image of that gender, if it looks different: the female's own form (Meowstic) or the female image of the species (Pikachu). Otherwise the usual one. |
| Regional form (`-a`, `-g`, `-h`, `-p`) | The image of its form of Alola, Galar, Hisui or Paldea. If the species has several there (Paldean Tauros), the first one. |
| Not caught yet | Unown "?", or blank in encounters mode |
| Without an image available | An empty slot with its name |

The same rules as a diagram:

```mermaid
flowchart TD
    cell(["Pokémon cell"]) --> missed{"MISSED?"}
    missed -->|yes| balloon["Balloon"]
    missed -->|no| unknown{"Empty or ?"}
    unknown -->|yes| mode{"Encounters<br/>mode?"}
    mode -->|yes| blank["Blank"]
    mode -->|no| unown["Unown ?"]
    unknown -->|no| dead{"Dead pair?"}
    dead -->|yes| grey["Greyscale<br/>shared_sprites/cemetery"]
    dead -->|no| winner{"Tributed?<br/># after the nickname"}
    winner -->|yes| gold["Golden<br/>shared_sprites/winners"]
    winner -->|no| normal["Normal<br/>shared_sprites/pokemon or shiny"]
    grey & gold & normal --> shiny{"Shiny?"}
    shiny -->|yes| stars["Add stars<br/>(grey if dead)"]
    shiny -->|no| done(["Placed in the cell"])
    stars --> done
```

## Images made once

Pokémon are downloaded once and kept in `shared_sprites`, in the project folder, for every run. So are the grey and golden versions, which are made the first time they're needed. If you replace a Pokémon's image in `shared_sprites/pokemon`, also delete its files in `cemetery` and `winners`.
