# Quality goals and risks

What the program must be good at, how it's checked, and what could go wrong. These are the sections 10 and 11 of
[arc42](https://arc42.org), the template for architecture documents.

## Quality goals

In order: when two goals clash, the first wins.

| Goal | What it means | How it's checked |
|---|---|---|
| **The players' data is safe** | A mode never loses or half-writes the lists, `run_config.json` or the images. Removing only touches what it should | `files.save_whole`, `retry_if_locked`, `check_removable`; errorhandling tests with locked, missing and broken files. Against Claude: the run guard (`.claude/hooks/run_guard.py`) |
| **Safe with any name** | Nicknames, places, romhack and run names are only text: they never choose a path, a program or an address | The security tests, with dangerous names; Ruff's security rules (`S`) |
| **Private** | No personal data (user names, the computer's folders, emails) in what's committed or published | `run_tests.clean` replaces the folders in the reports; the `precommit` checks block them, and gitleaks blocks keys and tokens, in the [git hook](../setup/checks.md) of every commit |
| **Correct rules** | The images and marks follow the Nuzlocke, Soul Link and clause rules | Unit and integration tests, one per case, each with its case in its docstring |
| **Easy to use** | Plain questions with a default for Enter, messages that say what to do next, nothing to install by hand | Typed-answer tests; the [Q&A](../functional/questions.md) |
| **Runs on its systems** | Windows and Linux, Python 3.8 and later (macOS isn't supported, ADR-14) | Type hints that work in 3.8 (`from __future__ import annotations`); launchers per system, tried by hand |
| **Easy to change** | Readable code, one source for every setting, no dead code | Ruff, Vulture, 100% coverage, `config.json`, the [ADRs](ADR.md) |

## Risks and technical debt

| Risk or debt | What could happen | What's done, or planned |
|---|---|---|
| **The sources change or block programs** | Showdown, PokeAPI or Serebii change their addresses or files, and sprites, leaders or maps can't be downloaded | Everything downloaded is cached; `app/static/data` is committed and rebuilt identical by `static_data.py`; Bulbagarden already blocks programs |
| **Data of the games is wrong** | Wrong levels, places or encounters | `level_fixes` and `milestone_fixes` in `games.json`. ToDo: the encounters until Morty, in Heart & Soul |
| **Excel keeps the lists locked** | A mode can't write while the list is open | It asks to close the file and retries (ADR-7) |
| **Only tested on one system** | Something works on Windows and fails on Linux | ToDo: GitHub Actions on both systems |
| **No type checker** | Type hints that are wrong go unnoticed | ToDo: Pyright, in GitHub Actions |
| **Packages with known flaws** | A dependency has a security problem | Versions locked in `uv.lock`; planned: pip-audit in GitHub Actions |
| **The launchers and real downloads aren't tested** | They break without a failing test | Tried by hand, as the [code guide](code-guide.md#tests) says |
| **Documentation drifts from the code** | A page or the code guide describes something that changed | The website dev agent after each finished feature; the code reviewer reports what's out of date |
| **Old example images** | The website shows images of an older design | `make-examples` draws them from `examples.json`; `precommit` warns when what they're drawn from changed. ToDo: examples of a defeat and a wipe |
| **The guardrails are skipped** | A clone without the git hook, `--no-verify`, or a command the run guard doesn't recognise (it reads its text) | `init` and `install_dependencies` offer the hook; Claude can't use `--no-verify`; the runs are also protected by the rules of `CLAUDE.md`. ToDo: GitHub Actions |
| **The web service** | Users, databases and a server bring risks the CLI doesn't have | Planned: a service layer (ADR-11), a security review before it goes online |
