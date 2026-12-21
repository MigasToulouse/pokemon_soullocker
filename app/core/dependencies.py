"""The Python packages listed in config.json: every mode and dev command checks the ones it needs,
and only the dev commands init and install_dependencies install them, in .venv (environment.sync).
Standard library only: it runs before anything that needs those packages is imported."""
from __future__ import annotations

import importlib
import importlib.metadata
import importlib.util
import sys

from . import environment
from .prompts import ask_yes_no
from .settings import DOCS_DEPENDENCIES, OPTIONAL_DEPENDENCIES, REQUIRED_DEPENDENCIES

INSTALL = "Type soullocker install_dependencies"


def _installed(package: str, module: str) -> bool:
    """Whether it's all there. An interrupted installation can leave the module's folder without the package's
    record, so both are needed."""
    try:
        importlib.metadata.version(package)
    except importlib.metadata.PackageNotFoundError:
        return False
    return importlib.util.find_spec(module) is not None


def _missing(packages: dict[str, str]) -> list[str]:
    return [package for package, module in packages.items() if not _installed(package, module)]


def ready() -> bool:
    """Whether the required packages are there."""
    return not _missing(REQUIRED_DEPENDENCIES)


# ---------- checking ----------
def check(packages: dict[str, str]) -> None:
    """Stops with a warning if any of the packages is missing. It never installs anything."""
    missing = _missing(packages)
    if missing:
        sys.exit(f"WARNING: these Python packages are missing: {', '.join(missing)}.\n"
                 f"{INSTALL} first, then try again. Nothing was changed.")


def mention_optional() -> None:
    """Says which optional packages are missing. The program works without them."""
    missing = _missing(OPTIONAL_DEPENDENCIES)
    if missing:
        print(f"Note: the optional package {', '.join(missing)} isn't installed. It removes the background of images "
              f"much better.\nTo use it, press Ctrl+C now. {INSTALL}, then init_run again.\n")


# ---------- installing ----------
def _install(packages: dict[str, str], *group: str) -> None:
    """Installs the missing packages, all required or all of a group. Stops if any still can't be imported."""
    missing = _missing(packages)
    print(f"\nInstalling {', '.join(missing)}...\nIt can take several minutes, even if nothing seems to happen. "
          "Don't close the window.\n", flush=True)
    worked = environment.sync(*group)
    importlib.invalidate_caches()
    if not worked or _missing(packages):
        sys.exit(f"\nERROR: couldn't install {', '.join(_missing(packages) or missing)}.\n"
                 "Check the messages above and your internet connection, then try again.")


def install() -> None:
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
