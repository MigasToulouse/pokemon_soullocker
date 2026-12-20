"""Command line: picks a mode (init, box, gym...) or a command (install_dependencies...) and runs it from
modes/ or commands/. Modes work on the run, and commands on the program itself."""
import importlib
import os
import sys

from .core import dependencies
from .core.settings import DOCS_DEPENDENCIES, OUTPUT, REQUIRED_DEPENDENCIES, RESOURCES

MODES = {
    "init": "set up a new run",
    "box": "image with every pair",
    "gym": "image of the team against a leader",
    "encounters": "image with the encounters left",
    "reset": "remove the current run",
}
COMMANDS = {
    "install_dependencies": "install the Python packages the program needs",
    "regen_docsite": "make the website of the documentation again",
}
COMMAND_PACKAGES = {"install_dependencies": {}, "regen_docsite": DOCS_DEPENDENCIES}     # every mode: the required ones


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


def check_no_run():
    """init only starts on a clean project: stops with a warning if there's a run, finished or not.
    It's here and not in modes/init.py so it runs before the packages are checked."""
    found = [os.path.basename(f) for f in (RESOURCES, OUTPUT) if os.path.isdir(f)]
    if found:
        sys.exit(f"WARNING: there's already a run in this project (found: {', '.join(found)}).\n"
                 'Run "python soullocke.py reset" first: it removes the run and can keep a backup of its lists '
                 'and images.\nThen run init again. Nothing was changed.')


def main(argv=None):
    args = [a.lower() for a in (sys.argv[1:] if argv is None else argv)]
    name = next((a for a in args if a in MODES or a in COMMANDS), None) or ask_name()
    if name == "init":
        check_no_run()
    dependencies.check(COMMAND_PACKAGES.get(name, REQUIRED_DEPENDENCIES))
    if name == "init":
        dependencies.mention_optional()
    # imported only now: they need the packages checked above
    folder = "commands" if name in COMMANDS else "modes"
    importlib.import_module(f".{folder}.{name}", __package__).run()
