"""init: gets the program ready to be used. Creates .venv, the project's own Python environment, and installs
the packages in it. It also offers developers the git hook of the checks, and to activate .venv by itself in the
terminals opened in the project.
cli.main creates .venv before running this, as this already runs in it.
Standard library only, as it runs when the packages aren't there yet."""
from __future__ import annotations

from ..core import dependencies, git_hook, terminal


def run() -> None:
    dependencies.install()
    git_hook.offer()
    terminal.offer()
    print("\nThe program is ready. Use init_run to set up a run.")
