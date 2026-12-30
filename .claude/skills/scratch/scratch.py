"""Scratch copies of the program, to try things or make images without touching the real runs. Each one is a folder
in the system's temporary folder (shown as %TEMP%) with a copy of app/ (without the tests) and of shared_sprites/,
so its runs are its own and the sprites aren't downloaded again.

    uv run python .claude/skills/scratch/scratch.py new <name> [--game X|Sword|HeartGold|Emerald] [--answers "..."]
    uv run python .claude/skills/scratch/scratch.py run <name> <mode> [--answers "..."]
    uv run python .claude/skills/scratch/scratch.py list
    uv run python .claude/skills/scratch/scratch.py remove <name>

new makes it again from the project's app/ (removing an older one with the name) and, with --game or --answers,
starts a run with init_run. Answers are the lines typed, with \\n between them.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import tempfile

PROJECT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
BASE = os.path.join(tempfile.gettempdir(), "soullocker_scratch")
PYTHON = os.path.join(PROJECT, ".venv", "Scripts" if os.name == "nt" else "bin", "python")
# init_run's answers: game, romhack (none), generation (Enter = the game's), level cap, tributes clause, encounters
# until the next gym (Enter = yes), then both players
PRESETS = {"x": "X\n\n\nmax\nno\n\nboy\nLeo\ngirl\nAna\n",
           "x-clauses": "X\n\n\nmax\nyes\nyes\nyes\n\nboy\nLeo\ngirl\nAna\n",
           "sword": "Sword\n\n\nmax\nno\n\nboy\nLeo\ngirl\nAna\n",
           "heartgold": "HeartGold\n\n\nmax\nno\n\nboy\nLeo\ngirl\nAna\n",
           "emerald": "Emerald\n\n1\nmax\nno\n\nboy\nLeo\ngirl\nAna\n"}


def shown(path: str) -> str:
    """The path for messages, without the user's folders."""
    return path.replace(tempfile.gettempdir(), "%TEMP%").replace(PROJECT, ".")


def folder(name: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9][\w-]{0,39}", name):
        sys.exit(f"Not a scratch name: {name!r} (letters, digits, _ and -, starting with a letter or digit)")
    return os.path.join(BASE, name)


def make(name: str) -> str:
    root = folder(name)
    if os.path.exists(root):
        shutil.rmtree(root)
    shutil.copytree(os.path.join(PROJECT, "app"), os.path.join(root, "app"),
                    ignore=shutil.ignore_patterns("testing", "__pycache__", "*.pyc"))
    sprites = os.path.join(PROJECT, "shared_sprites")
    if os.path.isdir(sprites):
        shutil.copytree(sprites, os.path.join(root, "shared_sprites"))
    return root


def run_mode(name: str, mode: str, answers: str = "", quiet: bool = True, last: int = 6) -> int:
    """Runs a mode of the scratch copy with its own app/, the answers piped in."""
    root = folder(name)
    if not os.path.isdir(os.path.join(root, "app")):
        sys.exit(f"No scratch called {name}: make it with new.")
    if not re.fullmatch(r"[a-z_]+", mode):
        sys.exit(f"Not a mode: {mode!r}")
    code = (f"import sys; sys.path.insert(0, {root!r}); import app; "
            f"assert app.__file__.startswith({root!r}), app.__file__; "
            f"from app.modes import {mode}; {mode}.run()")
    process = subprocess.run([PYTHON, "-c", code], cwd=root, input=answers, capture_output=True, text=True,
                             encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    lines = [line for line in (process.stdout + process.stderr).splitlines() if line.strip()]
    for line in (lines[-last:] if last else []) if quiet else lines:
        print(f"    {shown(line)}")
    return process.returncode


def value(args: list[str], flag: str) -> str:
    at = args.index(flag)
    if at + 1 >= len(args):
        sys.exit(f"Give a value after {flag}.")
    return args[at + 1]


def answers_of(args: list[str]) -> str | None:
    if "--game" in args:
        game = value(args, "--game").lower()
        if game not in PRESETS:
            sys.exit(f"No preset for {game}: {', '.join(PRESETS)}, or give --answers")
        return PRESETS[game]
    if "--answers" in args:
        return value(args, "--answers").replace("\\n", "\n")
    return None


def main(args: list[str]) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if not args or args[0] not in ("new", "run", "list", "remove"):
        print(__doc__)
        return 1
    if args[0] == "list":
        names = sorted(n for n in os.listdir(BASE) if n != "examples_out") if os.path.isdir(BASE) else []
        for name in names:
            runs = [f for f in os.listdir(os.path.join(BASE, name)) if f.endswith("_run_generated")]
            print(f"{name:24} {', '.join(runs) or 'no run'}")
        print(f"{len(names)} scratch copies in {shown(BASE)}")
        return 0
    if len(args) < 2:
        sys.exit("Give the scratch's name.")
    if args[0] == "remove":
        root = folder(args[1])
        shutil.rmtree(root, ignore_errors=True)
        print(f"Removed {shown(root)}")
        return 0
    if args[0] == "new":
        answers = answers_of(args)
        root = make(args[1])
        print(f"Scratch copy: {shown(root)}")
        if answers is None:
            return 0
        print("init_run:")
        code = run_mode(args[1], "init_run", answers)
        runs = [f for f in os.listdir(root) if f.endswith("_run_generated")]
        print(f"Run: {', '.join(runs) or 'none'}" if code == 0 else "init_run failed.")
        return code
    if len(args) < 3:
        sys.exit("Give the mode to run.")
    return run_mode(args[1], args[2], answers_of(args) or "", quiet=False)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
