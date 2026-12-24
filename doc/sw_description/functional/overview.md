# Overview

A **Soullocke** (Soul Link Nuzlocke) is a Pokémon challenge for two players. Each one catches a Pokémon in the same location, and the two are linked as a pair: if one dies, so does the other. [Rules and clauses](rules.md) has the rules, and the optional ones of this program.

Pokémon Soullocker keeps no score by itself. The players write their pairs in an Excel list, and the program turns it into images to share: the whole box, the team for each gym and the encounters left.

## Terms

| Term | Meaning |
|---|---|
| **Run** | One playthrough of one game by two players. There can be several in the project, and one of them is active. |
| **Pair** | The two linked Pokémon, one of each player, with a shared nickname. One row of the list. |
| **Encounter** | The chance to catch a pair in a location. It's *left* until both Pokémon are written down, unless it was missed. |
| **Dead pair** | A pair that fainted. It can't be used in a gym. |
| **Missed encounter** | A location where the chance was lost. |
| **Static encounter** | An extra pair met in a fixed place, like Snorlax, marked <code>&#124;</code> after its nickname. Never an encounter left. See [Rules and clauses](rules.md#static-encounters-and-shinies-kept-apart). |
| **Shiny kept apart** | An extra shiny, marked `~` after its nickname, that can replace a living pair later. It can't fight until then. See [Rules and clauses](rules.md#static-encounters-and-shinies-kept-apart). |
| **Leader** | Whoever has a team in the list: each gym leader, plus the Elite Four with the champion, which count as one leader. |
| **Tributed pair** | A pair of a gym's team that can't fight any later leader, marked `#` after its nickname. Only with the optional [tributes clause](rules.md#the-tributes-clause). |
| **Soul overdrive** | A pair that is never tributed, marked `^` after its nickname: the same Pokémon or evolution line, or the starter. Only with the optional [soul overdrive clause](rules.md#the-soul-overdrive-clause). |
| **Level cap** | The highest level allowed for now. It's the next leader's, unless you type your own in box mode, which lasts until the next gym. |

## Modes

| Mode | What it does | Asks for | Result |
|---|---|---|---|
| [init_run](init_run.md) | Sets up a new run and downloads its images | Base game, romhack, generations, clauses, players | The lists and everything the other modes need |
| [box](box.md) | Draws every pair | Level cap | `images/box.png` |
| [gym_start](gym.md#gym_start) | Saves and draws the team for a leader, before the fight | Leader and team | The team in `gym_list.xlsx` and its image in `images/gyms` |
| [gym_finish](gym.md#gym_finish) | Marks how the fight ended | Deaths and, with the tributes clause, the tributes | The image of how it ended in `images/gyms`, and the marks in `pokemon_list.xlsx` |
| [encounters](encounters.md) | Draws the encounters left, as a list and on the map | Nothing | `images/encounters_left.png` and `images/encounters_map.png` |
| [switch_run](switch_run.md) | Chooses the run to use, if there are several | The run | The other modes use that run |
| [end_run](end_run.md) | Ends the run in use | History, shared Pokémon, confirmation | `summary.png`, in the history if kept; one run less |

There are also four [dev commands](dev-commands.md), which look after the project: `init` gets it ready the first time, `install_dependencies` installs the Python packages that are missing, `build_docsite` builds the website of the documentation, and `clean_project` removes every run, the history and the downloads, to test the program from scratch.

## Life of a run

1. `init_run`, once. The first time you use the program, the dev command `init` goes before it.
2. While playing: fill in the pairs in Excel, then use `box` and `encounters` as often as you like, in any order, and `gym_start` before each leader and `gym_finish` after it.
3. `end_run`, when it's over: it makes the summary image and removes the run.

You can have several runs at once: use `init_run` for each one, and [switch_run](switch_run.md) to go from one to another.

### State machine

The diagram, and what decides each state in the code, are in [Run states](../technical/run-states.md).

The program works out the state of each run from its files:

| State | How it's recognised | Modes that work |
|---|---|---|
| No run | There's no `<name>_run_generated` folder | None |
| Unfinished run | The folder exists, but without `run_config.json` | `end_run` |
| Run ready, between gyms | There's a valid `run_config.json`, and its `progress.started` is empty | `box`, `gym_start`, `encounters`, `end_run`. `gym_finish` says there's no gym to finish. |
| Run ready, gym started | `progress.started` names the leader `gym_start` saved a team for | `gym_finish`, `gym_start` only with that leader, and `box`, `encounters` and the menu, which remind you to finish it. `end_run` too: a run can end in the middle of a gym. |

Once every leader has a saved team, the run stays between gyms: `gym_start` says there are no leaders left.

Every file of a run is in one folder of the project, `<name>_run_generated`, where the name is the romhack's or, without one, the base game's. The documents write paths such as `images/box.png` from inside it. With several runs, there's one folder for each.

`init_run` always works, as it sets up another run, and so does `switch_run` if there are several.

Cancelling `init_run` during its questions creates nothing.

`end_run` also works without a run, but only to offer to delete the downloaded Pokémon.

## Rules that apply to every mode

- **The Excel lists are the source of truth.** Each mode reads them again, so a change counts from the next image on. Only the clauses and the progress of the run are kept elsewhere ([run_config.json](../technical/run-config.md)).
- **A new image replaces the previous one** with the same name.
- **A wrong answer is never fatal.** The program says what's wrong and asks again.
- **Ctrl+C cancels** at any question.
- **Internet is needed** for `init` and `init_run`, and in other modes only for images that haven't been downloaded yet.
