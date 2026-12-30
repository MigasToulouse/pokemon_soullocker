# [Feature name]

- **Status:** Draft | Approved | Done
- **Date:** YYYY-MM-DD
- **Modes:** the modes and files it changes
- **ToDo item:** the line of `doc/ToDo.md` it comes from, if any

## Why

One or two sentences: the players' problem, not the solution.

## User stories

What the players do and see, one line each.

- As players, when [situation], we [do something] and see [result].

## Rules

What the program does, numbered (R-1, R-2...) so tests and questions can name them, each in one of the
[EARS](https://alistairmavin.com/ears/) patterns (Easy Approach to Requirements Syntax). Messages exactly as the
program will print them.

| Pattern | Wording | Example |
|---|---|---|
| Always | The [mode] shall [do]. | gym_start shall draw six rows. |
| Event | When [something happens], the [mode] shall [do]. | When every Pokémon of the team died, gym_finish shall draw the next `_defeat` image. |
| State | While [a state], the [mode] shall [do]. | While a gym is started, box shall remind the players to use gym_finish. |
| Option | Where [a clause or setting is on], the [mode] shall [do]. | Where the tributes clause is on, gym_start shall take six pairs. |
| Unwanted | If [something wrong], then the [mode] shall [do]. | If pokemon_list.xlsx is open, then box shall ask to close it and retry. |

- **R-1:** ...

## Acceptance criteria

Each one becomes a test (its docstring). Given / when / then (the Gherkin form), with real names and numbers, and
the rules it checks.

- **AC-1:** Given [run state], when [the user types or does], then [files, image, message]. (R-1)

## Edge cases

Limits (0, 1, 6 pairs; the Elite Four, with no number or medal), the clauses (tributes, soul overdrive, childhood
friend), repeats, typed answers (Enter, a number, nonsense), files (missing, locked, edited by hand), older runs
without the new keys.

- ...

## Examples

The images of `doc/examples/` this feature adds or changes, as entries of `.claude/skills/make-examples/examples.json`
(`game`, `kind`, `rows` with their marks, `leader`, `level_cap`, `options` passed to `render` such as `notes`, `won`,
`defeat`, `wiped`), with the caption and the pages that show it. "None" if no image changes.

- ...

## Out of scope

What this feature doesn't do, so nobody builds it.

## Design

Only what's needed to agree: the image (a mock-up in a scratch folder), the new keys of `config.json` or
`run_config.json`, the functions added or changed.

## Open questions

Answered by the owner before Approved.

- ...
