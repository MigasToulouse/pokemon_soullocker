"""The Python packages listed in config.json: every mode and command checks the ones it needs,
and only the commands init and install_dependencies install them, in .venv (environment.sync).
Standard library only: it runs before anything that needs those packages is imported."""
import importlib
import importlib.util
import sys

from . import environment
from .prompts import ask_yes_no
from .settings import DOCS_DEPENDENCIES, OPTIONAL_DEPENDENCIES, REQUIRED_DEPENDENCIES

INSTALL = "Use the command install_dependencies"


def _missing(packages):
    return [pkg for pkg, module in packages.items() if importlib.util.find_spec(module) is None]


# ---------- checking ----------
def check(packages):
    """Stops with a warning if any of the packages is missing. It never installs anything."""
    missing = _missing(packages)
    if missing:
        sys.exit(f"WARNING: these Python packages are missing: {', '.join(missing)}.\n"
                 f"{INSTALL} first, then try again. Nothing was changed.")


def mention_optional():
    """Says which optional packages are missing. The program works without them."""
    missing = _missing(OPTIONAL_DEPENDENCIES)
    if missing:
        print(f"Note: the optional package {', '.join(missing)} isn't installed. It removes the background of images "
              f"much better.\nTo use it, press Ctrl+C now. {INSTALL}, then init_run again.\n")


# ---------- installing ----------
def _install(packages, *group):
    """Installs the missing packages, all required or all of a group. Stops if any still can't be imported."""
    missing = _missing(packages)
    print(f"\nInstalling {', '.join(missing)}...\n", flush=True)
    worked = environment.sync(*group)
    importlib.invalidate_caches()
    if not worked or _missing(packages):
        sys.exit(f"\nERROR: couldn't install {', '.join(_missing(packages) or missing)}.\n"
                 "Check the messages above and your internet connection, then try again.")


def install():
    """Installs the missing required packages, and the other ones only if they're wanted."""
    if _missing(REQUIRED_DEPENDENCIES):
        _install(REQUIRED_DEPENDENCIES)
    print(f"\nRequired packages ({', '.join(REQUIRED_DEPENDENCIES)}): ready")
    for group, packages, use in (
            ("optional", OPTIONAL_DEPENDENCIES, "removes the background of images much better"),
            ("docs", DOCS_DEPENDENCIES, "only to build the website of the documentation (build_docsite)")):
        names = ", ".join(packages)
        if not _missing(packages):
            print(f"\nOptional, {names}: ready")
            continue
        print(f"\nOptional, {names}: {use}.")
        if ask_yes_no("Install? (yes / no, Enter = no): ", default=False):
            _install(packages, group)
    print("\nDone.")
