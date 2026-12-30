"""The full checks: Ruff, Vulture, every test with the reports (app/testing/run_tests.py) and the website, which
takes its Test results page from the reports. Stops at the first that fails.

    uv run python .claude/skills/full-checks/full_checks.py
"""
from __future__ import annotations

import os
import subprocess
import sys
import time

PROJECT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
os.chdir(PROJECT)                   # the commands below are relative to the project folder
PYTHON = os.path.abspath(os.path.join(".venv", "Scripts" if os.name == "nt" else "bin", "python"))
STEPS = [("ruff", ["uv", "run", "--group", "lint", "ruff", "check", "-q"], "."),
         ("vulture", ["uv", "run", "--group", "lint", "vulture"], "."),
         ("tests and reports", ["uv", "run", "--group", "test", "python", "app/testing/run_tests.py"], "."),
         ("website", [PYTHON, "-m", "mkdocs", "build", "--strict"], "doc/doc_site")]


def main() -> int:
    env = dict(os.environ, NO_MKDOCS_2_WARNING="1")
    for name, command, folder in STEPS:
        begin = time.perf_counter()
        process = subprocess.run(command, cwd=folder, env=env, capture_output=True, text=True, encoding="utf-8",
                                 errors="replace")
        output = [line for line in (process.stdout + process.stderr).splitlines()
                  if line.strip() and not line.startswith("INFO")]
        print(f"{'PASS' if process.returncode == 0 else 'FAIL'}  {name} ({time.perf_counter() - begin:.0f} s)")
        for line in output[-25:]:
            print(f"      {line}")
        if process.returncode:
            return 1
    print("\nAll passed: the reports in app/testing/reports and the site in doc/doc_site/site are new, commit them.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
