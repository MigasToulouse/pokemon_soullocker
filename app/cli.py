"""Command line: picks the mode (init / box / gym / encounters / reset) and runs it from modes/."""
import importlib
import os
import sys

from .core import dependencies
from .core.settings import OUTPUT, RESOURCES

MODES = ("init", "box", "gym", "encounters", "reset")


def ask_mode():
    while True:
        mode = input("Mode (init / box / gym / encounters / reset): ").strip().lower()
        if mode in MODES:
            return mode
        print("\n  Please type 'init', 'box', 'gym', 'encounters' or 'reset'.\n")


def check_no_run():
    """init only starts on a clean project: stops with a warning if there's a run, finished or not.
    It's here and not in modes/init.py so it runs before any package is installed."""
    found = [os.path.basename(f) for f in (RESOURCES, OUTPUT) if os.path.isdir(f)]
    if found:
        sys.exit(f"WARNING: there's already a run in this project (found: {', '.join(found)}).\n"
                 'Run "python soullocke.py reset" first: it removes the run and can keep a backup of its lists '
                 'and images.\nThen run init again. Nothing was changed.')


def main(argv=None):
    args = [a.lower() for a in (sys.argv[1:] if argv is None else argv)]
    mode = next((a for a in args if a in MODES), None) or ask_mode()
    if mode == "init":
        check_no_run()
    dependencies.ensure(offer_optional=mode == "init")
    # imported only now: the modes need the packages checked above
    importlib.import_module(f".modes.{mode}", __package__).run()
