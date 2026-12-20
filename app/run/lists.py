"""The Excel lists in run_data: pokemon_list.xlsx (Pokemon 1 | Nickname | Pokemon 2 | Location)
and gym_list.xlsx (the same columns + Leader, with GYM_SIZE rows for each leader). First sheet, first row = headers."""
import os
import sys

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation

from ..core import paths
from ..core.files import rel, retry_if_locked
from ..core.pairs import DEAD_MARK, MISSED, UNKNOWN, clean_nick
from ..core.settings import GYM_LIST_HEADERS, GYM_SIZE, POKEMON_LIST_HEADERS

COLUMN_WIDTHS = {"Location": 18, "Leader": 18}
CHOICES_SHEET = "Pokemon"         # hidden sheet of pokemon_list.xlsx with the names of the drop-down lists
CHOICES_NAME = "PokemonNames"     # defined name of its cells: Excel keeps it when saving, openpyxl can read it
HINTS = [                    # written to the right of the columns of a new list, one per row
    "How to fill in this list:",
    "Onix* = shiny Pokémon (* after its name)",
    f"Kaladink{DEAD_MARK} = dead pair ({DEAD_MARK} after the nickname)",
    f"{MISSED} as the nickname, in capitals = missed encounter",
    f"{UNKNOWN} or an empty Pokémon cell = Pokémon not known yet",
    "No nickname = the row is only drawn in encounters mode",
]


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
    for path, headers in ((paths.POKEMON_LIST, POKEMON_LIST_HEADERS), (paths.GYM_LIST, GYM_LIST_HEADERS)):
        if os.path.exists(path):
            print(f"WARNING: {rel(path)} already exists. It won't be overwritten or changed.")
            continue
        retry_if_locked(lambda path=path, headers=headers: _create(path, headers), path)
        print(f"Created {rel(path)} (headers only)")
        created.append(path)
    return created


# ---------- updating ----------
def _last_row(ws, headers):
    """Last row in use. Only the list's own columns count: the hints on the right also use the first rows."""
    return max((c.row for row in ws.iter_rows(max_col=len(headers)) for c in row if c.value not in (None, "")),
               default=1)


def add_locations(path, names):
    """Appends one row per location (only the Location column filled).
    Locations already in the list are not repeated, and existing rows are never changed."""
    wb = retry_if_locked(lambda: openpyxl.load_workbook(path), path)
    ws = wb.worksheets[0]
    loc_col = POKEMON_LIST_HEADERS.index("Location") + 1
    present = {str(row[0]).strip().lower() for row in ws.iter_rows(min_row=2, min_col=loc_col, max_col=loc_col,
                                                                      values_only=True) if row[0] is not None}
    last = _last_row(ws, POKEMON_LIST_HEADERS)
    added = 0
    for name in names:
        if name.lower() in present:
            continue
        last += 1
        ws.cell(row=last, column=loc_col, value=name).font = Font(name="Arial")
        added += 1
    retry_if_locked(lambda: wb.save(path), path)
    print(f"Added {added} locations to {rel(path)}")


def add_pokemon_choices(names):
    """Adds a drop-down list with these Pokémon names to both Pokémon cells of every row with a location in
    pokemon_list.xlsx. Other texts are still accepted: "Onix*", "?", forms..."""
    wb = retry_if_locked(lambda: openpyxl.load_workbook(paths.POKEMON_LIST), paths.POKEMON_LIST)
    ws = wb.worksheets[0]
    sheet = wb.create_sheet(CHOICES_SHEET)
    for name in names:
        sheet.append([name])
    sheet.sheet_state = "veryHidden"        # not even in Excel's Unhide menu
    sheet.protection.sheet = True           # read-only, without a password
    wb.defined_names[CHOICES_NAME] = DefinedName(CHOICES_NAME, attr_text=f"{CHOICES_SHEET}!$A$1:$A${len(names)}")
    choices = DataValidation(type="list", formula1=f"={CHOICES_NAME}", allow_blank=True, showErrorMessage=False)
    location = POKEMON_LIST_HEADERS.index("Location") + 1
    for row in range(2, ws.max_row + 1):
        if ws.cell(row=row, column=location).value:
            for column in (POKEMON_LIST_HEADERS.index("Pokemon 1") + 1, POKEMON_LIST_HEADERS.index("Pokemon 2") + 1):
                choices.add(ws.cell(row=row, column=column))
    ws.add_data_validation(choices)
    retry_if_locked(lambda: wb.save(paths.POKEMON_LIST), paths.POKEMON_LIST)
    print(f"Added drop-down lists with {len(names)} Pokémon to {rel(paths.POKEMON_LIST)}")


def add_leaders(leaders):
    """Fills the Leader column of a new gym_list.xlsx: GYM_SIZE rows for each leader, in order. Only init_run
    does this: gym mode writes the teams in these rows and never adds any."""
    wb = retry_if_locked(lambda: openpyxl.load_workbook(paths.GYM_LIST), paths.GYM_LIST)
    ws = wb.worksheets[0]
    names = [leader for leader in leaders for _ in range(GYM_SIZE)]
    for row, leader in enumerate(names, _last_row(ws, GYM_LIST_HEADERS) + 1):
        ws.cell(row=row, column=GYM_LIST_HEADERS.index("Leader") + 1, value=leader).font = Font(name="Arial")
    retry_if_locked(lambda: wb.save(paths.GYM_LIST), paths.GYM_LIST)
    print(f"Added {len(leaders)} leaders to {rel(paths.GYM_LIST)} ({GYM_SIZE} rows each)")


