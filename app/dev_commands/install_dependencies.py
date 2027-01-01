"""install_dependencies: installs the missing Python packages in .venv, which init has created.
Modes and the other dev commands only check them. It also offers developers the git hook of the checks.
Standard library only, as it runs when the packages aren't there yet."""
from __future__ import annotations

from ..core import dependencies, git_hook


def run() -> None:
    dependencies.install()
    git_hook.offer()
