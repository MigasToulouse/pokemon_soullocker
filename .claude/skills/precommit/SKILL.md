---
name: precommit
description: Before a commit: personal data, user folders in full, root images and secret files in the changes, and reports or site older than the change. Doesn't stage. Git also runs it on every commit.
allowed-tools: Bash(uv run python .claude/skills/precommit/precommit.py*)
---

```bash
uv run python .claude/skills/precommit/precommit.py
```

The git hook (`.pre-commit-config.yaml`, ADR-17) runs it on every commit with `--staged`, which checks only what's
staged.

- **ERROR** lines block the commit: fix them (or ask the owner) and run it again. Never print the personal data
  found anywhere else than in this report.
- **WARNING** lines: the reports or the site are older than the change. Tell the owner, and offer the full checks
  (`full-checks`) or the site build (`build-site`); commit without them only if the owner says so.
