"""The Python packages listed in config.json: every mode and command checks the ones it needs,
and only the command install_dependencies installs them, with pip.
Standard library only: it runs before anything that needs those packages is imported."""
import importlib
import importlib.util
import re
import subprocess
import sys

from .prompts import ask_yes_no
from .settings import DOCS_DEPENDENCIES, OPTIONAL_DEPENDENCIES, REQUIRED_DEPENDENCIES

INSTALL = 'Run "python soullocke.py install_dependencies"'


def _missing(packages):
    return [pkg for pkg, module in packages.items() if importlib.util.find_spec(module) is None]


def _names(packages):
    """The packages as shown in messages, without their versions: 'mkdocs>=1.6,<2' -> 'mkdocs'."""
    return ", ".join(re.split("[<>=]", pkg)[0] for pkg in packages)


# ---------- checking ----------
def check(packages):
    """Stops with a warning if any of the packages is missing. It never installs anything."""
    missing = _missing(packages)
    if missing:
        sys.exit(f"WARNING: these Python packages are missing: {_names(missing)}.\n"
                 f"{INSTALL} first, then try again. Nothing was changed.")


def mention_optional():
    """Says which optional packages are missing. The program works without them."""
    missing = _missing(OPTIONAL_DEPENDENCIES)
    if missing:
        print(f"Note: the optional package {_names(missing)} isn't installed. It removes the background of images "
              f"much better.\nTo use it, press Ctrl+C now. {INSTALL}, then init again.\n")


# ---------- installing ----------
def _install(packages, group):
    """Installs packages of a group with pip. If pip fails, or any of them still can't be imported, stops."""
    print(f"\nInstalling {_names(packages)}...\n", flush=True)
    result = subprocess.run([sys.executable, "-m", "pip", "install", *packages])
    importlib.invalidate_caches()
    still_missing = [p for p in packages if p in _missing(group)]
    if result.returncode == 0 and not still_missing:
        return
    failed = still_missing or packages
    sys.exit(f"\nERROR: couldn't install {_names(failed)}.\n"
             "Check the pip messages above, install them yourself with:\n"
             f'  "{sys.executable}" -m pip install ' + " ".join(f'"{p}"' for p in failed) +
             "\nor try again.")


def install():
    """Installs the missing required packages, and the other ones only if they're wanted."""
    missing = _missing(REQUIRED_DEPENDENCIES)
    if missing:
        _install(missing, REQUIRED_DEPENDENCIES)
    print(f"\nRequired packages ({_names(REQUIRED_DEPENDENCIES)}): ready")
    for group, use in ((OPTIONAL_DEPENDENCIES, "removes the background of images much better"),
                       (DOCS_DEPENDENCIES, "only to make the website of the documentation (regen_docsite)")):
        missing = _missing(group)
        if not missing:
            print(f"\nOptional, {_names(group)}: ready")
            continue
        print(f"\nOptional, {_names(missing)}: {use}.")
        if ask_yes_no("Install? (yes / no, Enter = no): ", default=False):
            _install(missing, group)
    print("\nDone.")
