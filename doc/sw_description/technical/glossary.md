# Glossary

The words of the game and of the program, as the code, the messages and these pages use them.

## The game

| Term | Meaning |
|---|---|
| **Nuzlocke** | A self-imposed challenge for Pokémon games: only the first Pokémon of each place can be caught, and a Pokémon that faints is dead. See [Rules and clauses](../functional/rules.md). |
| **Soul Link** | A Nuzlocke for two players, each in their own game: the Pokémon caught in the same place are linked, and if one dies the other dies too. |
| **Soullocke** | A Soul Link Nuzlocke, what this program is for. |
| **Run** | One playthrough, from `init_run` to `end_run`. In the program, a `*_run_generated/` folder. |
| **Romhack** | A game modified by fans. The run takes the name of the romhack and the data of its base game. |
| **Encounter** | The first Pokémon found in a place, the only one that can be caught there. |
| **Static encounter** | A Pokémon that is always in the same place and is met once (a legendary, a gift). Mark `|`. |
| **Missed encounter** | A place whose Pokémon wasn't caught. `MISSED` in the Pokémon cell. |
| **Shiny** | A Pokémon with rare colours. `*` after its name. |
| **Shiny kept apart** | A shiny caught outside the first encounter, kept in a row of its own until it replaces a living pair. Mark `~`. |
| **Gym leader, leader** | A trainer the players fight in order; each gym gives a medal. The Elite Four counts as one more leader, with no number. |
| **Elite Four** | The last group of trainers and the champion. Some games give it another name (`elite_four_name`: Champion Cup). |
| **Level cap** | The highest level the Pokémon may have before the next leader: the leader's strongest Pokémon by default (`upper_cap`), or the players' own. |
| **Wipe** | When no pair of the whole list can fight any more: game over. |
| **Defeat** | When the whole team dies against a leader while other pairs can still fight: the players retry the leader. |

## The program

| Term | Meaning |
|---|---|
| **Pair** | A row of the list: `Pokémon 1 | Nickname | Pokémon 2 | Location`. The nickname names the pair. |
| **Team** | The 1 to 6 pairs chosen for a gym in gym_start, saved in `gym_list.xlsx`. |
| **Mode** | One of the commands the players use (`init_run`, `box`, `gym_start`, `gym_finish`, `encounters`, `switch_run`, `end_run`), each a module of `app/modes/` with `run()`. |
| **Dev command** | A command that looks after the project (`init`, `install_dependencies`, `build_docsite`, `clean_project`), in `app/dev_commands/`. |
| **Active run** | The run the modes work on: the only one, or the one named in `.active_run`. |
| **Box** | The image of every pair of the run (`box.png`). |
| **Marks** | The signs after a nickname, the only record of what happened to a pair: `+` dead, `#` tributed, `^` soul overdrive, `~` shiny kept apart, `|` static encounter (`core/pairs.py`). |
| **Clause** | An optional rule of this program, asked by init_run and off unless chosen: tributes, soul overdrive, childhood friend. |
| **Tribute** | With the tributes clause, a pair that can't fight any more after a gym won: three per gym, chosen by the players or drawn. Mark `#`, drawn in gold. |
| **Draw** | The random choice of a tribute among the living pairs of the team, shown as a roulette. |
| **Soul overdrive** | With its clause, a pair of the same Pokémon or evolution line: it can't be tributed, and if drawn it's a joker. Mark `^`. |
| **Joker** | A pair in soul overdrive that comes out of the draw: no tribute that time. |
| **Childhood friend** | With its clause, the starter pair, always in soul overdrive. |
| **Milestone** | The places where Pokémon can be caught before a leader is beaten (`encounters_milestones.json`): what encounters mode shows. |
| **Summary** | The image end_run makes from the gym images, in the order fought. |
| **History** | Copies of ended runs kept in `history/`, as a record; they can't be played again. |
| **Shared sprites** | The Pokémon images every run uses, in `shared_sprites/`. |
| **Scratch folder** | A copy of `app/` somewhere else, to try things without touching the real runs. |
| **pre-commit** | The [framework](https://pre-commit.com) that runs the checks of `.pre-commit-config.yaml` before a commit. Not the same as the `precommit` skill, which is one of those checks. |
| **Git hook** | A script git runs by itself at some step, here before each commit. `init` and `install_dependencies` offer to install it ([Checks before a commit](../setup/checks.md)). |
| **Guardrail** | A rule that's checked by a program, not just written: the git hook, and Claude Code's permissions and hooks (ADR-17). |
| **Run guard** | The Claude Code hook `run_guard.py`, which stops Claude from changing the owner's runs without a backup and a yes. |
| **ADR** | Architecture Decision Record: a design decision and why ([ADR](ADR.md)). |
| **Spec** | What a feature has to do, approved before it's built ([Specs](../specs/overview.md)). |
