"""The Excel lists in run_data: pokemon_list.xlsx (Pokemon 1 | Nickname | Pokemon 2 | Location)
and gym_list.xlsx (the same columns + Leader and Banned, with GYM_SIZE rows for each leader).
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
from ..core.pairs import DEAD_MARK, MISSED, UNKNOWN, Row, clean_nick
from ..core.settings import GYM_LIST_HEADERS, GYM_SIZE, POKEMON_LIST_HEADERS
from . import run_config
from .run_config import Config, Leader

COLUMN_WIDTHS = {"Location": 18, "Leader": 18}
# the Banned column of gym_list.xlsx, written by gym_finish: what happened to each pair of the team. Empty = the gym
# isn't finished. Only chosen and random ones are tributes (tributes clause): banned from every later gym
BANNED = {"dead": "Dead", "chosen": "Chosen", "random": "Random", "joker": "Joker", "no": "No"}
CHOICES_SHEET = "Pokemon"         # hidden sheet of pokemon_list.xlsx with the names of the drop-down lists
CHOICES_NAME = "PokemonNames"     # defined name of its cells: Excel keeps it when saving, openpyxl can read it
HINTS = [                    # written to the right of the columns of a new list, one per row
    "How to fill in this list:",
    "Onix* = shiny Pokémon (* after its name)",
    "Pikachu-f / Pikachu-m = female / male (-f or -m after its name), Pikachu-f* if shiny too",
    "Meowth-g = regional form (-a Alola, -g Galar, -h Hisui, -p Paldea), Meowth-g* if shiny too",
    f"Kaladink{DEAD_MARK} = dead pair ({DEAD_MARK} after the nickname)",
    f"{MISSED} as the nickname, in capitals = missed encounter",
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
    over are emptied, and so is the Banned column, as the gym isn't finished yet."""
    wb = _open(paths.GYM_LIST)
    ws = wb.worksheets[0]
    empty = (None,) * len(POKEMON_LIST_HEADERS)
    banned = GYM_LIST_HEADERS.index("Banned") + 1
    for i, row in enumerate(_leader_rows(ws, leader)):
        for column, value in enumerate(team[i] if i < len(team) else empty, 1):
            _text(ws, row, column, value).font = Font(name="Arial")
        ws.cell(row=row, column=banned).value = None
    retry_if_locked(lambda: wb.save(paths.GYM_LIST), paths.GYM_LIST)
    print(f"Saved the team for {leader} in {rel(paths.GYM_LIST)}")


def save_results(leader: str, results: dict[str, str]) -> None:
    """Writes in the Banned column of the leader's team what happened to each pair (BANNED values), by nickname in
    lower case: the gym is finished. The header is added if the list was made before the column existed."""
    wb = _open(paths.GYM_LIST)
    ws = wb.worksheets[0]
    banned = GYM_LIST_HEADERS.index("Banned") + 1
    _header(ws, banned, "Banned")
    nick = GYM_LIST_HEADERS.index("Nickname") + 1
    for row in _leader_rows(ws, leader):
        result = results.get(clean_nick(str(ws.cell(row=row, column=nick).value or "")).lower())
        if result:
            _text(ws, row, banned, result).font = Font(name="Arial")
    retry_if_locked(lambda: wb.save(paths.GYM_LIST), paths.GYM_LIST)
    print(f"Saved the result of {leader} in {rel(paths.GYM_LIST)}")


def mark_dead(nicknames: list[str]) -> None:
    """Adds the dead mark to these nicknames in pokemon_list.xlsx: the first row of each that isn't dead yet."""
    wb = _open(paths.POKEMON_LIST)
    ws = wb.worksheets[0]
    left = {nick.lower() for nick in nicknames}
    for row in range(2, _last_row(ws, POKEMON_LIST_HEADERS) + 1):
        cell = ws.cell(row=row, column=POKEMON_LIST_HEADERS.index("Nickname") + 1)
        text = str(cell.value or "").strip()
        if text.lower() in left:
            left.discard(text.lower())
            _text(ws, row, cell.column, text + DEAD_MARK)
    retry_if_locked(lambda: wb.save(paths.POKEMON_LIST), paths.POKEMON_LIST)
    print(f"Marked as dead in {rel(paths.POKEMON_LIST)}:", ", ".join(nicknames))


