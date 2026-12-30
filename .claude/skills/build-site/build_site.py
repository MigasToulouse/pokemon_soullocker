"""Builds the website of the documentation (doc/doc_site/site) with MkDocs, strict: any warning fails.

    uv run python .claude/skills/build-site/build_site.py
"""
import os
import subprocess
import sys

PYTHON = os.path.abspath(os.path.join(".venv", "Scripts" if os.name == "nt" else "bin", "python"))


def main():
    process = subprocess.run([PYTHON, "-m", "mkdocs", "build", "--strict"], cwd=os.path.join("doc", "doc_site"),
                             env=dict(os.environ, NO_MKDOCS_2_WARNING="1"), capture_output=True, text=True,
                             encoding="utf-8", errors="replace")
    for line in (process.stdout + process.stderr).splitlines():
        if line.strip() and not line.startswith("INFO"):
            print(line)
    print("Site built, no warnings." if process.returncode == 0 else "The build failed.")
    return process.returncode


if __name__ == "__main__":
    sys.exit(main())
