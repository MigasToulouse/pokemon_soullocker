---
name: check
description: Quick check while working - the tests in parallel parts, then the linters, in a short summary. Pytest arguments run only those tests.
allowed-tools: Bash(uv run python .claude/skills/check/check.py*)
---

```bash
uv run python .claude/skills/check/check.py              # every part + the linters
uv run python .claude/skills/check/check.py $ARGUMENTS   # only these tests (paths, -k ...), no linters
```

One line per part (PASS or FAIL, with the counts), the failing tests with their error lines, and the linters'
findings. Report that summary, not logs. Set the parts and the linters at the top of `check.py`: split slow test
files with `-k` so every part takes about the same time.
