"""Commits every change and pushes it, after the precommit checks. The commit message comes from standard input,
already with its attribution lines.

    uv run python .claude/skills/push/push.py <<'MSG'
    Title line
    ...
    MSG
"""
import os
import subprocess
import sys

PRECOMMIT = os.path.join(os.path.dirname(__file__), "..", "precommit", "precommit.py")


def run(*command, **options):
    return subprocess.run(command, text=True, encoding="utf-8", errors="replace", **options)


def main():
    message = sys.stdin.read().strip()
    if not message:
        print("No commit message: pass it on standard input.")
        return 1
    if "Co-Authored-By:" not in message:
        print("The message has no Co-Authored-By line: add the attribution lines.")
        return 1
    if run(sys.executable, PRECOMMIT).returncode:
        return 1
    branch = run("git", "branch", "--show-current", capture_output=True).stdout.strip()
    if run("git", "add", "-A").returncode or run("git", "commit", "-q", "-F", "-", input=message).returncode:
        print("The commit failed.")
        return 1
    if run("git", "push", "-q", "origin", branch).returncode:
        print(f"Committed, but the push to origin/{branch} failed.")
        return 1
    print(run("git", "log", "--oneline", "-1", capture_output=True).stdout.strip(), f"-> origin/{branch}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
