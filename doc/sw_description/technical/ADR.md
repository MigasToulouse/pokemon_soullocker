# Architecture Decision Records (ADR)

The design decisions of the project and why they were made, so that nobody (a person or an AI agent) undoes them
without knowing. Read this before changing a design. How things work is in the other pages: this one says what was
chosen, what else was considered, and what follows from it.

The records follow the [MADR](https://adr.github.io/madr/) format (Markdown Architectural Decision Records), short:

- **Status:** Proposed (recommended, waiting for the owner: don't build against it), Accepted (decided by the owner:
  follow it) or Replaced by ADR-n (a later record changed it; it stays as history; when only a part changed, the status says which). With the
  date.
- **Context:** the situation and the problem.
- **Options considered:** the choices there were; the chosen one first.
- **Decision:** what was chosen.
- **Consequences:** what follows, good and bad, and what it rules out.

A new record gets the next number at the end. To change one, add a new record and mark the old one as replaced:
never rewrite an accepted record.

## ADR-1. Rendering stays in the modes

- **Status:** Accepted, 2026-12-24.
- **Context:** box, gym_start, gym_finish and encounters each prepare their rows and call `rendering.render`, with
  some repetition between them.
- **Options considered:**
    1. Each mode calls `render` itself, with its own rows and options.
    2. A shared layer of helpers or classes between the modes and the rendering. It was built, with flowcharts of the
       old and new logic, and reverted.
- **Decision:** option 1.
- **Consequences:** each mode reads top to bottom, with a little repetition. Rules out moving code around only for
  structure, and helpers for something used once.

## ADR-2. Every gym image has six rows

- **Status:** Accepted, 2026-12-24.
- **Context:** a gym team can have 1 to 6 pairs, and the images had different heights.
- **Options considered:**
    1. Always `GYM_SIZE` rows, the missing ones left empty.
    2. As many rows as pairs.
- **Decision:** option 1.
- **Consequences:** every gym image has the same height, so they line up in the summary and side by side; a small
  team leaves empty rows.

## ADR-3. With the tributes clause, gym_start takes six pairs

- **Status:** Accepted, 2026-12-24.
- **Context:** with the tributes clause, every gym costs three pairs, so a smaller team would be a way to avoid them.
- **Options considered:**
    1. Six pairs with the clause, or every pair available if there are fewer; 1 to 6 without it.
    2. 1 to 6 pairs always.
- **Decision:** option 1.
- **Consequences:** `ask_team(full=True)` with the clause. Runs without the clause don't change.

## ADR-4. A defeat keeps the level cap and gets its own image

- **Status:** Accepted, 2026-12-29.
- **Context:** the whole team can die while other pairs can still fight, and the players retry the same leader.
- **Options considered:**
    1. A new numbered `_defeat` image (Defeat!, the cracked Poké Ball and the laurel), never replacing an earlier one;
       the leader's team emptied; the level cap kept; no tributes. The program checks for itself whether every
       Pokémon died.
    2. Asking the players whether it was a defeat.
    3. Replacing the start image.
- **Decision:** option 1.
- **Consequences:** every defeat stays as a record for the summary (ADR-6); gym_start offers the same leader again.
  The cracked Poké Ball and the laurel were cut from the owner's own image (ADR-8).

## ADR-5. The program never ends a run by itself

- **Status:** Accepted, 2026-12-29.
- **Context:** after a wipe, or when gym_start has no pair left, the run can't go on.
- **Options considered:**
    1. Warn and ask whether to end the run (Enter = no).
    2. End it automatically.
    3. Only warn.
- **Decision:** option 1, with `end_run.offer` in gym_finish and gym_start.
- **Consequences:** the players can fix the list by hand first. With no, nothing else changes.

## ADR-6. The summary is the gym images in order

- **Status:** Accepted, 2026-12-29.
- **Context:** end_run makes a summary of the run, and a gym can have defeats as well as its end image.
- **Options considered:**
    1. The images of `images/gyms/` in the order fought: each gym's defeats, then its end image, or else its start
       image.
    2. A summary drawn from the data, knowing which gyms were defeats.
- **Decision:** option 1.
- **Consequences:** simple, and it shows whatever happened. Future statistics of a run go below it (ToDo).

## ADR-7. Box doesn't copy an open pokemon_list.xlsx

- **Status:** Accepted, 2026-12-29.
- **Context:** when the list is open in Excel, Windows locks it.
- **Options considered:**
    1. Ask the user to close it and retry (`files.retry_if_locked`).
    2. Work on a temporary copy and remove it at the end. It was built and reverted.
- **Decision:** option 1.
- **Consequences:** the players close Excel once; a copy could have drifted from what they're editing.

## ADR-8. Images from others aren't put in the program

- **Status:** Accepted, 2026-12-29.
- **Context:** reference images found online (with watermarks, or from third parties) are useful as models.
- **Options considered:**
    1. Only as references. What goes in `app/static/images/` is made for the project or cut from the owner's own
       files.
    2. Using them directly.
- **Decision:** option 1.
- **Consequences:** no licence or credit problems; some effects are drawn by code instead.

## ADR-9. No unofficial WhatsApp servers

- **Status:** Accepted, 2026-12-29.
- **Context:** the players want to send the box image through WhatsApp.
- **Options considered:**
    1. Copy the image to the clipboard or open its folder; sending through WhatsApp Web only with the user's
       confirmation for every message.
    2. An unofficial WhatsApp MCP server or library.
- **Decision:** option 1.
- **Consequences:** a click more for the players. Option 2 breaks WhatsApp's terms (the account can be banned) and
  would read every chat.

## ADR-10. Images are rendered whole, every time

- **Status:** Accepted, 2026-12-30.
- **Context:** templates of static pieces could make the images faster. Measured: a gym image takes about 0.36 s and
  templates would save about 0.1 s; box takes 0.24 s with 6 rows and 0.72 s with 42; the encounters map 0.16 s;
  about 40% of the time is saving the PNG.
- **Options considered:**
    1. Draw the whole image each time.
    2. Templates of static pieces (backgrounds, headers, banners) made once and reused.
    3. Rows drawn as separate pieces and stitched.
- **Decision:** option 1.
- **Consequences:** the design stays easy to change. The ToDo item for templates was removed. If speed ever matters,
  measure first: saving the PNG is the biggest share.

## ADR-11. The CLI stays when the web service comes

- **Status:** Accepted, 2026-12-30.
- **Context:** a web service is planned, with images on demand, an interactive Pokémon list, databases and users.
- **Options considered:**
    1. One service layer, the logic of each mode split from its questions, used by both the CLI (questions in the
       terminal) and the web (forms). Both call the same functions and the same `render`; images are cached by a hash
       of their rows and options.
    2. A separate web program.
    3. Replacing the CLI with the web.
- **Decision:** option 1.
- **Consequences:** one set of logic and tests for both. The first job of the web service is splitting each mode;
  the CLI must work the same afterwards. The interactive box (the table as a background, rows added on top) uses it.

## ADR-12. Models by kind of work

- **Status:** Accepted, 2026-12-30.
- **Context:** the work is done by the main session and by agents, on models of different depth and cost. On the API,
  Fable 5.2 costs twice Opus 5.6, Sonnet 5.6 half of Opus, Haiku 5.5 about a fortieth; on a subscription the same
  ratios decide how fast the limits are used.
- **Options considered:**
    1. A model per kind of work: Opus for building and reviews, Fable only for hard named tasks (big specs,
       architecture, security, a bug Opus failed twice), Sonnet for tests and documentation, Haiku for searching,
       summarising and mechanical edits. Start with the cheapest that fits and go up one after two failed attempts
       or when the players' data, security or an accepted ADR is involved.
    2. The same model for everything.
    3. The cheapest model for everything, going up only on failure.
- **Decision:** option 1, the table in `CLAUDE.md` (*Models*).
- **Consequences:** depth where mistakes cost most, and less use of the limits elsewhere. The agent files use the
  aliases (`opus`, `sonnet`, `haiku`, `fable`), so they follow newer versions. A security reviewer on Fable comes with
  the web service.

## ADR-13. Procedures are scripts

- **Status:** Accepted, 2026-12-30.
- **Context:** the AI agents typed the same commands again and again (running the tests in parts, the checks before
  a commit, reading the lists, scratch runs, the example images), which costs tokens every time and brings
  mistakes (a wrong flag, a path that doesn't work on Windows).
- **Options considered:**
    1. Anything done the same way more than once is a skill: a script that does the work and prints a short
       summary, with a one-line `SKILL.md`.
    2. Commands written in the agent files and `CLAUDE.md`, copied each time.
    3. Commands made up each time.
- **Decision:** option 1, the rule in `CLAUDE.md` (*Decisions, specs and agents*).
- **Consequences:** fewer tokens (a summary instead of logs, one line instead of a command block) and the same steps
  every time. The scripts have to be kept working when the program changes (init_run's answers in `scratch`, the
  rows in `examples.json`). The code reviewer reports long command sequences that should be scripts.

## ADR-14. Windows and Linux only

- **Status:** Accepted, 2026-12-30.
- **Context:** the program had a launcher, documentation and code for Windows, Linux and macOS, but was only ever
  tried on Windows, and macOS needs its own care (a launcher the system blocks after a download, `.bash_profile`
  instead of `.bashrc`, other fonts).
- **Options considered:**
    1. Windows and Linux only: no macOS launcher, code or documentation.
    2. The three systems, tested in GitHub Actions.
- **Decision:** option 1, decided by the owner.
- **Consequences:** less to maintain and test; GitHub Actions will run on Windows and Linux. A macOS user can still try
  `python -m app` by hand, without support. `[tool.uv] environments` in `pyproject.toml` limits `uv.lock` to
  Windows and Linux, so it holds no macOS packages.

## ADR-15. The templates for other projects are a Copier template

- **Status:** Accepted, 2026-12-30. Where the files live: replaced by ADR-16.
- **Context:** `doc/templates/` holds generic copies of this project's CLAUDE.md, design documents, agents and skills,
  to start other projects with. Copied by hand, every placeholder has to be found and replaced, and a project made
  from them never gets the templates' later improvements.
- **Options considered:**
    1. [Copier](https://copier.readthedocs.io), run with `uvx` (not a package of this project): it asks questions
       and fills them in with Jinja, and `copier update` brings later template changes into projects made from it.
    2. Cookiecutter: also Jinja, more common, but it can't update a project once made.
    3. A skill script with the standard library: no new tool, but no updates, and conditions written by hand.
- **Decision:** option 1. The files are in `doc/templates/project/` (`_subdirectory`), `{{ name }}` is filled by
  Copier and `[[...]]` is left to write by hand. The `.claude` folder is named `{{ '.claude' }}` so that Claude Code
  doesn't load the templates' agents and skills as this project's own.
- **Consequences:** a new project takes one command (`uvx copier copy doc/templates <folder>`). `copier update` needs
  the templates in a git repository of their own with version tags; until then only `copier copy` works. Template
  scripts with Jinja (`check.py.jinja`) can only be linted once rendered.

## ADR-16. The templates live in their own private repository

- **Status:** Accepted, 2026-12-30.
- **Context:** the Copier template of ADR-15 was in `doc/templates/` of this public repository. `copier update`
  needs it in a repository of its own with version tags, and the owner wants it private, while this one is public.
- **Options considered:**
    1. Only in the private repository `claudeAI-project-template`; removed from here.
    2. A copy in both: two copies that drift apart, and the private templates stay public here.
    3. A git submodule in `doc/templates/`: anyone else cloning this public repository gets an empty folder or an
       error, as they can't read the private one.
    4. A git subtree in `doc/templates/`: it publishes the private repository's content here.
    5. This project made from the template, with `copier update`: its files are much richer than the templates, so
       every update would conflict.
- **Decision:** option 1. Projects are made with `uvx copier copy gh:<owner>/claudeAI-project-template <folder>`.
- **Consequences:** one source for the templates, and this repository is smaller. Improving a template is done in
  that repository (cloned when needed), then tagged as a new version. This project names it, without a link, as
  visitors can't open it. If the templates become public one day, a subtree (option 4) is worth a new look.

## ADR-17. Guardrails are enforced by hooks, in two layers

- **Status:** Accepted, 2026-12-30. The rm rule: replaced by ADR-19; the PowerShell tool: added by ADR-20.
- **Context:** the rules for Claude (no personal data in commits, never touch the owner's runs, no secrets, ask before
  commits and pushes) were only written in `CLAUDE.md`: followed by trust. There's no shared standard for the hooks
  of AI coding tools; the [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/ai-security-initiative/top-10-for-agentic-applications/)
  lists the risks, around the principle of **least agency** (an agent gets only the autonomy each task needs), and
  the [pre-commit](https://pre-commit.com) framework is the usual way to check every commit.
- **Options considered:**
    1. Two layers: git's (pre-commit framework: every commit, made by anyone) and Claude's (`.claude/settings.json`:
       permissions and hooks, for what Claude does before anything is committed).
    2. Only Claude hooks: they don't see the owner's own commits, and catch `git commit` only by its wording.
    3. Only written rules, as before: nothing stops a mistake.
- **Decision:** option 1.
    - **Git layer** (`.pre-commit-config.yaml`, installed by `init` or `install_dependencies` when the owner says
      yes: spec `init-git-hook.md`): gitleaks (keys and tokens), `precommit.py --staged` (personal data, user
      folders, secret files, root images) and Ruff, in the project's range. They run with pre-commit's own Python, so a commit
      doesn't need uv in the system.
    - **Claude layer** (`.claude/settings.json`, committed): permissions that allow read-only git and the linters
      (each skill allows its own script), ask for commits, pushes, deletions and edits of the guardrails (`.claude/settings.json`,
      `.claude/hooks/`, `.pre-commit-config.yaml`, with the edit tools), and deny secret files, skipping the git hook
      (`--no-verify`, `-n`, `SKIP=`, `core.hooksPath`), force pushes and `git reset --hard`; the hook
      `run_guard.py`, which **blocks** any change to a `*_run_generated/` folder (an edit, a command naming it or run
      inside it, a mode or Python importing the program run in the project folder) unless `backup-run` made a copy
      of that run in the last 30 minutes, and then asks the owner; and `lint_after_edit.py`, which shows Ruff's
      findings in a Python file just edited. Both hooks block when they can't run (fail closed). `run_guard.py` also
      decides on deleting (ADR-19).
    - The personal `.claude/settings.local.json` holds no approvals: what's allowed is shared and reviewed.
- **The OWASP risks:**

    | Risk | Covered by |
    |---|---|
    | ASI01 Agent Goal Hijack | Ask before commits, pushes and deletions, whatever a downloaded page or file says |
    | ASI02 Tool Misuse and Exploitation | `run_guard.py`; ask on `rm` (ADR-19) and `git rm`; deny `reset --hard` and force pushes |
    | ASI03 Identity and Privilege Abuse | Deny reading keys and `.env`; gitleaks; no approvals in the local settings |
    | ASI04 Agentic Supply Chain Vulnerabilities | `uv.lock` with fixed versions; gitleaks at a fixed `rev`; pip-audit and GitHub Actions planned (ToDo) |
    | ASI05 Unexpected Code Execution | The security tests (no shell, no text run as code); the skills and hooks start programs only from fixed lists |
    | ASI06 Memory & Context Poisoning | The agents' memory is local and holds no instructions from outside; recalled memory is checked before use |
    | ASI07 Insecure Inter-Agent Communication | Not applicable: the agents only report to the main session, which checks them |
    | ASI08 Cascading Failures | The code reviewer before every commit; the full checks only with the owner's yes |
    | ASI09 Human-Agent Trust Exploitation | Reports say what failed or was skipped; the owner approves specs, ADRs and pushes |
    | ASI10 Rogue Agents | Each agent has only the tools it needs (the reviewer can't edit) |

- **Consequences:** the rules are checked, not just trusted, also on the owner's own commits. Claude is asked more
  often (commits, deletions, run changes). The permission patterns and the guard read the command's text, so
  they're a net for mistakes, not a wall: another spelling can get past them (every one found is a test), and a
  command that only mentions a run or a mode, outside a heredoc that writes a file or the push message, is stopped
  too. `git commit
  --no-verify` still lets the owner skip the git layer on purpose. The hook needs `uvx pre-commit install` once per
  clone.

## ADR-18. Security standards come before the ADRs

- **Status:** Accepted, 2027-01-01.
- **Context:** the ADRs record the owner's design choices, and some of them touch security (ADR-17 maps the
  guardrails to the OWASP Top 10 for Agentic Applications). A decision written here could be read as permission to do
  less than a security standard asks, for instance to accept more commands in a guard to avoid false alarms.
- **Options considered:**
    1. The security standards always come first: the
       [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/ai-security-initiative/top-10-for-agentic-applications/)
       and the [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/). Only the owner can set one
       aside, by asking for it in words.
    2. The ADRs come first, as the owner's decisions.
- **Decision:** option 1 (the owner's choice).
- **Consequences:** an ADR, a spec or a skill never overrides a security standard. When a change would, Claude says
  which standard and asks the owner; when the owner sets one aside, a new ADR records it (the standard, the date and
  the reason), and the status of the one concerned says which part it replaces. Where a standard leaves a choice
  open, as with false alarms, it is resolved on the safe side: block and ask. The cost: Claude asks the owner more
  often, and the guards stop more harmless commands.

## ADR-19. Deleting: always asked, except Claude's own temporary files

- **Status:** Accepted, 2027-01-01. Replaces the rm rule of ADR-17.
- **Context:** ADR-17 asked before every `rm`. Claude makes throwaway files (test projects, probe scripts,
  renders) in its scratchpad (`%TEMP%/claude/`) and in the scratch copies (`%TEMP%/soullocker_scratch/`), so
  cleaning them up asked the owner every time. A hook's "allow" can't lift an ask rule, so an exception needs the
  hook to do the asking. The standard concerned is least agency (OWASP ASI02 Tool Misuse and Exploitation): an
  agent gets only the autonomy each task needs.
- **Options considered:**
    1. `run_guard.py` asks before every `rm` in the Bash tool, in any form (`sudo rm`, `xargs rm`, `find
       -delete`...), except one, maybe after a `cd`, that deletes only paths inside those two folders, with nothing
       else in the command; `Bash(rm *)` is removed.
    2. Keep `Bash(rm *)`: every deletion asks, the clean-up too.
    3. Allow `rm` anywhere in `%TEMP%`: it holds real work (the template repository's clone).
- **Decision:** option 1 (the owner's choice). It doesn't set ASI02 aside: the folders belong to Claude's own
  work, hold nothing of the owner's, and anything else still asks. PowerShell's `rm`, `del`, `ri`, `rd`, `rmdir`
  and `erase` ask, with no exception (ADR-20).
- **Consequences:** clean-up needs no question. The exception rests on reading the command's text, so every way
  found past it (a pipe after the `rm`, `%TEMP%` in Bash, `cd -`, `--`) is a case in `test_run_guard.py`; a symbolic
  link inside those folders would not be followed (none are made). A mistake there could delete what Claude made,
  never the owner's files outside them.

## ADR-20. The guardrails cover both of Claude's shells

- **Status:** Accepted, 2027-01-01. Adds the PowerShell tool to ADR-17.
- **Context:** on Windows Claude has two shells, the Bash and the PowerShell tools. The permission rules of ADR-17
  were first written for Bash only (its draft of 2026-12-30), so a commit, a push, a `git reset --hard` or a skipped git hook typed in PowerShell
  wasn't asked or denied.
- **Options considered:**
    1. A PowerShell copy of every git ask and deny rule, and ask on PowerShell's delete commands (`Remove-Item` and
       its aliases `rm`, `del`, `ri`, `rd`, `rmdir`, `erase`).
    2. Deny the PowerShell tool: Claude Code uses it on Windows for ordinary work.
    3. Leave it to the written rules: nothing stops a mistake.
- **Decision:** option 1 (the owner's choice).
- **Consequences:** the same git command asks or is denied in either shell; deleting asks in both, with ADR-19's
  exception only in Bash (in PowerShell the rules match only the start of the command). The rules are kept in pairs, so a new git
  rule needs its PowerShell copy too. They still read the command's text: a net, not a wall (ADR-17).
