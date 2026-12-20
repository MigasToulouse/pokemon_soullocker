# Overview

A **Soullocke** (Soul Link Nuzlocke) is a Pokémon challenge for two players. Each one catches a Pokémon in the same location, and the two are linked as a pair: if one dies, so does the other.

Pokémon Soullocker keeps no score by itself. The players write their pairs in an Excel list, and the program turns it into images to share: the whole box, the team for each gym and the encounters left.

## Terms

| Term | Meaning |
|---|---|
| **Run** | One playthrough of one game by two players. A project folder holds one run at a time. |
| **Pair** | The two linked Pokémon, one of each player, with a shared nickname. One row of the list. |
| **Encounter** | The chance to catch a pair in a location. It's *left* until both Pokémon are written down, unless it was missed. |
| **Dead pair** | A pair that fainted. It can't be used in a gym. |
| **Missed encounter** | A location where the chance was lost. |
| **Leader** | Whoever has a team in the list: each gym leader, plus the Elite Four with the champion, which count as one leader. |
| **Winner** | A pair with a place in a leader's saved team. |
| **Level cap** | The highest level allowed for now. It depends on the next leader. |

## Modes

| Mode | What it does | Asks for | Result |
|---|---|---|---|
| [init_run](init_run.md) | Sets up a new run and downloads its images | Game, generations, rules, players | The lists and everything the other modes need |
| [box](box.md) | Draws every pair | Level cap | `output/box.png` |
| [gym](gym.md) | Saves and draws the team for a leader | Leader and team | `output/gyms/<leader>.png` and the team in `gym_list.xlsx` |
| [encounters](encounters.md) | Draws the encounters left | Nothing | `output/encounters_left.png` |
| [reset](reset.md) | Removes the run | Backup, confirmation | A clean project |

There are also three [commands](commands.md), which look after the program and don't touch the run: `init` gets it ready the first time, `install_dependencies` installs the Python packages that are missing, and `build_docsite` builds the website of the documentation.

## Life of a run

1. `init_run`, once. The first time you use the program, the command `init` goes before it.
2. While playing: fill in the pairs in Excel, then use `box`, `gym` and `encounters` as often as you like, in any order.
3. `reset`, to start another run.

```mermaid
stateDiagram-v2
    direction LR
    state "Clean project" as Clean
    state "Unfinished run" as Unfinished
    state "Run ready" as Ready

    [*] --> Clean
    Clean --> Unfinished: init_run creates the folders
    Unfinished --> Ready: init_run saves run_config.json
    Ready --> Ready: box, gym, encounters
    Ready --> Clean: reset
    Unfinished --> Clean: reset
```

The program works out the state of the run from the files:

| State | How it's recognised | Modes that work |
|---|---|---|
| Clean project | Neither `resources` nor `output` exists | `init_run` |
| Unfinished run | One of them exists, but not `run_config.json` | `reset` |
| Run ready | There's a valid `run_config.json` | `box`, `gym`, `encounters`, `reset` |

Cancelling `init_run` during its questions leaves the project clean.

`reset` also runs on a clean project, but it only says there's nothing to do.

## Rules that apply to every mode

- **The Excel lists are the source of truth.** Each mode reads them again, so a change counts from the next image on. Only the rules and the progress of the run are kept elsewhere ([run_config.json](../technical/run-config.md)).
- **A new image replaces the previous one** with the same name.
- **A wrong answer is never fatal.** The program says what's wrong and asks again.
- **Ctrl+C cancels** at any question.
- **Internet is needed** for `init` and `init_run`, and in other modes only for images that haven't been downloaded yet.
