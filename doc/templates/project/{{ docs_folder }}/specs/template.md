# [[Feature name]]

- **Status:** Draft | Approved | Done
- **Date:** [[DATE]]
- **Parts:** [[the modules, commands or screens it changes]]
- **ToDo item:** [[the line of the ToDo it comes from, if any]]

Process: written as Draft; the owner answers the open questions and approves it (Approved) before any code; each
acceptance criterion becomes at least one test; when merged (Done), what it explains moves into the documentation
and the design choices into the ADRs. The spec isn't kept up to date afterwards.

## Why

One or two sentences: the users' problem, not the solution.

## User stories

- As [[a user]], when [[situation]], I [[do something]] and see [[result]].

## Rules

Numbered (R-1, R-2...) so tests and questions can name them, each in one of the
[EARS](https://alistairmavin.com/ears/) patterns. Messages exactly as the program will show them.

| Pattern | Wording |
|---|---|
| Always | The [[part]] shall [[do]]. |
| Event | When [[something happens]], the [[part]] shall [[do]]. |
| State | While [[a state]], the [[part]] shall [[do]]. |
| Option | Where [[a setting is on]], the [[part]] shall [[do]]. |
| Unwanted | If [[something wrong]], then the [[part]] shall [[do]]. |

- **R-1:** ...

## Acceptance criteria

Each one becomes a test (its docstring). Given / when / then, with real values, and the rules it checks.

- **AC-1:** Given [[state]], when [[the user does]], then [[result]]. (R-1)

## Edge cases

Limits (0, 1, the maximum), settings on and off, repeats, wrong input (empty, nonsense), files (missing, locked,
edited by hand), data from older versions.

- ...

## Examples

The images, screenshots or sample outputs of the documentation this feature adds or changes, as the data that makes
them (so a script can make them again), with their caption. "None" if nothing changes.

- ...

## Out of scope

What this feature doesn't do, so nobody builds it.

## Design

Only what's needed to agree: a mock-up, new settings or data fields, the functions added or changed.

## Open questions

Answered by the owner before Approved.

- ...
