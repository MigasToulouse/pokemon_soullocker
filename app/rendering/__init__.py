"""Drawing the Soullocke images (box table, gym table + VS banner, map of the encounters, summary of the run)."""
from .region_map import render_map
from .summary import render_summary
from .table import render

__all__ = ["render", "render_map", "render_summary"]