def _leader_rows(ws, leader):
    """Row numbers of a leader in gym_list.xlsx."""
    column = GYM_LIST_HEADERS.index("Leader") + 1
    return [row for row in range(2, ws.max_row + 1)
            if str(ws.cell(row=row, column=column).value or "").strip().lower() == leader.lower()]


def check_leaders(leaders):
    """Stops if a leader doesn't have its GYM_SIZE rows in gym_list.xlsx (e.g. some were deleted by hand)."""
    ws = retry_if_locked(lambda: openpyxl.load_workbook(paths.GYM_LIST), paths.GYM_LIST).worksheets[0]
    lacking = [leader for leader in leaders if len(_leader_rows(ws, leader)) < GYM_SIZE]
    if lacking:
        sys.exit(f"{rel(paths.GYM_LIST)} doesn't have the {GYM_SIZE} rows init_run adds for: {', '.join(lacking)}.\n"
                 "Add them with the name in the Leader column, or start again with reset and init_run.")


def save_team(leader, team):
    """Writes the team in its leader's rows of gym_list.xlsx, replacing the one there: the rows left
    over are emptied."""
    wb = retry_if_locked(lambda: openpyxl.load_workbook(paths.GYM_LIST), paths.GYM_LIST)
    ws = wb.worksheets[0]
    empty = (None,) * len(POKEMON_LIST_HEADERS)
    for i, row in enumerate(_leader_rows(ws, leader)):
        for column, value in enumerate(team[i] if i < len(team) else empty, 1):
            cell = ws.cell(row=row, column=column)
            cell.value = value or None
            cell.font = Font(name="Arial")
    retry_if_locked(lambda: wb.save(paths.GYM_LIST), paths.GYM_LIST)
    print(f"Saved the team for {leader} in {rel(paths.GYM_LIST)}")


# ---------- reading ----------
def _cells(values, count):
    """A row's values as texts, always count of them."""
    cells = ["" if v is None else str(v).strip() for v in values]
    return cells + [""] * (count - len(cells))


def load_teams():
    """The teams in gym_list.xlsx: {leader in lower case: [(Pokémon 1, Nickname, Pokémon 2, Location, Leader)]}.
    Only rows with a nickname, so a leader without a team isn't there."""
    if not os.path.exists(paths.GYM_LIST):
        sys.exit(f"Can't find {rel(paths.GYM_LIST)}. init_run creates it: restore it, or start again with reset "
                 "and init_run.")
    wb = retry_if_locked(lambda: openpyxl.load_workbook(paths.GYM_LIST, read_only=True, data_only=True), paths.GYM_LIST)
    teams = {}
    for values in wb.worksheets[0].iter_rows(min_row=2, max_col=len(GYM_LIST_HEADERS), values_only=True):
        row = tuple(_cells(values, len(GYM_LIST_HEADERS)))
        if row[1]:
            teams.setdefault(row[4].lower(), []).append(row)
    wb.close()
    return teams


def next_leader(order, teams):
    """The (number, name) of the first leader without a saved team, or None if they all have one."""
    return next((leader for leader in order if leader[1].lower() not in teams), None)


def winners():
    """Every nickname in gym_list.xlsx, in order and without repeating any."""
    found = {}
    for team in load_teams().values():
        for row in team:
            found.setdefault(clean_nick(row[1]).lower(), clean_nick(row[1]))
    return list(found.values())


def load_rows(quiet=False, need_nickname=True):
    """Reads the pairs in pokemon_list.xlsx: (Pokémon 1, Nickname, Pokémon 2, Location).
    Rows without a nickname are skipped, unless need_nickname=False. "*" after a Pokémon name = shiny.
    An empty or "?" Pokémon cell is drawn as Unown "?" (blank in encounters mode).
    quiet = only return the rows: no messages, and no stop if there are none."""
    if not os.path.exists(paths.POKEMON_LIST):
        sys.exit(f'Can\'t find {rel(paths.POKEMON_LIST)}. Use init_run first.')
    wb = retry_if_locked(lambda: openpyxl.load_workbook(paths.POKEMON_LIST, read_only=True, data_only=True),
                         paths.POKEMON_LIST)
    ws = wb.worksheets[0]
    rows, pending = [], 0
    for values in ws.iter_rows(min_row=2, max_col=4, values_only=True):
        cells = _cells(values, 4)
        if not any(cells):
            continue
        if need_nickname and not cells[1]:          # e.g. a location filled in by init_run with no catch yet
            pending += 1
            continue
        rows.append(tuple(cells))
    wb.close()
    if quiet:
        return rows
    if pending:
        print(f"{pending} rows without a nickname yet (not shown)")
    if not rows:
        sys.exit(f"{rel(paths.POKEMON_LIST)} has no Pokémon rows (the first row is read as headers).")
    print(f"Read {len(rows)} rows from {rel(paths.POKEMON_LIST)}")
    return rows
