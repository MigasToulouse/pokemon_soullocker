# Rules and clauses

The program doesn't enforce any rule: you play by them, and write in the lists what happened. It draws the result, and some marks change what it lets you do, like choosing a team.

<table>
  <tr>
    <td width="240" align="center" valign="top"><img src="../../examples/rules.png" width="222" alt="Seven pairs: the starter and a Pichu and Pikachu in soul overdrive, an alive pair, a shiny, a dead pair, a tributed pair and a missed encounter"></td>
    <td valign="top">
      Every kind of pair, from top to bottom:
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

## The basic rules

These are the usual rules of a Nuzlocke and of a Soul Link. Many groups change some of them: agree on yours before you start.

### Nuzlocke

| Rule | What it means | In the program |
|---|---|---|
| **First encounter only** | In each place, you can only catch the first Pokémon you find. If it flees or faints, there's no other chance there. | One row per location in `pokemon_list.xlsx`. A lost chance is `MISSED` as the nickname. |
| **Fainted is dead** | A Pokémon that faints is dead: it's released, or left in a box forever. | `+` after the nickname: drawn in grey, under a tombstone, and it can't be chosen for a gym. |
| **Nicknames** | Every Pokémon gets a nickname, so you get attached to it. | The Nickname column. |
| **Game over** | If every Pokémon you can use is dead, the run is lost. | – |

Common extras:

| Rule | What it means | In the program |
|---|---|---|
| **Shiny clause** | A shiny Pokémon can always be caught, even if it isn't the first of its place. | `*` after its name: drawn with stars. |
| **Dupes clause** | If the first Pokémon of a place is one you already have, you can look for another one. | – |
| **Level cap** | Your Pokémon can't be above the level of the next leader's strongest (or weakest) Pokémon. | `box` shows it, and moves it on after every gym. |

### Soul Link

A **Soullocke** (Soul Link Nuzlocke) is played by two players, each in their own game.

| Rule | What it means | In the program |
|---|---|---|
| **Linked pairs** | The Pokémon that both players catch in the same place are a pair, with a shared nickname. | One row: Pokémon 1, nickname, Pokémon 2, location. |
| **Shared fate** | If one Pokémon of a pair dies, the other one dies too. If one player misses the encounter, the pair is lost. | One `+` for the whole pair; `MISSED` for both. |
| **Teams in pairs** | If a Pokémon is in your team, its pair must be in the other player's team. | The gym teams are pairs: `gym_start` saves both. |
| **No shared types** | Often, two pairs in the team can't share a type, so that the teams stay different. | – |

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
| 0 | one chosen by each player, and one drawn |
| 1 | one chosen by the player whose Pokémon didn't die (both together, if both did), and one drawn |
| 2 | only the drawn one |
| 3 or more | none |

- **Without it,** the same pairs can fight every leader, and no pair is tributed.
- **With it,** [gym_finish](gym.md#2-the-tributes) asks for the tributes after each fight, [gym_start](gym.md#2-the-team) doesn't let you choose them again, and the images draw them in gold (see [Images](images.md)). A tributed pair that dies later is `#+`.
- **To free a tributed pair,** remove its `#`.

### The soul overdrive clause

A pair whose two Pokémon are the same, or of the same evolution line (Pichu and Pikachu, Onix and Steelix), goes into **soul overdrive**: *the bond of this pair is bursting with energy: their souls nullify tributes.* It's only asked with the tributes clause, as it changes it.

- **The mark** is `^` after the nickname in `pokemon_list.xlsx` (see [the marks](lists.md#marks)). [box](box.md), [gym_start](gym.md#gym_start) and [gym_finish](gym.md#gym_finish) add it when they start, and say why. You can add it by hand too.
- **The evolution line** comes from PokeAPI, once per species, and is kept in `shared_sprites/pokemon/evolutions.json`. A regional form (`Meowth-g`) isn't the line of the usual one (`Meowth`). Without internet, the pair is checked again the next time.
- **Only you remove it.** The nicknames that have had `^` are kept in `progress.overdrive` of [run_config.json](../technical/run-config.md), so the program never adds it to them again.
- **Never tributed:** it can't be chosen, and it's a joker in the random draw: if the draw falls on it, there's no random tribute that time. A `#` next to it doesn't count: `Rocky^#` can fight. It can still die like any other pair (`Rocky^+`, drawn as dead), and its death counts as one.
- **In the images:** like `Spark` above; see [Images](images.md). The line around the Pokémon can be made thinner or turned off in [config.json](../technical/config.md).

### The childhood friend clause

The starter pair (at the location `Starter`, the first row of `pokemon_list.xlsx`) is in soul overdrive, whatever its Pokémon are: *your lifelong friendship overflows the soul: tributes have no effect.* It's only asked with the soul overdrive clause.

- **With it,** the starter gets `^` (`Duo` above) and can go on fighting unless it dies. If the draw falls on it, gym_finish celebrates it as your childhood friend.

### How a pair of the team ends a gym

With the tributes clause, gym_finish decides it like this:

```mermaid
flowchart TD
    pair(["A pair of the team"]) --> dead{"Died in<br/>the fight?"}
    dead -->|yes| plus["+ dead<br/>(takes the place of a tribute)"]
    dead -->|no| od{"In soul overdrive?<br/>^ after the nickname"}
    od -->|yes| joker["Can't be chosen.<br/>Drawn: a joker, no tribute"]
    od -->|no| chosen{"Chosen by<br/>a player or drawn?"}
    chosen -->|yes| hash["# tributed"]
    chosen -->|no| free["Can fight again"]
    joker --> free
```
