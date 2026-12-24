"""The Excel lists in run_data: pokemon_list.xlsx (Pokemon 1 | Nickname | Pokemon 2 | Location)
and gym_list.xlsx (the same columns + Leader, with GYM_SIZE rows for each leader).
First sheet, first row = headers."""
from __future__ import annotations

import os
import sys
import zipfile
from typing import Iterable

import openpyxl
from openpyxl.cell.cell import Cell
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils.exceptions import InvalidFileException
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.workbook.workbook import Workbook
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.worksheet import Worksheet

from ..core import paths
from ..core.files import rel, retry_if_locked
from ..core.pairs import (
    DEAD_MARK,
    MISSED,
    OVERDRIVE_MARK,
    SHINY_MARK,
    STATIC_MARK,
    TRIBUTE_MARK,
    UNKNOWN,
    Row,
    clean_nick,
    is_dead,
    is_tribute,
)
from ..core.settings import GYM_LIST_HEADERS, GYM_SIZE, POKEMON_LIST_HEADERS
from . import run_config
from .run_config import Config, Leader

COLUMN_WIDTHS = {"Location": 18, "Leader": 18}
CHOICES_SHEET = "Pokemon"         # hidden sheet of pokemon_list.xlsx with the names of the drop-down lists
CHOICES_NAME = "PokemonNames"     # defined name of its cells: Excel keeps it when saving, openpyxl can read it
HINTS = [                    # written to the right of the columns of a new list, one per row
    "How to fill in this list:",
    "Onix* = shiny Pokémon (* after its name)",
    "Pikachu-f / Pikachu-m = female / male (-f or -m after its name), Pikachu-f* if shiny too. Only for Pokémon "
    "whose female and male look different: with the others it changes nothing. Box asks if it's missing",
    "Meowth-g = regional form (-a Alola, -g Galar, -h Hisui, -p Paldea), Meowth-g* if shiny too. Box asks if it's "
    "missing, in the games that have them",
    f"Kaladink{DEAD_MARK} = dead pair ({DEAD_MARK} after the nickname)",
    f"Kaladink{TRIBUTE_MARK} = tributed pair ({TRIBUTE_MARK} after the nickname, by gym_finish), "
    f"Kaladink{TRIBUTE_MARK}{DEAD_MARK} if it dies later",
    f"Kaladink{OVERDRIVE_MARK} = soul overdrive pair, never tributed ({OVERDRIVE_MARK} after the nickname, by the "
    f"program or by hand; only removed by hand), Kaladink{OVERDRIVE_MARK}{DEAD_MARK} if it dies",
    f"{MISSED} as the nickname, in capitals = missed encounter",
    f"Kaladink{STATIC_MARK} = static encounter, in a row you add ({STATIC_MARK} after the nickname): not an encounter "
    "left, drawn at the end of box",
    f"Kaladink{SHINY_MARK} = a shiny kept apart ({SHINY_MARK} after the nickname; one Pokémon is enough): only drawn "
    "in box, last and always shiny, until you remove it to replace a living pair",
    f"{UNKNOWN} or an empty Pokémon cell = Pokémon not known yet",
    "No nickname = the row is only drawn in encounters mode",
]


def _open(path: str, read_only: bool = False) -> Workbook:
    """The list. Stops, saying what to do, if it isn't an Excel file any more (damaged, or another file saved with
    its name)."""
    try:
        return retry_if_locked(lambda: openpyxl.load_workbook(path, read_only=read_only), path)
    except (zipfile.BadZipFile, InvalidFileException, KeyError, ValueError, EOFError) as e:
        sys.exit(f"{rel(path)} can't be read: it isn't an Excel file any more ({e or type(e).__name__}). Restore it "
                 "from a copy, or save it again from Excel as an Excel workbook (.xlsx).")


