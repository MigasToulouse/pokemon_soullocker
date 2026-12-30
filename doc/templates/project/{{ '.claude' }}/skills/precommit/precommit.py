"""Checks the uncommitted changes before a commit, without staging anything: no personal data in the added lines
(git's email, its two halves, the user's folder name, any user's folder written in full), no secret or local files,
and no images in the project root.

    uv run python .claude/skills/precommit/precommit.py      # exit 1 if something is wrong
"""
from __future__ import annotations

import os
import re
import subprocess
import sys

PROJECT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
os.chdir(PROJECT)

SECRET_FILES = re.compile(r"(^|/)(\.env(\..*)?|settings\.local\.json|credentials.*\.json|.*\.(pem|key|pfx|p12))$")
ROOT_IMAGES = re.compile(r"^[^/]+\.(png|jpe?g)$", re.I)
USER_PATH = re.compile(r"(?i)(\b[a-z]:(\\{1,4}|/)users(\\{1,4}|/)|(^|[\s'\"(=])/(home|users)/)(?!\[)[a-z0-9._-]{2,}")
# git's empty tree: what a repository with no commits yet is compared with
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"


def git(*args: str) -> str:
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout


def base() -> str:
    """HEAD, or the empty tree before the first commit (so the first commit is checked too)."""
    return "HEAD" if git("rev-parse", "--verify", "-q", "HEAD").strip() else EMPTY_TREE


def names(output: str) -> list[str]:
    """File names from git's -z output: exact, with spaces and accents, never quoted."""
    return [name for name in output.split("\0") if name]


def private_words() -> list[str]:
    email = git("config", "user.email").strip().lower()
    words = {email, *email.split("@"), os.path.basename(os.path.expanduser("~")).lower()}
    return sorted(word for word in words if len(word) >= 4 and word not in {"gmail.com", "users", "user"})


def added_lines(untracked: list[str]) -> list[str]:
    lines = [line[1:] for line in git("diff", base(), "--no-color", "-U0").splitlines()
             if line.startswith("+") and not line.startswith("+++")]
    for path in untracked:
        try:
            with open(path, encoding="utf-8") as f:
                lines += f.read().splitlines()
        except (OSError, UnicodeDecodeError):
            pass                                    # binary files
    return lines


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    untracked = names(git("ls-files", "-z", "--others", "--exclude-standard"))
    files = names(git("diff", base(), "--name-only", "-z")) + untracked
    if not files:
        print("Nothing to commit.")
        return 0
    errors, words = [], private_words()
    for line in added_lines(untracked):
        if any(word in line.lower() for word in words):
            errors.append("personal data in an added line")
        elif USER_PATH.search(line):
            errors.append(f"a user's folder in full: {USER_PATH.sub('[user path]', line.strip())[:100]}")
    errors += [f"image in the project root: {path}" for path in files if ROOT_IMAGES.match(path)]
    errors += [f"secret or local file: {path}" for path in files if SECRET_FILES.search(path)]
    print(f"{len(files)} files changed ({len(untracked)} new).")
    for line in errors:
        print(f"ERROR    {line}")
    print("Ready to commit." if not errors else "Not ready: fix the errors.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
