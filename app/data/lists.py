"""The Excel lists in run_data: pokemon_list.xlsx (Pokemon 1 | Nickname | Pokemon 2 | Location)
and gym_list.xlsx (the same columns + Leader). First sheet, first row = headers."""
import os
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill

from ..pairs import DEAD_MARK, MISSED, UNKNOWN
from ..settings import GYM_LIST, GYM_LIST_HEADERS, POKEMON_LIST, POKEMON_LIST_HEADERS, ROOT

LISTS = {POKEMON_LIST: POKEMON_LIST_HEADERS, GYM_LIST: GYM_LIST_HEADERS}
COLUMN_WIDTHS = {"Location": 18, "Leader": 18}
HINTS = [                    # written to the right of the columns of a new list, one per row
    "How to fill in this list:",
    "Onix* = shiny Pokémon (* after its name)",
    f"Kaladink{DEAD_MARK} = dead pair ({DEAD_MARK} after the nickname)",
    f"{MISSED} as the nickname, in capitals = missed encounter",
    f"{UNKNOWN} or an empty Pokémon cell = Pokémon not known yet",
    "No nickname = the row isn't drawn",
]


def rel(path):
    return os.path.relpath(path, ROOT)


def retry_if_locked(action, path):
    """Runs action(); while the file is open in another program (Excel, an image editor...), asks to
    close it and retries when the user presses Enter."""
    while True:
        try:
            return action()
        except PermissionError:
            what = f"A file in {rel(path)}" if os.path.isdir(path) else rel(path)
            input(f"{what} is locked (open in another program?). Close it and press Enter to retry...")


# ---------- creating ----------
def _create(path, headers):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.append(headers)
    for cell in ws[1]:
        cell.font = Font(name="Arial", bold=True, color="FFFFFF")
        cell.fill = PatternFill("solid", fgColor="225A37")
        cell.alignment = Alignment(horizontal="center")
    for cell in ws[1]:
        ws.column_dimensions[cell.column_letter].width = COLUMN_WIDTHS.get(cell.value, 16)
    ws.freeze_panes = "A2"
    hint_col = len(headers) + 2             # an empty column in between keeps them apart from the list
    for row, hint in enumerate(HINTS, 1):
        cell = ws.cell(row=row, column=hint_col, value=hint)
        cell.font = Font(name="Arial", bold=row == 1, italic=row > 1, color="666666")
    ws.column_dimensions[cell.column_letter].width = 58
    wb.save(path)


def create_lists():
    """Creates the missing lists with headers only. Existing lists are never overwritten (only warned).
    Returns the paths of the lists created now."""
    created = []
    for path, headers in LISTS.items():
        if os.path.exists(path):
            print(f"WARNING: {rel(path)} already exists. It won't be overwritten or changed.")
            continue
        retry_if_locked(lambda: _create(path, headers), path)
        print(f"Created {rel(path)} (headers only)")
        created.append(path)
    return created


# ---------- updating ----------
def add_locations(path, names):
    """Appends one row per location (only the Location column filled).
    Locations already in the list are not repeated, and existing rows are never changed."""
    wb = retry_if_locked(lambda: openpyxl.load_workbook(path), path)
    ws = wb.worksheets[0]
    loc_col = POKEMON_LIST_HEADERS.index("Location") + 1
    present = {str(row[0]).strip().lower() for row in ws.iter_rows(min_row=2, min_col=loc_col, max_col=loc_col,
                                                                      values_only=True) if row[0] is not None}
    # only the list's own columns count: the hints on the right also use the first rows
    last = max((c.row for row in ws.iter_rows(max_col=len(POKEMON_LIST_HEADERS)) for c in row if c.value not in (None, "")), default=1)
    added = 0
    for name in names:
        if name.lower() in present:
            continue
        last += 1
        ws.cell(row=last, column=loc_col, value=name).font = Font(name="Arial")
        added += 1
    retry_if_locked(lambda: wb.save(path), path)
    print(f"Added {added} locations to {rel(path)}")


# ---------- reading ----------
def load_rows(path=POKEMON_LIST, quiet=False):
    """Reads the pairs: (Pokémon 1, Nickname, Pokémon 2, Location).
    Rows without a nickname are skipped. "*" after a Pokémon name = shiny.
    In a row with a nickname, an empty or "?" Pokémon cell is drawn as Unown "?".
    quiet = only return the rows: no messages, and no stop if there are none."""
    if not os.path.exists(path):
        sys.exit(f'Can\'t find {rel(path)}. Run "python soullocke.py init" first.')
    wb = retry_if_locked(lambda: openpyxl.load_workbook(path, read_only=True, data_only=True), path)
    ws = wb.worksheets[0]
    rows, pending = [], 0
    for values in ws.iter_rows(min_row=2, max_col=4, values_only=True):
        cells = ["" if v is None else str(v).strip() for v in values]
        cells += [""] * (4 - len(cells))
        if not any(cells):
            continue
        if not cells[1]:          # e.g. a location filled in by init with no catch yet
            pending += 1
            continue
        rows.append(tuple(cells))
    wb.close()
    if quiet:
        return rows
    if pending:
        print(f"{pending} rows without a nickname yet (not shown)")
    if not rows:
        sys.exit(f"{rel(path)} has no Pokémon rows (the first row is read as headers).")
    print(f"Read {len(rows)} rows from {rel(path)}")
    return rows
