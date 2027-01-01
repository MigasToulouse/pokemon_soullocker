"""Claude Code hook (PostToolUse): after Claude edits a Python file that Ruff checks (app/, the skills, the hooks),
runs Ruff on that file only and, if it finds something, shows Claude the first lines to fix (ADR-17). Silent when
the file is clean or isn't Python.
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys

PROJECT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
CHECKED = re.compile(r"^(app|\.claude/(skills|hooks))/.*\.py$")
LINES = 15                      # at most, so a broken file doesn't flood the conversation


def main() -> int:
    try:
        event = json.load(sys.stdin)
    except ValueError:
        return 0
    path = (event.get("tool_input") or {}).get("file_path") or ""
    try:
        relative = os.path.relpath(os.path.abspath(path), PROJECT).replace("\\", "/") if path else ""
    except ValueError:                  # on another drive: not the project's
        return 0
    if not CHECKED.match(relative):
        return 0
    result = subprocess.run(["uv", "run", "--quiet", "--group", "lint", "ruff", "check", "--quiet", "--output-format",
                             "concise", relative], cwd=PROJECT, capture_output=True, text=True, encoding="utf-8",
                            errors="replace")
    found = [line for line in result.stdout.splitlines() if line.strip()]
    if result.returncode and found:
        print(json.dumps({"decision": "block", "reason": "Ruff found this in the file just edited:\n"
                          + "\n".join(found[:LINES])}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
