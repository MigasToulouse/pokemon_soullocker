"""Checks the Python packages listed in config.json and installs the missing ones with pip.
Standard library only: it runs before anything that needs those packages is imported."""
import importlib
import importlib.util
import subprocess
import sys

from .settings import OPTIONAL_DEPENDENCIES, REQUIRED_DEPENDENCIES


def _missing(packages):
    return [pkg for pkg, module in packages.items() if importlib.util.find_spec(module) is None]


def _pip_install(packages):
    print("Installing", ", ".join(packages), "...")
    result = subprocess.run([sys.executable, "-m", "pip", "install", *packages])
    importlib.invalidate_caches()
    return result.returncode == 0


def _install_or_abort(packages, all_packages):
    """Installs packages with pip. If pip fails, or any of them still can't be imported, stops the program."""
    ok = _pip_install(packages)
    still_missing = [p for p in packages if p in _missing(all_packages)]
    if ok and not still_missing:
        return
    failed = still_missing or packages
    sys.exit("\nERROR: couldn't install " + ", ".join(failed) + ". Execution aborted.\n"
             "Check the pip messages above, install them yourself with:\n"
             f'  "{sys.executable}" -m pip install ' + " ".join(f'"{p}"' for p in failed) +
             "\nand run the program again.")


def ensure(offer_optional=False):
    """Installs the missing required packages. With offer_optional, asks whether to install each
    missing optional package. Any failed install stops the program."""
    missing = _missing(REQUIRED_DEPENDENCIES)
    if missing:
        _install_or_abort(missing, REQUIRED_DEPENDENCIES)
    if not offer_optional:
        return
    for pkg in _missing(OPTIONAL_DEPENDENCIES):
        answer = input(f"{pkg} is optional but gives much better background removal. Install it? (y/n): ")
        if answer.strip().lower() in ("y", "yes"):
            _install_or_abort([pkg], OPTIONAL_DEPENDENCIES)
