"""Helpers for the questions asked in the terminal, shared by the modes."""
from __future__ import annotations

import shutil

YES_NO = {"yes": True, "y": True, "no": False, "n": False}


def ask_yes_no(question: str, default: bool | None = None) -> bool:
    """Asks until the answer is yes, no, y or n. Enter means default, if there is one."""
    while True:
        typed = input(question).strip().lower()
        if not typed and default is not None:
            return default
        if typed in YES_NO:
            return YES_NO[typed]
        print("\n  Please type 'yes' or 'no' (or just 'y' or 'n').\n")


def in_columns(items: list[str], rows: int = 10, fit: bool = False) -> str:
    """Lays the texts out top to bottom in columns of `rows` each.
    fit = make the columns longer when there are too many to fit across the terminal."""
    width = max(len(i) for i in items) + 4
    if fit:
        across = max(1, (shutil.get_terminal_size().columns - 4) // width)
        rows = max(rows, -(-len(items) // across))
    lines = []
    for r in range(min(rows, len(items))):
        lines.append("    " + "".join(i.ljust(width) for i in items[r::rows]).rstrip())
    return "\n".join(lines)
