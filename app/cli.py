"""Command line: picks a mode (init_run, box, gym_start...) or a dev command (init, build_docsite...) and runs it from
modes/ or dev_commands/, with the Python of .venv. Modes work on the run, and dev commands on the program itself."""
from __future__ import annotations

import importlib
import sys

from .core import dependencies, environment, paths
from .core.log import start_log
from .core.settings import DOCS_DEPENDENCIES, REQUIRED_DEPENDENCIES
from .run import run_config

MODES = {
    "init_run": "set up a new run",
    "box": "image with every pair",
    "gym_start": "image of the team against a leader",
    "gym_finish": "after the fight: the deaths and the tributes",
    "encounters": "image with the encounters left",
    "switch_run": "choose the run to use, if there are several",
    "end_run": "end the run in use: its summary, and its lists and images in the history",
}
DEV_COMMANDS = {
    "init": "get the program ready: use it first, only once",
    "install_dependencies": "install the Python packages that are missing",
    "build_docsite": "build the website of the documentation",
    "clean_project": "remove every run, the history and the downloads, to test from scratch",
}
# the packages each dev command needs. Every mode needs the required ones
DEV_COMMAND_PACKAGES = {"init": {}, "install_dependencies": {}, "build_docsite": DOCS_DEPENDENCIES,
                        "clean_project": {}}

LAUNCHER = "--launcher"         # added by the files that open the program: see prepare
DEBUG = "--debug"               # writes every step in the log, not only what goes wrong


def ask_name() -> str:
    """Shows the modes and dev commands and asks for one. With a gym started, it reminds the players to finish it."""
    started = run_config.started_gym()
    if started:
        print(run_config.GYM_STARTED.format(started) + "\n")
    for title, group in (("Modes", MODES), ("Dev commands", DEV_COMMANDS)):
        print(f"{title}:\n")
        for name, description in group.items():
            print(f"    {name:<22}{description}")
        print()
    while True:
        name = input("Which mode or dev command? ").strip().lower()
        if name in MODES or name in DEV_COMMANDS:
            return name
        print("\n  Please type one of the names above, e.g. 'box'.\n")


def check_active() -> None:
    """The modes work on the active run. With several runs it says which one it is, or stops if none was chosen."""
    found = paths.runs()
    if len(found) > 1:
        if not paths.active_run():
            sys.exit(f"WARNING: there are several runs: {', '.join(map(paths.run_name, found))}.\n"
                     "Use switch_run first to choose one. Nothing was changed.")
        print(f"Active run: {paths.run_name()} (use switch_run to change it)\n")


def prepare() -> int:
    """The first steps of the launchers: runs init, unless it was already done. Returns its exit code."""
    if environment.ready():
        return 0
    environment.create()
    return environment.run_again("init")


def main() -> int:
    """Runs the mode or dev command in the arguments, or asks for one. Returns the exit code.
    From a launcher, init goes first if it's needed, and without a run it starts init_run instead of asking."""
    args = [a.lower() for a in sys.argv[1:]]
    launcher = LAUNCHER in args
    debug = DEBUG in args
    args = [a for a in args if a not in (LAUNCHER, DEBUG)]
    name = next((a for a in args if a in MODES or a in DEV_COMMANDS), None)
    words = args[args.index(name) + 1:] if name == "switch_run" else []     # the run to change to
    if launcher and name not in ("init", "install_dependencies"):      # they would ask the same twice
        code = prepare()
        if code:
            return code
        if not args and not paths.runs():
            print("\nThere's no run yet: starting init_run.\n", flush=True)
            name = "init_run"
    name = name or ask_name()
    if not environment.inside():
        if name == "init":
            environment.create()
        else:
            environment.check()
        return environment.run_again(name, *words, *([DEBUG] if debug else []))
    start_log(f"{name}, {'run: ' + paths.run_name() if paths.active_run() else 'no active run'}", debug)
    if name in MODES and name not in ("init_run", "switch_run"):
        check_active()
    dependencies.check(DEV_COMMAND_PACKAGES.get(name, REQUIRED_DEPENDENCIES))
    if name == "init_run":
        dependencies.mention_optional()
    # imported only now: they need the packages checked above
    folder = "dev_commands" if name in DEV_COMMANDS else "modes"
    importlib.import_module(f".{folder}.{name}", __package__).run(*words)
    return 0
