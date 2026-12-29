# Images

Every mode draws the same table, in PNG (encounters mode also makes [a map](encounters.md#the-map)): `Pokémon 1 | Nickname | Pokémon 2 | Location`, with the players' characters and names in the header.

## Layout

- Ten pairs make a block. The next ten go in a new block on the right, and after five blocks a new row of blocks starts below.
- The name of the game goes across the top: the romhack's or, without one, the base game's. A long name is drawn smaller, to fit. Below it, except in encounters mode, goes the level cap.
- gym_start adds a banner below with the leader in a circle, a Poké Ball covering the medal, and **Get Ready!** under the VS. In gym_finish's image the medal is uncovered, and the leader is in greyscale with **Victory!** across it, in solid gold. If the whole team died, it says **Defeat!**, with a broken Poké Ball over the medal and a laurel around the leader. If no pair can fight any more, it's [wiped](gym.md#3-the-image-of-how-the-gym-ended): everything grey, with a red **WIPED! GAME OVER** stamp across the banner. The Elite Four has no medal: it's a wheel with the champion in the centre and the members around them, clockwise from the top.

## How a pair is drawn

If several apply, the first one in the table wins.

| Pair | Pokémon | Nickname |
|---|---|---|
| Missed | Team Rocket's balloon, twice | `MISSED` in grey |
| Dead | Greyscale | Dark red, under a tombstone |
| Soul overdrive, `^` after the nickname ([soul overdrive clause](rules.md#the-soul-overdrive-clause)); with `#` too, as it nullifies the tribute | In colour, with a glowing line around each: blue for Pokémon 1, magenta for Pokémon 2 | Violet, under the soul overdrive image (two linked spheres) |
| Tributed, `#` after the nickname ([tributes clause](rules.md#the-tributes-clause)) | Golden | Golden, under a medal |
| Shiny kept apart, `~` after the nickname (box only, always last) | Shiny, with stars, even without `*`. An empty cell is blank | In rainbow letters |
| Static encounter, <code>&#124;</code> after the nickname (after the others in box) | Like any other pair | On a see-through silver plate with a screw in each corner, in its usual colour |
| Any other | In colour | Green |

And for each Pokémon:

| Pokémon | Drawn as |
|---|---|
| Shiny | Its shiny colours with stars around it (grey if dead, golden if it's tributed). In soul overdrive, the line goes around the Pokémon, not the stars. |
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
    dead -->|no| overdrive{"Soul overdrive?<br/>^ after the nickname"}
    overdrive -->|yes| lined["Normal, with a line<br/>around it"]
    overdrive -->|no| winner{"Tributed?<br/># after the nickname"}
    winner -->|yes| gold["Golden<br/>shared_sprites/winners"]
    winner -->|no| normal["Normal<br/>shared_sprites/pokemon or shiny"]
    grey & lined & gold & normal --> shiny{"Shiny?"}
    shiny -->|yes| stars["Add stars<br/>(grey if dead)"]
    shiny -->|no| done(["Placed in the cell"])
    stars --> done
```

## Images made once

Pokémon are downloaded once and kept in `shared_sprites`, in the project folder, for every run. So are the grey and golden versions, which are made the first time they're needed. If you replace a Pokémon's image in `shared_sprites/pokemon`, also delete its files in `cemetery` and `winners`.
