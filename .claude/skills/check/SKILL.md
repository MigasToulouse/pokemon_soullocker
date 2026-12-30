---
name: check
description: Quick check while working: the tests in six parallel parts, then Ruff and Vulture, short summary, no reports. Pytest arguments run only those tests.
allowed-tools: Bash(uv run python .claude/skills/check/check.py*)
---

Run from the project folder:

```bash
uv run python .claude/skills/check/check.py            # every test (about a minute) + Ruff + Vulture
uv run python .claude/skills/check/check.py $ARGUMENTS # only these tests, e.g. app/testing/unit_testing/test_summary.py -k defeat
```

It prints one line per part (PASS or FAIL, with the counts), the failing tests with their `E` lines, and the lint
findings. Report that summary; don't paste whole logs. To see one failure in full, run that test alone with the
second form and `-x`.
