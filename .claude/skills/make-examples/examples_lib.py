"""What make_examples.py and install_examples.py share: the examples, where they go, and the fingerprint of what
they're drawn from."""
from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scratch"))
import scratch  # noqa: E402

PROJECT = scratch.PROJECT
SPEC = os.path.join(HERE, "examples.json")
OUT = os.path.join(scratch.BASE, "examples_out")
MADE = os.path.join(OUT, "fingerprint.json")         # {image: fingerprint of its inputs when it was made}
INSTALLED = os.path.join(HERE, "installed.json")     # the same, for the images in doc/examples (committed)
EXAMPLES = os.path.join(PROJECT, "doc", "examples")
# what the images are drawn from, as git pathspecs: if any of it changes, they may be out of date
INPUTS = [".claude/skills/make-examples/examples.json", ".claude/skills/make-examples/render_examples.py",
          "app/rendering", "app/imaging.py", "app/core/pairs.py", "app/modes/gym_finish.py", "app/modes/encounters.py",
          "app/downloads", "app/static/images", "app/static/maps", "app/static/data/region_maps.json",
          "app/static/data/games.json"]
CONFIG_PARTS = ("style", "static_images", "limits")


def load_spec() -> dict[str, dict]:
    with open(SPEC, encoding="utf-8") as f:
        return {k: v for k, v in json.load(f).items() if not k.startswith("_")}


def outputs(name: str, item: dict) -> list[str]:
    return [name + ".png"] + ([name + "_map.png"] if item["kind"] == "encounters" else [])


def fingerprint() -> str:
    """A hash of the inputs: the files of INPUTS that git knows or would add, and parts of config.json. The same on
    Windows and Linux (paths with /, line endings ignored)."""
    listed = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", *INPUTS],
                            cwd=PROJECT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    digest = hashlib.sha256()
    for path in sorted(set(listed.split("\n")) - {""}):
        full = os.path.join(PROJECT, *path.split("/"))
        if os.path.isfile(full):
            digest.update(path.encode())
            with open(full, "rb") as f:
                digest.update(f.read().replace(b"\r\n", b"\n"))
    with open(os.path.join(PROJECT, "app", "config.json"), encoding="utf-8") as f:
        config = json.load(f)
    digest.update(json.dumps({k: config.get(k) for k in CONFIG_PARTS}, sort_keys=True).encode())
    return digest.hexdigest()[:16]


def read(path: str) -> dict[str, str]:
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def out_of_date() -> list[str]:
    """The examples in doc/examples drawn from older inputs, or never installed with a fingerprint."""
    installed, now = read(INSTALLED), fingerprint()
    return [name for name in load_spec() if installed.get(name) != now]
