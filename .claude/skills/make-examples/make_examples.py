"""Makes the example images of doc/examples again, from examples.json, in scratch runs (one per game), into
%TEMP%/soullocker_scratch/examples_out for review. install_examples.py copies them into doc/examples.

    uv run python .claude/skills/make-examples/make_examples.py [box gym ...]   # all, or only these
    uv run python .claude/skills/make-examples/make_examples.py --stale         # exit 1 if doc/examples is out of date
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys

import examples_lib as lib
from examples_lib import scratch


def main(args: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if "--stale" in args:
        stale = lib.out_of_date()
        print(f"Out of date: {', '.join(stale)}" if stale else "The examples are up to date.")
        return 1 if stale else 0
    spec = lib.load_spec()
    unknown = [n for n in args if n not in spec]
    if unknown:
        sys.exit(f"No example called {', '.join(unknown)}: {', '.join(spec)}")
    chosen = {n: spec[n] for n in args or spec}
    os.makedirs(lib.OUT, exist_ok=True)
    made = lib.read(lib.MADE)
    for name, item in chosen.items():            # an image not made again this time can't stay as if it were
        made.pop(name, None)
        for f in lib.outputs(name, item):
            if os.path.exists(os.path.join(lib.OUT, f)):
                os.remove(os.path.join(lib.OUT, f))
    now = lib.fingerprint()
    selected = os.path.join(lib.OUT, "selected.json")
    with open(selected, "w", encoding="utf-8") as f:
        json.dump(chosen, f)
    failed = []
    for game in sorted({item["game"] for item in chosen.values()}):
        name = f"examples_{game}"
        print(f"{game}: scratch run")
        root = scratch.make(name)
        ok = scratch.run_mode(name, "init_run", scratch.PRESETS[game], last=1) == 0
        if ok:
            process = subprocess.run([scratch.PYTHON, os.path.join(lib.HERE, "render_examples.py"), root, selected,
                                      game, lib.OUT], cwd=root, capture_output=True, text=True, encoding="utf-8",
                                     errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
            lines = [line for line in (process.stdout + process.stderr).splitlines() if line.strip()]
            ok = process.returncode == 0
            for line in (lines if not ok else [x for x in lines if x.startswith("made ")])[-15:]:
                print(f"    {scratch.shown(line)}")
        shutil.rmtree(root, ignore_errors=True)
        for name_, item in chosen.items():
            if item["game"] == game:
                if ok and all(os.path.exists(os.path.join(lib.OUT, f)) for f in lib.outputs(name_, item)):
                    made[name_] = now
                else:
                    failed.append(name_)
    os.remove(selected)
    with open(lib.MADE, "w", encoding="utf-8") as f:
        json.dump(made, f, indent=2)
    print(f"\nImages in {scratch.shown(lib.OUT)}"
          + (f": failed {', '.join(failed)}" if failed else ". Show them to the owner; install only with a yes"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
