"""install_dependencies: installs the missing Python packages in .venv, which init has created.
Modes and the other dev commands only check them. Standard library only, as it runs when the packages aren't there
yet."""
from __future__ import annotations

from ..core import dependencies


def run() -> None:
    dependencies.install()
