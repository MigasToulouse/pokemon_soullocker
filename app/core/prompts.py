"""Helpers for the questions asked in the terminal, shared by the modes."""
from __future__ import annotations

import shutil
from typing import Callable, TypeVar

T = TypeVar("T")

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


# ---------- numbered lists of options ----------
def numbered(items: list[str]) -> str:
    """The options numbered from 1, in columns that fit the terminal, so they can be typed by number."""
    digits = len(str(len(items)))
    return in_columns([f"{n:>{digits}}. {item}" for n, item in enumerate(items, 1)], fit=True)


def from_number(typed: str, items: list[T]) -> T | None:
    """The item with the number typed in numbered(items), or None if it isn't one of the numbers."""
    typed = typed.strip()
    return items[int(typed) - 1] if typed.isdecimal() and 1 <= int(typed) <= len(items) else None


def pick(typed: str, items: list[str], key: Callable[[str], str] = str.lower) -> str | None:
    """The option typed as its name (compared by key) or else as its number in numbered(items); None if neither.
    A name made only of digits wins over the number."""
    by_key = {key(item): item for item in items}
    found = by_key.get(key(typed.strip()))
    return found if found is not None else from_number(typed, items)
