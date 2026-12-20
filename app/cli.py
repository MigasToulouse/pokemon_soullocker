"""Command line: picks a mode (init_run, box, gym...) or a command (init, build_docsite...) and runs it from
modes/ or commands/, with the Python of .venv. Modes work on the run, and commands on the program itself."""
import importlib
import os
import sys

from .core import dependencies, environment
from .core.settings import DOCS_DEPENDENCIES, OUTPUT, REQUIRED_DEPENDENCIES, RESOURCES

MODES = {
    "init_run": "set up a new run",
    "box": "image with every pair",
    "gym": "image of the team against a leader",
    "encounters": "image with the encounters left",
    "reset": "remove the current run",
}
COMMANDS = {
    "init": "get the program ready: use it first, only once",
    "install_dependencies": "install the Python packages that are missing",
    "build_docsite": "build the website of the documentation",
}
COMMAND_PACKAGES = {"init": {}, "install_dependencies": {}, "build_docsite": DOCS_DEPENDENCIES}     # every mode: the required ones

LAUNCHER = "--launcher"         # added by the files that open the program: see prepare


def ask_name():
    """Shows the modes and commands and asks for one."""
    for title, group in (("Modes", MODES), ("Commands", COMMANDS)):
        print(f"{title}:\n")
        for name, description in group.items():
            print(f"    {name:<22}{description}")
        print()
    while True:
        name = input("Which mode or command? ").strip().lower()
        if name in MODES or name in COMMANDS:
            return name
        print("\n  Please type one of the names above, e.g. 'box'.\n")


def _run_folders():
    """The folders of a run, finished or not, that exist."""
    return [os.path.basename(f) for f in (RESOURCES, OUTPUT) if os.path.isdir(f)]


def check_no_run():
    """init_run only starts on a clean project: stops with a warning if there's a run, finished or not.
    It's here and not in modes/init_run.py so it runs before the packages are checked."""
    found = _run_folders()
    if found:
        sys.exit(f"WARNING: there's already a run in this project (found: {', '.join(found)}).\n"
                 'Use reset first: it removes the run and can keep a backup of its lists '
                 'and images.\nThen use init_run again. Nothing was changed.')


def prepare():
    """The first steps of the launchers: runs init, unless it was already done. Returns its exit code."""
    if environment.ready(REQUIRED_DEPENDENCIES):
        return 0
    environment.create()
    return environment.run_again("init")


def main():
    """Runs the mode or command in the arguments, or asks for one. Returns the exit code.
    From a launcher, init goes first if it's needed, and without a run it starts init_run instead of asking."""
    args = [a.lower() for a in sys.argv[1:]]
    launcher = LAUNCHER in args
    args = [a for a in args if a != LAUNCHER]
    name = next((a for a in args if a in MODES or a in COMMANDS), None)
    if launcher and name not in ("init", "install_dependencies"):      # they would ask the same twice
        code = prepare()
        if code:
            return code
        if not args and not _run_folders():
            print("\nThere's no run yet: starting init_run.\n", flush=True)
            name = "init_run"
    name = name or ask_name()
    if not environment.inside():
        if name == "init":
            environment.create()
        else:
            environment.check()
        return environment.run_again(name)
    if name == "init_run":
        check_no_run()
    dependencies.check(COMMAND_PACKAGES.get(name, REQUIRED_DEPENDENCIES))
    if name == "init_run":
        dependencies.mention_optional()
    # imported only now: they need the packages checked above
    folder = "commands" if name in COMMANDS else "modes"
    importlib.import_module(f".{folder}.{name}", __package__).run()
    return 0
