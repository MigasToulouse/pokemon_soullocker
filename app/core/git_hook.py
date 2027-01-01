"""The git hook of the checks before a commit (.pre-commit-config.yaml), for developers: init and
install_dependencies offer it in a git copy of the project, and say nothing in a ZIP copy. It's never needed to use
the program, so nothing here stops it. Standard library only, as it runs when the packages may not be there yet."""
from __future__ import annotations

import os
import subprocess

from .environment import find_uv
from .prompts import ask_yes_no
from .settings import GIT_FOLDER, GIT_HOOK, HOOK_COMMAND, HOOK_CONFIG, HOOK_MARKER, HOOK_MARKER_WITHIN, ROOT

LATER = "Install it later with: uvx pre-commit install"
# lines of uv and pre-commit that never say what failed
NOT_A_REASON = ("Installed ", "Downloading ", "Downloaded ", "Resolved ", "Prepared ", "Check the log at ")


def _owner() -> str | None:
    """Who wrote the hook: "pre-commit", "other", or None when there's none."""
    try:
        with open(GIT_HOOK, encoding="utf-8", errors="replace") as f:
            start = f.read(HOOK_MARKER_WITHIN)
    except OSError:                     # none; or .git is a file (a worktree): pre-commit install finds the hooks
        return None
    return "pre-commit" if HOOK_MARKER in start else "other"


def _reason(result: subprocess.CompletedProcess) -> str:
    """What failed, in one line: pre-commit's error (on stdout) before uv's (on stderr), without uv's progress lines
    or pre-commit's pointer to its log."""
    for output in (result.stdout, result.stderr):
        lines = [line.strip() for line in (output or "").splitlines()
                 if line.strip() and not line.strip().startswith(NOT_A_REASON)]
        if lines:
            return lines[0] if lines[0].startswith(("[ERROR]", "An error has occurred")) else lines[-1]
    return f"exit code {result.returncode}"


def offer() -> None:
    if not (os.path.exists(GIT_FOLDER) and os.path.isfile(HOOK_CONFIG)):
        return                                       # a ZIP copy, as players have it
    owner = _owner()
    if owner == "pre-commit":
        print("\nGit hook: ready")
        return
    if owner == "other":
        print(f"\nGit hook: {os.path.relpath(GIT_HOOK, ROOT).replace(os.sep, '/')} belongs to another tool, so it "
              "wasn't changed.")
        return
    print("\nGit hook for developers: checks every commit for personal data, secrets and code style.")
    try:
        if not ask_yes_no("Install? (yes / no, Enter = no): ", default=False):
            return
        uv = find_uv()
        if not uv:
            print(f"Git hook: not installed (uv isn't available). {LATER}")
            return
        result = subprocess.run([uv, *HOOK_COMMAND], cwd=ROOT, capture_output=True, text=True, errors="replace")
    except KeyboardInterrupt:
        print(f"\nGit hook: not installed (cancelled). {LATER}")
        return
    if result.returncode:
        print(f"Git hook: not installed ({_reason(result)}). {LATER}")
        return
    print("Git hook: installed. git commit runs the checks from now on.")