# ---------- writing: always plain text ----------
def _text(ws: Worksheet, row: int, column: int, value: object) -> Cell:
    """Writes value in the cell as plain text: Excel never runs it, even if it starts with = (a formula), nor turns it
    into a number or a date. Every value the program writes goes through here, whoever typed it."""
    cell = ws.cell(row=row, column=column)
    cell.value = None if value in (None, "") else str(value)
    if cell.value is not None:
        cell.data_type = "s"
    return cell


# ---------- creating ----------
def _header(ws: Worksheet, column: int, header: str) -> None:
    cell = _text(ws, 1, column, header)
    cell.font = Font(name="Arial", bold=True, color="FFFFFF")
    cell.fill = PatternFill("solid", fgColor="225A37")
    cell.alignment = Alignment(horizontal="center")


def _create(path: str, headers: list[str]) -> None:
    wb = openpyxl.Workbook()
    ws = wb.active
    for column, header in enumerate(headers, 1):
        _header(ws, column, header)
    for cell in ws[1]:
        ws.column_dimensions[cell.column_letter].width = COLUMN_WIDTHS.get(cell.value, 16)
    ws.freeze_panes = "A2"
    hint_col = len(headers) + 2             # an empty column in between keeps them apart from the list
    for row, hint in enumerate(HINTS, 1):
        cell = _text(ws, row, hint_col, hint)
        cell.font = Font(name="Arial", bold=row == 1, italic=row > 1, color="666666")
    ws.column_dimensions[cell.column_letter].width = 58
    wb.save(path)


def create_lists() -> None:
    """Creates both lists of a new run, with headers only."""
    for path, headers in ((paths.POKEMON_LIST, POKEMON_LIST_HEADERS), (paths.GYM_LIST, GYM_LIST_HEADERS)):
        retry_if_locked(lambda path=path, headers=headers: _create(path, headers), path)
        print(f"Created {rel(path)} (headers only)")


# ---------- updating ----------
def _last_row(ws: Worksheet, headers: list[str]) -> int:
    """Last row in use. Only the list's own columns count: the hints on the right also use the first rows."""
    return max((c.row for row in ws.iter_rows(max_col=len(headers)) for c in row if c.value not in (None, "")),
               default=1)


def add_locations(path: str, names: list[str]) -> None:
    """Appends one row per location, with only the Location column filled."""
    wb = _open(path)
    ws = wb.worksheets[0]
    loc_col = POKEMON_LIST_HEADERS.index("Location") + 1
    last = _last_row(ws, POKEMON_LIST_HEADERS)
    for row, name in enumerate(names, last + 1):
        _text(ws, row, loc_col, name).font = Font(name="Arial")
    retry_if_locked(lambda: wb.save(path), path)
    print(f"Added {len(names)} locations to {rel(path)}")


def add_pokemon_choices(names: list[str]) -> None:
    """Adds a drop-down list with these Pokémon names to both Pokémon cells of every row with a location in
    pokemon_list.xlsx. Other texts are still accepted: "Onix*", "?", forms..."""
    wb = _open(paths.POKEMON_LIST)
    ws = wb.worksheets[0]
    sheet = wb.create_sheet(CHOICES_SHEET)
    for row, name in enumerate(names, 1):
        _text(sheet, row, 1, name)
    sheet.sheet_state = "hidden"            # only to keep the list tidy: Excel's Unhide shows it, and it can be changed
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


def add_leaders(leaders: list[str]) -> None:
    """Fills the Leader column of a new gym_list.xlsx: GYM_SIZE rows for each leader, in order. Only init_run
    does this: gym_start and gym_finish write the teams and results in these rows and never adds any."""
    wb = _open(paths.GYM_LIST)
    ws = wb.worksheets[0]
    names = [leader for leader in leaders for _ in range(GYM_SIZE)]
    for row, leader in enumerate(names, _last_row(ws, GYM_LIST_HEADERS) + 1):
        _text(ws, row, GYM_LIST_HEADERS.index("Leader") + 1, leader).font = Font(name="Arial")
    retry_if_locked(lambda: wb.save(paths.GYM_LIST), paths.GYM_LIST)
    print(f"Added {len(leaders)} leaders to {rel(paths.GYM_LIST)} ({GYM_SIZE} rows each)")


