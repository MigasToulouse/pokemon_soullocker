# init_run mode

Sets up a new run. It first asks everything, then does the rest by itself, so it can be left running.

**Needs:** internet. If there are other runs, they stay as they are, and the new one becomes the active one (see [switch_run](switch_run.md)).

**It doesn't install anything.** The dev command [init](dev-commands.md) has to be used once before it, which the launchers do by themselves. They also start `init_run` when there's no run. If a Python package is missing, it says which and asks you to use `install_dependencies`. If only the optional `rembg` is missing, it mentions it and goes on.

## Flow

```mermaid
flowchart TD
    start(["init_run"]) --> packages{"Is the program<br/>ready?"}
    packages -->|no| stop3(["Stops: use init or<br/>install_dependencies first"])

    subgraph questions["Questions: nothing created yet"]
        game["1. Base game<br/>and romhack"] --> gens["2. Generations"] --> rules["3. Clauses<br/>level cap, optional ones"] --> who["4. Players<br/>gender and name"]
    end
    packages -->|yes| game

    who --> data{"Are the levels and<br/>locations files there?"}
    data -->|no| rebuild["Download the data<br/>and make them again"]
    rebuild -->|fails| stop2(["Stops: nothing created"])

    subgraph work["No more questions"]
        folders["5. Folders and lists"] --> leaders["6. Leaders and medals,<br/>locations in the list"] --> pokemon["7. Pokémon images<br/>and drop-down lists"] --> trainers["8. Players' characters"] --> config["9. run_config.json"]
    end
    data -->|yes| folders
    rebuild --> folders
    config --> ready(["Ready"])
```

## Questions

| # | Question | Answers | Enter |
|---|---|---|---|
| 1 | Which is the base game? | The name in any usual form: `Emerald`, `pokemon emerald`, `omega ruby` | Asks again |
| 1 | What's the romhack's name? | Any name with letters or numbers, of up to 50 characters | It's not a romhack: the base game is played as it is |
| 2 | Up to which generation? | 1 to 9 | The generation of the Pokémon that can be caught in the game. Remakes use the original's: FireRed is 1. |
| 3 | Is the level cap each leader's lowest or highest level? | `min` / `max`, `-` / `+` | `max` |
| 3 | Do you want the winners clause? | `yes` / `no`, `y` / `n` | No |
| 3 | Only with the winners clause: do you want the childhood friend clause too? | `yes` / `no`, `y` / `n` | No |
| 4 | Gender and name of each player | `boy` / `girl`, `b` / `g`, and any name | Asks again |

Both players may have the same gender. Nothing has been created for the run until the last answer, so cancelling before that changes nothing.

**The romhack** only gives its name to the run: the leaders, levels and locations are the base game's. If the romhack changes them, correct `levels` in [run_config.json](../technical/run-config.md) and the locations in `pokemon_list.xlsx`.

**The folder of the run** is `<name>_run_generated`, in the project. The name is the romhack's or, without one, the base game's. Spaces and symbols that can't be in a file name become `_`: *Radical Red 4.1* gives `Radical_Red_4_1_run_generated`. If there's already a run with that name, it asks for another one, so you can have two runs of the same game.

Section 3 is called **Clauses**, with a subsection for each question: *Level cap*, *Winners clause* and *Childhood friend clause* (only with the winners clause).

### The optional clauses

**They aren't standard Nuzlocke or Soul Link rules:** they're extras of this program. Both are off unless you say yes, and are chosen here, once for the whole run.

**The winners clause:** a pair that has fought a leader can't be used against another one, for those who want a harder run.

- **Without it,** the same pairs can fight every leader, and no pair is marked as a winner.
- **With it,** [gym](gym.md) doesn't let you choose those pairs again, and [box](box.md) draws them in gold, with a medal.

**The childhood friend clause:** the starter pair is never a winner. It's only asked with the winners clause, as it changes it.

- **The starter pair** is the one at the location `Starter`, the first row of `pokemon_list.xlsx` in every game.
- **With it,** gym lets you choose that pair against every leader, and box never draws it in gold.

## What it does next

1. **Folders and lists.** Creates them, with headers and hints.
2. **Leaders.** Downloads the image of each leader and of the Elite Four with the champion, and each leader's medal.
3. **Locations and leaders in the lists.** Fills in the Location column of `pokemon_list.xlsx` and the Leader column of `gym_list.xlsx`.
4. **Pokémon.** Downloads every Pokémon up to the chosen generation and adds the drop-down lists. The ones from earlier runs are in `shared_sprites` and aren't downloaded again, so this is only slow the first time.
5. **Players.** Downloads the game's main character for each player.
6. **Run config.** Saves the choices. This is always last: if `init_run` is interrupted before it, the run isn't valid and needs an `end_run`.

It ends with a line such as `Ready: Ana / Beto - Emerald (up to 3rd gen, 386 Pokémon)`, with the romhack's name if there is one.

## Images of trainers

- **From X/Y on**, including the remakes made since then, leaders and players are 3D renders. The few without one get a sprite, and `init_run` lists them.
- **In older games** they're sprites, in the style of that game when there's one.
- To use your own, replace the file in `resources/sprites/leaders` or `resources/sprites/trainers`, keeping its name.

## If a download fails

The run goes on. At the end of each group a warning says what failed, why, and where to save an image of your own. Missing Pokémon and medals are tried again when they're first drawn.
