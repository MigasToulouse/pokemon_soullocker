# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository. It holds the
rules; the detail, module by module, is in `doc/sw_description/technical/code-guide.md`: read the section of what
you're about to change before changing it.

## What this is

A Python CLI (package `app/` + one launcher each for Windows and Linux, the only systems supported: ADR-14) that renders PNG tables for a two-player Pokémon Soul Link
Nuzlocke ("Soullocke"): each row is a linked pair `Pokémon 1 | Nickname | Pokémon 2 | Location`.

| Where | What |
|---|---|
| `readme.md` | The guide for players. No requirements and never uv there |
| `doc/README.md` | Home of the website: an index of every section |
| `doc/sw_description/functional/` | What each mode does, one file per topic (Q&A in `questions.md`, errors in `errors.md`) |
| `doc/sw_description/setup/` | uv, `.venv`, packages, tests, code style |
| `doc/sw_description/technical/` | Architecture, with Mermaid diagrams; `code-guide.md` (the detail), `ADR.md` (decisions), `glossary.md` |
| `doc/sw_description/specs/` | Specs of features before they're built |
| `doc/examples/` | The example images, made with the program (how: code guide, *Documents and example images*) |
| `doc/doc_site/` | The website, made with MkDocs; its output `site/` is committed: rebuild it with every documentation change and after the tests. A new page goes in the `nav` of `mkdocs.yml` |
| `doc/ToDo.md` | Planned work |

Keep the documents in step with the code.

## Commands

```bash
python -m app init_run      # game, generation, players, clauses -> <run>/
python -m app box           # level cap -> <run>/images/box.png
python -m app gym_start     # leader, team -> gym_list.xlsx + images/gyms/gym<n>_<Leader>_start.png
python -m app gym_finish    # deaths, tributes -> _end.png (or _defeat.png), marks in pokemon_list.xlsx
python -m app encounters    # rows missing a Pokémon -> encounters_left.png + encounters_map.png
python -m app switch_run [name]
python -m app end_run       # summary.png, then deletes the run (optional copy in history/)
python -m app init | install_dependencies | build_docsite | clean_project   # dev commands
```

Also `uv run <mode>` and `uv run soullocker` (the menu): `[project.scripts]` of `pyproject.toml`, where new modes and
dev commands go too. The interactive modes read stdin: pipe the answers and always name the mode
(`printf 'Emerald\n\n1\nmax\nno\n\nboy\nA\ngirl\nB\n' | python -m app init_run`). Try things by hand only in a scratch
copy (the `scratch` skill), never in the owner's runs (`*_run_generated/`).

## Rules for the code

- PEP 8, lines up to 120 characters, Ruff (with the security rules `S`) and Vulture must pass. No `ruff format`.
- Type hints in every function except the tests, with `from __future__ import annotations` (not in `__main__.py`).
  Shared types: `Row`, `Config`, `Leader`, `Color`, `Point`, `Font`.
- Docstrings only where the name doesn't explain the function.
- Imports go one way: `core <- run, imaging <- downloads <- rendering <- modes <- cli`, and `core <- dev_commands <- cli`.
- Standard library only in `core/`, `cli.py`'s imports, and `dev_commands/init.py`, `install_dependencies.py` and
  `clean_project.py`.
- Every path, file name, URL, limit and style value is in `app/config.json` (games in `app/static/data/games.json`),
  read only through `core/settings.py`. No magic numbers.
- Run paths through the module, `paths.X`, never imported names (they change with the run).
- Downloads saved with `files.save_whole`; the lists, images and moves with `files.retry_if_locked`; folders removed
  with `files.remove_folder`. An exception caught without a reason is logged (`from ..core.log import log`).
- `init_run` asks every question before creating or downloading anything.
- `app/static/data/` is rebuilt by `downloads/static_data.py` identical to the committed files: check it after
  changing either.
- The nickname marks live in `core/pairs.py`: `+` dead, `#` tributed, `^` soul overdrive (nullifies `#`), `~` shiny
  kept apart, `|` static encounter, `MISSED`. Pokémon cells: `*` shiny, `-f`/`-m` gender, `-a`/`-g`/`-h`/`-p`
  region. Only gym_finish writes `+` and `#`.
- The tributes, soul overdrive and childhood friend clauses are optional: the documentation never presents them as
  part of every run.
- `core/terminal.py` is never tested on the real shell files: use fakes or the `computer` fixture.

## Rules for the tests

- In `app/testing/`, four types: `unit_testing`, `integration_testing`, `errorhandling_testing`, `security_testing`.
  `run_tests.py` runs them and makes the reports in `app/testing/reports/`, committed as evidence (coverage goal:
  100%, every type together).
- Every test starts with a docstring whose first paragraph is its case: the input and what's expected.
- Tests with every new feature; with every bug fixed, one that fails without the fix. A problem found and not fixed is
  `xfail(strict=True, reason="Finding: ...")`.
- Tests replicate real cases and never force a line: a line no real case reaches is dead code.
- Test file names are unique across the folders. Use the fixtures of `conftest.py` (`answers`, `internet`, `new_run`,
  `game`, `draw`, `watch`, `computer`, `nuzlocke_files()`); never the real internet, runs or other programs.

## Decisions, specs and agents