def _leader_rows(ws: Worksheet, leader: str) -> list[int]:
    """Row numbers of a leader in gym_list.xlsx."""
    column = GYM_LIST_HEADERS.index("Leader") + 1
    return [row for row in range(2, ws.max_row + 1)
            if str(ws.cell(row=row, column=column).value or "").strip().lower() == leader.lower()]


def check_leaders(leaders: list[str]) -> None:
    """Stops if a leader doesn't have its GYM_SIZE rows in gym_list.xlsx (e.g. some were deleted by hand)."""
    ws = _open(paths.GYM_LIST).worksheets[0]
    lacking = [leader for leader in leaders if len(_leader_rows(ws, leader)) < GYM_SIZE]
    if lacking:
        sys.exit(f"{rel(paths.GYM_LIST)} doesn't have the {GYM_SIZE} rows init_run adds for: {', '.join(lacking)}.\n"
                 "Add them with the name in the Leader column, or start again with end_run and init_run.")


def save_team(leader: str, team: list[Row]) -> None:
    """Writes the team in its leader's rows of gym_list.xlsx, replacing the one there: the rows left
    over are emptied."""
    wb = _open(paths.GYM_LIST)
    ws = wb.worksheets[0]
    empty = (None,) * len(POKEMON_LIST_HEADERS)
    for i, row in enumerate(_leader_rows(ws, leader)):
        for column, value in enumerate(team[i] if i < len(team) else empty, 1):
            _text(ws, row, column, value).font = Font(name="Arial")
    retry_if_locked(lambda: wb.save(paths.GYM_LIST), paths.GYM_LIST)
    print(f"Saved the team for {leader} in {rel(paths.GYM_LIST)}")


def mark(marks: dict[str, str]) -> None:
    """Adds marks to the end of nicknames in pokemon_list.xlsx: {nickname: DEAD_MARK, TRIBUTE_MARK or
    OVERDRIVE_MARK}. Each goes to the first row of that nickname that's neither dead nor tributed, the one that can
    fight."""
    wb = _open(paths.POKEMON_LIST)
    ws = wb.worksheets[0]
    left = {nick.lower(): added for nick, added in marks.items()}
    column = POKEMON_LIST_HEADERS.index("Nickname") + 1
    for row in range(2, _last_row(ws, POKEMON_LIST_HEADERS) + 1):
        text = str(ws.cell(row=row, column=column).value or "").strip()
        key = clean_nick(text).lower()
        if key in left and not is_dead(text) and not is_tribute(text):
            _text(ws, row, column, text + left.pop(key))
    retry_if_locked(lambda: wb.save(paths.POKEMON_LIST), paths.POKEMON_LIST)
    for added, what in ((DEAD_MARK, "dead"), (TRIBUTE_MARK, "tributed"), (OVERDRIVE_MARK, "soul overdrive")):
        nicks = [nick for nick, mark_added in marks.items() if mark_added == added]
        if nicks:
            print(f"Marked as {what} ({added}) in {rel(paths.POKEMON_LIST)}:", ", ".join(nicks))


# ---------- reading ----------
def _cells(values: Iterable[object], count: int) -> list[str]:
    """A row's values as texts, always count of them. A formula is its text, never its result."""
    cells = ["" if v is None else str(v).strip() for v in values]
    return cells + [""] * (count - len(cells))


