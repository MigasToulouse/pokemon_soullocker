# Rules and clauses

The program doesn't enforce any rule: you play by them, and write in the lists what happened. It draws the result, and some marks change what it lets you do, like choosing a team.

## The basic rules

These are the usual rules of a Nuzlocke and of a Soul Link. Many groups change some of them: agree on yours before you start.

### Nuzlocke

| Rule | What it means | In the program |
|---|---|---|
| **First encounter only** | In each place, you can only catch the first Pokémon you find. If it flees or faints, there's no other chance there. | One row per location in `pokemon_list.xlsx`. A lost chance is `MISSED` as the nickname. |
| **Fainted is dead** | A Pokémon that faints is dead: it's released, or left in a box forever. | `+` after the nickname: drawn in grey, under a tombstone, and it can't be chosen for a gym. |
| **Nicknames** | Every Pokémon gets a nickname, so you get attached to it. | The Nickname column. |
| **Game over** | If every Pokémon you can use is dead, the run is lost. | Up to you: the program doesn't check it. |

Common extras:

| Rule | What it means | In the program |
|---|---|---|
| **Shiny clause** | A shiny Pokémon can always be caught, even if it isn't the first of its place. | `*` after its name: drawn with stars. |
| **Dupes clause** | If the first Pokémon of a place is one you already have, you can look for another one. | Up to you: write the one you catch. |
| **Level cap** | Your Pokémon can't be above the level of the next leader's strongest (or weakest) Pokémon. | `box` shows it, and moves it on after every gym. |

### Soul Link

A **Soullocke** (Soul Link Nuzlocke) is played by two players, each in their own game.

| Rule | What it means | In the program |
|---|---|---|
| **Linked pairs** | The Pokémon that both players catch in the same place are a pair, with a shared nickname. | One row: Pokémon 1, nickname, Pokémon 2, location. |
| **Shared fate** | If one Pokémon of a pair dies, the other one dies too. If one player misses the encounter, the pair is lost. | One `+` for the whole pair; `MISSED` for both. |
| **Teams in pairs** | If a Pokémon is in your team, its pair must be in the other player's team. | The gym teams are pairs: `gym_start` saves both. |
| **No shared types** | Often, two pairs in the team can't share a type, so that the teams stay different. | Not available |

## The clauses

They aren't standard Nuzlocke or Soul Link rules: they're extras of this program. [init_run](init_run.md) asks about them when you start the run, and they're off unless you say yes. Each one is only asked if you take the one before it:

```mermaid
flowchart LR
    tributes{"Tributes<br/>clause?"} -->|yes| overdrive{"Soul overdrive<br/>clause?"}
    overdrive -->|yes| friend{"Childhood friend<br/>clause?"}
    tributes -->|no| none(["No clauses"])
```

### The tributes clause

For a harder run: after every gym, 3 pairs of its team are **tributed** (`#` after the nickname in `pokemon_list.xlsx`) and can't fight any later leader. Each player chooses one, and the third is drawn at random from the rest of the team. Every death in the fight takes the place of one:

| Deaths | Tributes |
|---|---|
| 0 | one chosen by each player, and a random drawn one |
| 1 | one chosen by the player whose Pokémon didn't die (both together, if both did), and a random drawn one |
| 2 | only the random drawn one |
| 3 or more | none |

- **Without it,** the same pairs can fight every leader, and no pair is tributed.
- **With it,** [gym_finish](gym.md#2-the-tributes) asks for the tributes after each fight, [gym_start](gym.md#2-the-team) doesn't let you choose them again, and the images draw them in gold (see [Images](images.md)). A tributed pair that dies later is `#+`.
- **To free a tributed pair,** remove its `#`.

### The soul overdrive clause

> *Two souls, one blazing heart! Their bond overflows with energy, and no tribute can break it.*

A pair whose two Pokémon are the same goes into **soul overdrive**. Evolution lines are also considered the same (Pichu and Pikachu, Onix and Steelix), but not regional forms (`Meowth-g` and `Meowth`). It's only asked with the tributes clause, as it changes it.

- **Never tributed:** it can't be chosen, and it's a joker in the random draw: if the random draw falls on it, there's no random tribute that time. A `#` next to it doesn't count: `Rocky^#` can fight.
- **It can still die** like any other pair (`Rocky^+`), and its death counts as one.
- **In `pokemon_list.xlsx`,** it's `^` after the nickname (see [the marks](lists.md#marks)). [box](box.md), [gym_start](gym.md#gym_start) and [gym_finish](gym.md#gym_finish) add it when they start, and say why; without internet, the pair is checked again the next time. You can add it by hand too, and only you remove it: the program never adds it again to a nickname that has had it (`progress.overdrive` in [run_config.json](../technical/run-config.md)).
- **In the images,** like `Spark` in [the example](#example); see [Images](images.md). The line around the Pokémon can be made thinner or turned off in [config.json](../technical/config.md).

### The childhood friend clause

> *Together since the very first step! A friendship forged in childhood shines beyond any tribute.*

The starter pair is in soul overdrive, whatever its Pokémon are. It's only asked with the soul overdrive clause.

- **The starter pair** is the one at the location `Starter`, the first row of `pokemon_list.xlsx`. It gets `^` (`Duo` in [the example](#example)) and can go on fighting unless it dies.
- **If the random draw falls on it,** gym_finish celebrates it as your childhood friend.

### How a pair of the team ends a gym

With the tributes clause, gym_finish decides it like this:

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 110}}}%%
flowchart TD
    pair(["A pair of the team"]) --> dead{"Died in<br/>the fight?"}
    dead -->|yes| plus["+ dead<br/>(takes the place of a tribute)"]
    dead -->|no| od{"In soul overdrive?<br/>^ after the nickname"}
    note["Can't be chosen.<br/>Randomly drawn: a joker, no tribute"] -.- via((" "))
    od ---|yes| via
    plus ~~~ note
    via --> free
    od -->|no| chosen{"Chosen by a player<br/>or randomly drawn?"}
    chosen -->|yes| hash["# tributed"]
    chosen -->|no| free["Can fight again"]
    classDef info fill:#f9a82526,stroke:#f9a825,stroke-dasharray:4 3
    classDef cut fill:#9e9e9e,stroke:#9e9e9e,font-size:0px
    class note info
    class via cut
```

## Example

A box with every kind of pair, drawn by the program:

<table>
  <tr>
    <td width="420" align="center" valign="top"><img src="../../examples/rules.png" width="400" alt="Seven pairs: the starter and a Pichu and Pikachu in soul overdrive, an alive pair, a shiny, a dead pair, a tributed pair and a missed encounter"></td>
    <td valign="middle">
      From top to bottom:
      <ol>
        <li><b>Duo</b>, the starter: in soul overdrive with the childhood friend clause.</li>
        <li><b>Breeze</b>: alive.</li>
        <li><b>Spark</b>: Pichu and Pikachu, the same evolution line, so in soul overdrive with its clause. Pikachu is shiny.</li>
        <li><b>Dash</b>: Zigzagoon is shiny.</li>
        <li><b>Buddy</b>: dead.</li>
        <li><b>Blade</b>: tributed, with the tributes clause.</li>
        <li><b>Route 3</b>: a missed encounter.</li>
      </ol>
    </td>
  </tr>
</table>