- `doc/sw_description/technical/ADR.md` (Architecture Decision Records) holds the owner's design decisions (ADR-1,
  ADR-2...), with their context and consequences. Read it before changing a design, and don't go against an accepted
  one: say so and ask. No ADR, spec or skill overrides a security standard: only the owner can set one aside
  (ADR-18). When the owner decides something new about the design, add it there (Accepted, with the date); a
  recommendation the owner hasn't decided on is Proposed.
- A feature that changes what a mode does or adds a mode, dev command, clause or kind of image starts with a spec in
  `doc/sw_description/specs/` (copy `template.md`; how in its `overview.md`), approved by the owner before any code.
  Fixes, wording, colours, regenerating images and run data don't need one.
- Work alone on small changes, questions and run data. The agents in `.claude/agents/`, each with its own memory in
  `.claude/agent-memory-local/` (on this computer only, git-ignored):
  - `tester`: only when the owner says a feature's implementation is finished: writes the user stories and edge
    cases (from the spec, if there is one), shows them, then writes and runs the tests;
  - `website-dev`: when a feature is finished, or after a fix or change to a functionality that was already finished;
  - `code-reviewer`: before every commit; fix what it finds or tell the owner.
  Tell each one what the owner asked, the files changed and the spec, so it doesn't start from nothing.
- **Procedures are scripts (ADR-13):** anything done the same way more than once (a fixed procedure, or commands
  needed a second time) becomes a skill in `.claude/skills/<name>/`: a script that does the work and prints only a
  short summary, and a `SKILL.md` with a one-line description and the command. Scripts use the standard library or
  the project's `.venv` (`uv run python`), work on Windows and Linux, never hold personal paths (relative, or worked out
  when they run; `%TEMP%` in messages), and are tried before use, once where they must fail. A skill acting outside
  the computer or needing the owner's yes is typed-only (`disable-model-invocation`). Typing the same commands twice
  in a session: stop and propose a skill. One-off investigations stay commands.
- Skills in `.claude/skills/`, each running a script of its folder, instead of typing the commands:
  - `check`: the tests in six parallel parts, then Ruff and Vulture, no reports (or only the pytest arguments given);
  - `full-checks`: Ruff, Vulture, `run_tests.py` (the reports) and the strict site build;
  - `build-site`: the strict site build;
  - `precommit`: personal data, root images, secret files, and reports, site or example images older than the change,
    without staging;
  - `push`: precommit, then `git add -A`, commit (message on stdin, with the attribution lines) and push;
  - `backup-run`: copies files of the active run to `<run>/backups/<date and time>/`, before changing them by hand;
  - `show-run`: the active run (or a scratch copy's) in short tables, read-only: use it instead of reading the lists;
  - `scratch`: copies of `app/` with their own runs in `%TEMP%/soullocker_scratch/`, and modes run in them;
  - `make-examples`: the images of `doc/examples/` from `examples.json`, in scratch runs, for review;
    `install_examples.py` copies them in, only with the owner's yes (it isn't pre-approved, so it always asks).
  `full-checks` and `push` can only be typed by the owner (`/full-checks`, `/push`); when the owner says yes in words,
  run their script (the command in their `SKILL.md`).
- The full checks (Ruff, Vulture and `run_tests.py`, which remakes the reports) only run when the owner says yes. Ask
  whether to run them when a feature is redefined, when a new feature is finished and before a commit and push; run
  them when the owner asks. Commits and pushes only when the owner asks.

## Models (ADR-12)

| Work | Model, effort |
|---|---|
| Building, fixes, run data, questions (main session) | Opus, medium |
| Spec of a big feature, new architecture, a bug Opus failed twice (`/model fable` for that task only) | Fable, high |
| Code review before a commit (`code-reviewer`) | Opus, high |
| Security review (web service, users, databases) | Fable, high |
| Tests (`tester`) | Sonnet, high |
| Documentation and website (`website-dev`) | Sonnet, medium |
| Searching code, reading logs, summarising output (`Explore` or a one-off agent) | Haiku, low |
| The same mechanical edit in many files | Haiku, low (Sonnet if each needs judgement) |

Start with the cheapest that fits; go one up after two failed attempts or when the work touches the players' data,
security or an accepted ADR. Never below Opus to review a commit that changes `app/`. Fable, xhigh and max only for a
named task or when the owner asks, never as an agent's default.

## Guardrails (ADR-17)

- Git checks every commit with `.pre-commit-config.yaml` (gitleaks, `precommit.py --staged`, Ruff); by hand, on
  what's staged: `uvx pre-commit run`. Never skip it (`--no-verify` is denied).
- `.claude/settings.json` (shared) allows read-only git and the linters (the skills allow their own scripts), asks for commits, pushes and
  deletions, and denies secrets. Approvals go there, reviewed, not in `settings.local.json`.
- `.claude/hooks/run_guard.py` blocks changes to the owner's runs: run `backup-run` first, then the owner approves.
  `lint_after_edit.py` shows Ruff's findings after a Python edit: fix them.

## Templates for other projects

The generic CLAUDE.md, design pages, agents and skills are a Copier template in the owner's private repository
`claudeAI-project-template` (ADR-15, ADR-16), not in this one. When something here gets a better structure, tell the
owner so the template can follow.

## Planned direction

`doc/ToDo.md` lists upcoming features or changes.