def load_teams() -> dict[str, list[Row]]:
    """The teams in gym_list.xlsx: {leader in lower case: [(Pokémon 1, Nickname, Pokémon 2, Location, Leader)]}.
    Only rows with a nickname, so a leader without a team isn't there."""
    if not os.path.exists(paths.GYM_LIST):
        sys.exit(f"Can't find {rel(paths.GYM_LIST)}. init_run creates it: restore it, or start again with end_run "
                 "and init_run.")
    wb = _open(paths.GYM_LIST, read_only=True)
    teams = {}
    for values in wb.worksheets[0].iter_rows(min_row=2, max_col=len(GYM_LIST_HEADERS), values_only=True):
        row = tuple(_cells(values, len(GYM_LIST_HEADERS)))
        if row[1]:
            teams.setdefault(row[4].lower(), []).append(row)
    wb.close()
    return teams


def next_leader(order: list[Leader], teams: dict[str, list[Row]], started: str | None = None) -> Leader | None:
    """The (number, name) of the leader to fight now: the one whose gym is started (progress.started), or else the
    first one without a saved team. None if they all have one."""
    if started:
        return next((leader for leader in order if leader[1].lower() == started.lower()), None)
    return next((leader for leader in order if leader[1].lower() not in teams), None)


def remind_started(config: Config) -> None:
    """Reminds the players to use gym_finish, if a gym is started."""
    started = config["progress"].get("started")
    if started:
        print(run_config.GYM_STARTED.format(started) + "\n")


def leader_cap(config: Config) -> tuple[int | None, str]:
    """(level, why): the next leader's highest level, or the lowest if upper_cap is false. (None, "") if there's no
    leader left or its level isn't known. In a romhack it says that the level is the base game's."""
    cap, name = ("max", "highest") if config["rules"].get("upper_cap", True) else ("min", "lowest")
    if os.path.exists(paths.GYM_LIST):
        following = next_leader(run_config.leader_order(config), load_teams(), config["progress"].get("started"))
        level = next((leader.get("levels", {}).get(cap) for leader in config["leaders"]
                      if following and leader["name"] == following[1]), None)
        if run_config.valid_level(level):
            if config.get("romhack_name"):
                name += " base game"
            return level, f"{following[1]}'s {name} lvl"
    return None, ""


def pokemon_cells() -> list[tuple[int, Row]]:
    """[(row number in Excel, (Pokémon 1, Nickname, Pokémon 2, Location))] of the rows with a nickname."""
    if not os.path.exists(paths.POKEMON_LIST):
        sys.exit(f'Can\'t find {rel(paths.POKEMON_LIST)}. Use init_run first.')
    wb = _open(paths.POKEMON_LIST, read_only=True)
    rows = [(number, tuple(cells)) for number, values in enumerate(
                wb.worksheets[0].iter_rows(min_row=2, max_col=4, values_only=True), 2)
            for cells in [_cells(values, 4)] if cells[1]]
    wb.close()
    return rows


def set_pokemon(changes: dict[tuple[int, int], str]) -> None:
    """Writes {(row number, 0 = Pokémon 1 or 2 = Pokémon 2): name} in pokemon_list.xlsx."""
    wb = _open(paths.POKEMON_LIST)
    ws = wb.worksheets[0]
    for (row, index), name in changes.items():
        _text(ws, row, index + 1, name)
    retry_if_locked(lambda: wb.save(paths.POKEMON_LIST), paths.POKEMON_LIST)


def load_rows(quiet: bool = False, need_nickname: bool = True) -> list[Row]:
    """Reads the pairs in pokemon_list.xlsx: (Pokémon 1, Nickname, Pokémon 2, Location).
    Rows without a nickname are skipped, unless need_nickname=False. "*" after a Pokémon name = shiny.
    An empty or "?" Pokémon cell is drawn as Unown "?" (blank in encounters mode).
    quiet = only return the rows: no messages, and no stop if there are none."""
    if not os.path.exists(paths.POKEMON_LIST):
        sys.exit(f'Can\'t find {rel(paths.POKEMON_LIST)}. Use init_run first.')
    wb = _open(paths.POKEMON_LIST, read_only=True)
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
