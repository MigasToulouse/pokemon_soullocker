"""Quick check while working: the tests in six parts at the same time, then Ruff and Vulture. No reports.

    uv run python .claude/skills/check/check.py                 # everything
    uv run python .claude/skills/check/check.py <pytest args>   # only those tests (paths, -k ...), no lint
"""
from __future__ import annotations

import os
import subprocess
import sys
import time

PROJECT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
os.chdir(PROJECT)                   # the commands below are relative to the project folder

T = "app/testing"
W = f"{T}/integration_testing/test_workflow.py"
PARTS = {"unit": [f"{T}/unit_testing"],
         "workflow tributes": [W, "-k", "tribut"],
         "workflow others": [W, "-k", "not tribut"],
         "integration": [f"{T}/integration_testing", f"--ignore={W}"],
         "errorhandling": [f"{T}/errorhandling_testing"],
         "security": [f"{T}/security_testing"]}
PYTEST = ["uv", "run", "--group", "test", "python", "-m", "pytest", "-q", "-p", "no:cacheprovider"]
LINT = {"ruff": ["uv", "run", "--group", "lint", "ruff", "check", "-q"],
        "vulture": ["uv", "run", "--group", "lint", "vulture"]}


def start(command: list[str]) -> subprocess.Popen:
    return subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                            errors="replace")


def summary(output: str) -> tuple[str, list[str]]:
    """The result line, the FAILED/ERROR lines and the E lines, short."""
    lines = output.splitlines()
    wanted = [line for line in lines if line.startswith(("FAILED", "ERROR", "E  "))][:20]
    result = next((line for line in reversed(lines) if " passed" in line or " failed" in line or " error" in line),
                  lines[-1] if lines else "(no output)")
    return result.strip("= "), wanted


def main(args: list[str]) -> int:
    begin = time.perf_counter()
    parts = {"selected": args} if args else PARTS
    running = {name: start(PYTEST + extra) for name, extra in parts.items()}
    ok = True
    for name, process in running.items():
        output = process.communicate()[0]
        result, wanted = summary(output)
        ok &= process.returncode == 0
        print(f"{'PASS' if process.returncode == 0 else 'FAIL'}  {name:18} {result}")
        for line in wanted:
            print(f"      {line}")
    if not args:
        for name, command in LINT.items():
            process = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
            ok &= process.returncode == 0
            print(f"{'PASS' if process.returncode == 0 else 'FAIL'}  {name}")
            for line in (process.stdout + process.stderr).splitlines()[:20]:
                print(f"      {line}")
    print(f"\n{'All passed' if ok else 'Something failed'} in {time.perf_counter() - begin:.0f} s")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