# ---------- reading ----------
def _cells(values: Iterable[object], count: int) -> list[str]:
    """A row's values as texts, always count of them. A formula is its text, never its result."""
    cells = ["" if v is None else str(v).strip() for v in values]
    return cells + [""] * (count - len(cells))


def load_teams() -> dict[str, list[Row]]:
    """The teams in gym_list.xlsx: {leader in lower case: [(Pokémon 1, Nickname, Pokémon 2, Location, Leader,
    Banned)]}.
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


def finished(team: list[Row]) -> bool:
    """Whether gym_finish has been run for this team: every pair has its result in the Banned column."""
    return bool(team) and all(row[5] for row in team)


def next_leader(order: list[Leader], teams: dict[str, list[Row]]) -> Leader | None:
    """The (number, name) of the first leader whose gym isn't finished (no team, or started only), or None if they
    all are."""
    return next((leader for leader in order if not finished(teams.get(leader[1].lower(), []))), None)


def started_leader(order: list[Leader], teams: dict[str, list[Row]]) -> Leader | None:
    """The (number, name) of the leader whose gym was started (its team is saved) and not finished, or None."""
    return next((leader for leader in order if teams.get(leader[1].lower()) and
                 not finished(teams[leader[1].lower()])), None)


def sync_started(config: Config) -> str | None:
    """The leader whose gym is started, from gym_list.xlsx, kept as progress.started for the menu, which can't read
    the list. None if there isn't one, or no gym_list.xlsx."""
    started = None
    if os.path.exists(paths.GYM_LIST):
        leader = started_leader(run_config.leader_order(config), load_teams())
        started = leader[1] if leader else None
    if config["progress"].get("started") != started:
        config["progress"]["started"] = started
        run_config.save(config)
    return started


def remind_started(config: Config) -> None:
    """Reminds the players to use gym_finish, if a gym is started."""
    started = sync_started(config)
    if started:
        print(run_config.GYM_STARTED.format(started) + "\n")


def leader_cap(config: Config) -> tuple[int | None, str]:
    """(level, why): the next leader's highest level, or the lowest if upper_cap is false. (None, "") if there's no
    leader left or its level isn't known. In a romhack it says that the level is the base game's."""
    cap, name = ("max", "highest") if config["rules"].get("upper_cap", True) else ("min", "lowest")
    if os.path.exists(paths.GYM_LIST):
        following = next_leader(run_config.leader_order(config), load_teams())
        level = next((leader.get("levels", {}).get(cap) for leader in config["leaders"]
                      if following and leader["name"] == following[1]), None)
        if run_config.valid_level(level):
            if config.get("romhack_name"):
                name += " base game"
            return level, f"{following[1]}'s {name} lvl"
    return None, ""


def tributes(teams: dict[str, list[Row]]) -> dict[str, str]:
    """{nickname in lower case: leader} of the pairs banned in gym_list.xlsx (chosen or drawn), in order: the
    tributes of the tributes clause. The dead ones aren't there: they're dead anyway."""
    return {clean_nick(row[1]).lower(): row[4] for team in teams.values() for row in team
            if row[5] in (BANNED["chosen"], BANNED["random"])}


def tribute_names(teams: dict[str, list[Row]]) -> list[str]:
    """The nicknames of tributes(teams), as they're written, in order and without repeating any."""
    found = {}
    for team in teams.values():
        for row in team:
            if row[5] in (BANNED["chosen"], BANNED["random"]):
                found.setdefault(clean_nick(row[1]).lower(), clean_nick(row[1]))
    return list(found.values())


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
