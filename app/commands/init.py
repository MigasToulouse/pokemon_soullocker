"""init: gets the program ready to be used. Creates .venv, the project's own Python environment, and installs
the packages in it. cli.main creates .venv before running this, as this already runs in it.
Standard library only, as it runs when the packages aren't there yet."""
from ..core import dependencies


def run():
    dependencies.install()
    print("The program is ready. Use init_run to set up a run.")
