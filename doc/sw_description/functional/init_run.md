# init_run mode

Sets up a new run. It first asks everything, then does the rest by itself, so it can be left running.

**Needs:** a clean project, without `resources` or `output`, and internet. If there's already a run, even an unfinished one, it says so and stops without changing anything. Use [reset](reset.md) first.

**It doesn't install anything.** The command [init](commands.md) has to be used once before it, which the launchers do by themselves. They also start `init_run` when there's no run. If a Python package is missing, it says which and asks you to use `install_dependencies`. If only the optional `rembg` is missing, it mentions it and goes on.

## Flow

```mermaid
flowchart TD
    start(["init_run"]) --> clean{"Is there<br/>already a run?"}
    clean -->|yes| stop1(["Stops: use reset first"])
    clean -->|no| packages{"Is the program<br/>ready?"}
    packages -->|no| stop3(["Stops: use init or<br/>install_dependencies first"])

    subgraph questions["Questions: nothing created yet"]
        game["1. Game"] --> gens["2. Generations"] --> rules["3. Rules<br/>winners, level cap"] --> who["4. Players<br/>gender and name"]
    end
    packages -->|yes| game

    who --> data{"Are the levels and<br/>locations files there?"}
    data -->|no| rebuild["Download the data<br/>and make them again"]
    rebuild -->|fails| stop2(["Stops: project still clean"])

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
| 1 | Which game? | The name in any usual form: `Emerald`, `pokemon emerald`, `omega ruby` | Asks again |
| 2 | Up to which generation? | 1 to 9 | The generation of the Pokémon that can be caught in the game. Remakes use the original's: FireRed is 1. |
| 3 | Are winners banned? | `yes` / `no`, `y` / `n` | No |
| 3 | Is the level cap each leader's lowest or highest level? | `min` / `max`, `-` / `+` | `max` |
| 4 | Gender and name of each player | `boy` / `girl`, `b` / `g`, and any name | Asks again |

Both players may have the same gender. Nothing has been created for the run until the last answer, so cancelling before that leaves the project clean.

**Winners banned** means that a pair used against one leader can't be used against another.

## What it does next

1. **Folders and lists.** Creates them, with headers and hints.
2. **Leaders.** Downloads the image of each leader and of the Elite Four with the champion, and each leader's medal.
3. **Locations and leaders in the lists.** Fills in the Location column of `pokemon_list.xlsx` and the Leader column of `gym_list.xlsx`.
4. **Pokémon.** Downloads every Pokémon up to the chosen generation and adds the drop-down lists.
5. **Players.** Downloads the game's main character for each player.
6. **Run config.** Saves the choices. This is always last: if `init_run` is interrupted before it, the run isn't valid and needs a `reset`.

It ends with a line such as `Ready: Ana / Beto - Emerald (up to 3rd gen, 386 Pokémon)`.

## Images of trainers

- **From X/Y on**, including the remakes made since then, leaders and players are 3D renders. The few without one get a sprite, and `init_run` lists them.
- **In older games** they're sprites, in the style of that game when there's one.
- To use your own, replace the file in `resources/sprites/leaders` or `resources/sprites/trainers`, keeping its name.

## If a download fails

The run goes on. At the end of each group a warning says what failed, why, and where to save an image of your own. Missing Pokémon and medals are tried again when they're first drawn.
