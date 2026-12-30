"""Checks the uncommitted changes before a commit, without staging anything:

- no personal data in the added lines: the email of git (and its name and domain), the user's folder name, and
  any user's folder written in full (C:\\Users\\[name], /home/[name], /Users/[name]);
- no PNG or JPEG in the project root, no local settings, keys or .env files;
- the test reports remade when the program changed, and the site built when the documentation changed.

    uv run python .claude/skills/precommit/precommit.py      # exit 1 if something is wrong
"""
import os
import re
import subprocess
import sys

SECRET_FILES = re.compile(r"(^|/)(\.env(\..*)?|settings\.local\.json|credentials.*\.json|.*\.(pem|key|pfx|p12))$")
ROOT_IMAGES = re.compile(r"^[^/]+\.(png|jpe?g)$", re.I)
# a folder of a user written in full (the reports and the site use aliases such as [user], [home], [project])
USER_PATH = re.compile(r"(?i)(\b[a-z]:(\\{1,4}|/)users(\\{1,4}|/)|(^|[\s'\"(=])/(home|users)/)(?!\[)[a-z0-9._-]{2,}")
DOCS = re.compile(r"^(doc/(README\.md|sw_description/|doc_site/(mkdocs\.yml|hooks\.py|extra\.css))|readme\.md$)")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout


def private_words():
    """What must never be committed: the email, its two halves and the user's folder name (short ones skipped)."""
    email = git("config", "user.email").strip().lower()
    words = {email, *email.split("@"), os.path.basename(os.path.expanduser("~")).lower()}
    return sorted(word for word in words if len(word) >= 4 and word not in {"gmail.com", "users", "user"})


def added_text(untracked):
    lines = [line[1:] for line in git("diff", "HEAD", "--no-color", "-U0").splitlines()
             if line.startswith("+") and not line.startswith("+++")]
    for path in untracked:
        try:
            with open(path, encoding="utf-8") as f:
                lines += f.read().splitlines()
        except (OSError, UnicodeDecodeError):
            pass                                    # images and other binary files
    return lines


def main():
    changed = git("diff", "HEAD", "--name-only").split()
    untracked = git("ls-files", "--others", "--exclude-standard").split()
    files = changed + untracked
    if not files:
        print("Nothing to commit.")
        return 0
    errors, warnings = [], []
    words = private_words()
    for number, line in enumerate(added_text(untracked)):
        found = [word for word in words if word in line.lower()]
        if found:
            errors.append(f"personal data ({', '.join(found)}) in an added line: {line.strip()[:100]}")
        elif USER_PATH.search(line):
            errors.append(f"a user's folder in full in an added line (use a relative path or an alias): "
                          f"{USER_PATH.sub('[user path]', line.strip())[:100]}")
    errors += [f"image in the project root: {path}" for path in files if ROOT_IMAGES.match(path)]
    errors += [f"secret or local file: {path}" for path in files if SECRET_FILES.search(path)]
    code = [path for path in files if path.startswith("app/") and path.endswith(".py")]
    if code and not any(path.startswith("app/testing/reports/") for path in files):
        warnings.append(f"the program changed ({len(code)} files) but the test reports weren't remade (full-checks)")
    docs = [path for path in files if DOCS.match(path)]
    if docs and not any(path.startswith("doc/doc_site/site/") for path in files):
        warnings.append(f"the documentation changed ({len(docs)} files) but the site wasn't built (build-site)")
    print(f"{len(files)} files changed ({len(untracked)} new).")
    for line in errors:
        print(f"ERROR    {line}")
    for line in warnings:
        print(f"WARNING  {line}")
    print("Ready to commit." if not errors else "Not ready: fix the errors.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
