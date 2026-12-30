---
name: show-run
description: Shows the active run (or a scratch copy's) in short tables - rules, progress, leaders with teams and images, pairs with their marks. Read-only; use it before any task on a run.
allowed-tools: Bash(uv run python .claude/skills/show-run/show_run.py*)
---

```bash
uv run python .claude/skills/show-run/show_run.py                       # the whole active run
uv run python .claude/skills/show-run/show_run.py Amadeus Chuck         # only these nicknames, places or leaders, with the team
uv run python .claude/skills/show-run/show_run.py --scratch <name>      # the run of a scratch copy
```

It never changes anything. Use it instead of reading the Excel lists or `run_config.json` by hand.
