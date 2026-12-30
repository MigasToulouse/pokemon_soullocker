"""[[What the script does, in one or two sentences.]]

    uv run python .claude/skills/[[skill-name]]/[[script]].py [arguments]

The rules of a skill script: it does the whole procedure, prints only a short summary (PASS or FAIL lines, counts,
the first errors, never whole logs), finds the project from its own location, never prints personal paths, and exits
with 1 when something failed.
"""
from __future__ import annotations

import os
import subprocess
import sys

PROJECT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
os.chdir(PROJECT)                   # the commands below are relative to the project folder


def run(command: list[str]) -> tuple[int, list[str]]:
    """Runs a command and returns its exit code and its non-empty output lines."""
    process = subprocess.run(command, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return process.returncode, [line for line in (process.stdout + process.stderr).splitlines() if line.strip()]


def main(args: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    code, lines = run(["git", "status", "--short"])           # [[the real work]]
    print(f"{'PASS' if code == 0 else 'FAIL'}  {len(lines)} lines")
    for line in lines[:10]:
        print(f"      {line}")
    return 0 if code == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
