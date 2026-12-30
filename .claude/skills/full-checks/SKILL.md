---
name: full-checks
description: Ruff, Vulture, every test with the reports (run_tests.py) and the strict site build. Typed by the owner only.
disable-model-invocation: true
allowed-tools: Bash(uv run python .claude/skills/full-checks/full_checks.py*)
---

Never run this without the owner's yes (CLAUDE.md, *Decisions, specs and agents*). It takes about two minutes, so
run it in the background:

```bash
uv run python .claude/skills/full-checks/full_checks.py
```

It stops at the first step that fails. Report each step's line; for the tests, the table that `run_tests.py`
prints (counts, findings, coverage per type and together: the goal is 100%). When everything passes, the new
reports and site are part of the next commit.
