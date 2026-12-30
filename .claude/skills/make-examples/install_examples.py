"""Copies the images made by make_examples.py into doc/examples, only with the owner's yes, and saves the fingerprint
of each in installed.json. Refuses images drawn from older inputs than the current ones.

    uv run python .claude/skills/make-examples/install_examples.py [box gym ...]   # all, or only these
"""
from __future__ import annotations

import json
import os
import shutil
import sys

import examples_lib as lib


def main(args: list[str]) -> int:
    spec = lib.load_spec()
    unknown = [n for n in args if n not in spec]
    if unknown:
        sys.exit(f"No example called {', '.join(unknown)}: {', '.join(spec)}")
    chosen = args or list(spec)
    made, now = lib.read(lib.MADE), lib.fingerprint()
    old = [n for n in chosen if made.get(n) != now
           or not all(os.path.exists(os.path.join(lib.OUT, f)) for f in lib.outputs(n, spec[n]))]
    if old:
        sys.exit(f"Not made from the current inputs: {', '.join(old)}. Make them again first.")
    installed = lib.read(lib.INSTALLED)
    for name in chosen:
        for f in lib.outputs(name, spec[name]):
            shutil.copy2(os.path.join(lib.OUT, f), os.path.join(lib.EXAMPLES, f))
        installed[name] = now
    with open(lib.INSTALLED, "w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(sorted(installed.items())), f, indent=2)
        f.write("\n")
    print(f"Copied into doc/examples: {', '.join(chosen)}. Rebuild the site.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
