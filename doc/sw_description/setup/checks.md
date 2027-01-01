# Checks before a commit

Only for changing the project. To play, there's nothing to do here. The decision behind these checks is
[ADR-17](../technical/ADR.md#adr-17-guardrails-are-enforced-by-hooks-in-two-layers), with
[ADR-19](../technical/ADR.md#adr-19-deleting-always-asked-except-claudes-own-temporary-files) (deleting) and
[ADR-20](../technical/ADR.md#adr-20-the-guardrails-cover-both-of-claudes-shells) (both shells). They're in two layers:

```mermaid
flowchart TD
    claude(["Claude Code"]) --> perms["Permissions and hooks<br/>.claude/settings.json"]
    perms --> change["Changes in the project"]
    you(["A person"]) --> change
    change --> commit["git commit"]
    commit --> hook{"Git hook<br/>.pre-commit-config.yaml<br/>gitleaks, precommit, Ruff"}
    hook -->|"all pass"| done["The commit is made"]
    hook -->|"one fails"| stop["No commit: fix it"]
```

## The git hook

Git runs it on every commit, whoever makes it, with the [pre-commit](https://pre-commit.com) framework. The checks run with
pre-commit's own Python, so a commit doesn't need [uv](uv.md) in the system: `init` installs the hook with the uv
it uses.

### Install it

Once in each clone of the project:

- **With `init` or `install_dependencies`:** they ask `Install? (yes / no, Enter = no):`. Say `yes`. A copy
  downloaded as a ZIP isn't a git repository, so nothing is asked there.
- **By hand,** from the project folder: `uvx pre-commit install`.

To remove it: `uvx pre-commit uninstall`.

The hook points into uv's cache, so after `uv cache clean` run `uvx pre-commit install` again.

### What it checks

| Check | What it stops |
|---|---|
| [gitleaks](https://github.com/gitleaks/gitleaks) | Keys, tokens and passwords |
| `precommit.py --staged` (the [`precommit` skill](../technical/code-guide.md#guardrails)) | Personal data, user folders written in full, secret files and images in the project root. It only warns when the test reports, the website or the example images are older than the change. |
| Ruff, in the project's range (a test checks it's the same as in `pyproject.toml`) | What the [code style](code-style.md) doesn't allow. Only when the commit has a Python file. |

The first commit after installing it takes longer and needs internet: pre-commit downloads gitleaks and Ruff.

### Run it by hand

```bash
uvx pre-commit run --all-files
```

Ruff checks every file. gitleaks and `precommit.py` only look at what's staged (`git add`), so stage your changes
first.

### Skip it

`git commit --no-verify` skips the checks, for a person who has a good reason. Claude isn't allowed to use it.

## Claude Code's guardrails

For what Claude does before there's a commit. `.claude/settings.json` is committed, so everyone has the same:

| Claude... | Such as |
|---|---|
| Does it without asking | `git status`, `git diff`, `git log`, `git show`, Ruff, Vulture and `uvx pre-commit run` |
| Asks first | Commits, pushes, deleting files (except its own temporary files, in Bash: `rm` in `%TEMP%/claude/` and the scratch copies), `git reset`, `git checkout --`, `git clean`, and editing its own guardrails with the edit tools (`.claude/settings.json`, `.claude/hooks/`, `.pre-commit-config.yaml`) |
| Can't | Read secret files (`.env`, keys, `credentials*.json`), edit `.env`, skip the git hook (`--no-verify`, `-n`, `SKIP=`, `core.hooksPath`, `pre-commit uninstall`), force a push or `git reset --hard` |

The git and delete rules are written for both of Claude's shells, Bash and PowerShell. They match the text of each
command, so they're a net for mistakes, not a wall: a command spelled another way can get past them.

And two hooks:

- **The run guard** (`.claude/hooks/run_guard.py`) stops Claude from changing your runs (`*_run_generated/`), which
  git doesn't keep. That includes editing a file of a run, a command that names a run folder or runs inside one, and
  a mode, or Python that imports the program, run in the project folder. It blocks them unless the `backup-run`
  skill made a copy of that run in the last 30 minutes. With a copy, you're asked to approve each one. Reading a
  run, and modes in scratch copies, are never stopped.
- **The lint hook** (`.claude/hooks/lint_after_edit.py`) runs Ruff on each Python file Claude edits, and shows it what
  to fix.

If the run guard can't run (uv missing or broken), the action is blocked rather than let through.

Approvals go in `.claude/settings.json`, where they can be reviewed, not in `.claude/settings.local.json`.
