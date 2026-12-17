"""Box mode: every pair in pokemon_list.xlsx -> output/box.png."""
from ..core.settings import OUTPUT_BOX
from ..rendering import render
from ..run import lists, run_config


def run():
    run_config.load()          # stops if init hasn't been run
    render(lists.load_rows(), OUTPUT_BOX)
