"""What every type of test shares. The program keeps its files next to its own folder, so the tests use a copy of app/
in a temporary folder: the real runs, sprites and settings are never touched. Internet, other programs and questions
nobody answers are blocked, and `watch` records every file the program changes."""
import atexit
import builtins
import importlib
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile

import pytest
from PIL import Image, ImageDraw

sys.dont_write_bytecode = True          # the files Python writes by itself would look like the program's
TESTING = os.path.dirname(os.path.abspath(__file__))
PROJECT = os.path.dirname(os.path.dirname(TESTING))
COPY = os.path.join(os.path.realpath(tempfile.mkdtemp(prefix="soullocker_tests_")), "project")
atexit.register(shutil.rmtree, os.path.dirname(COPY), ignore_errors=True)
shutil.copytree(os.path.join(PROJECT, "app"), os.path.join(COPY, "app"),           # without the tests themselves
                ignore=lambda folder, names: [n for n in names if n == "__pycache__" or
                                              os.path.join(folder, n) == TESTING])
sys.path.insert(0, COPY)

settings = importlib.import_module("app.core.settings")
if os.path.normcase(settings.ROOT) != os.path.normcase(COPY):
    pytest.exit(f"The tests would use {settings.ROOT} and not the copy, so nothing was run.", returncode=1)

from app import cli, imaging  # noqa: E402
from app.core import paths, web  # noqa: E402
from app.downloads import trainers  # noqa: E402
from app.modes import init_run  # noqa: E402


# ---------- safety ----------
def _blocked(*args, **kwargs):
    raise AssertionError(f"a test tried to ask something, or to use internet or another program: {args}")


@pytest.fixture(autouse=True)
def isolated(monkeypatch):
    """Every test starts with an empty project, without internet, questions or the AI that removes backgrounds."""
    monkeypatch.setattr(socket.socket, "connect", _blocked)
    monkeypatch.setattr(subprocess, "run", _blocked)
    monkeypatch.setattr(subprocess, "Popen", _blocked)
    monkeypatch.setattr(web, "_open", _blocked)
    monkeypatch.setattr(builtins, "input", _blocked)
    monkeypatch.setattr(imaging, "remove_background_ai", lambda im: None)
    monkeypatch.setattr(trainers, "_showdown_index", None)
    monkeypatch.setattr(cli, "start_log", lambda *args: None)       # Windows can't delete it while it's open
    paths.use("")
    yield
    for name in os.listdir(COPY):
        path = os.path.join(COPY, name)
        if name != "app":
            shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)


# ---------- what the program does to the computer ----------
WRITE_FLAGS = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT | os.O_TRUNC
CHANGES = {"os.remove": 1, "os.rename": 2, "os.rmdir": 1, "os.mkdir": 1, "os.truncate": 1, "os.chmod": 1,
           "os.symlink": 2, "os.link": 2, "shutil.rmtree": 1, "shutil.copyfile": 2, "shutil.move": 2}
PROGRAMS = {"subprocess.Popen", "os.system", "os.exec", "os.spawn", "os.posix_spawn", "os.startfile", "ctypes.dlopen"}
_seen = None        # a list while watching


def _audit(event, args):
    """Python calls it for each thing a program does to the computer (PEP 578). It only takes note."""
    if _seen is None:
        return
    if event == "open":
        path, mode, flags = args
        if isinstance(path, (str, bytes, os.PathLike)) and (any(c in (mode or "") for c in "wax+")
                                                            or (mode is None and flags & WRITE_FLAGS)):
            _seen.append(("write", os.fsdecode(path)))
    elif event in CHANGES:
        _seen.extend(("write", os.fsdecode(path)) for path in args[:CHANGES[event]] if isinstance(path, (str, bytes)))
    elif event in PROGRAMS:
        _seen.append(("program", str(args[:2])))
    elif event == "socket.connect":
        _seen.append(("internet", str(args[1])))


sys.addaudithook(_audit)


@pytest.fixture
def watch():
    """with watch() as seen: what the program does inside it, as (kind, path or what) in seen. Kinds: write (also
    create, delete and rename), program and internet."""
    class Watching:
        def __enter__(self):
            global _seen
            _seen = []
            return _seen

        def __exit__(self, *errors):
            global _seen
            _seen = None

    return Watching


def library_temporary(path):
    """A temporary file that a library writes by itself in the system's temporary folder, such as openpyxl when it
    saves a list. It's deleted when it's done."""
    folder = os.path.normcase(tempfile.gettempdir())
    return os.path.normcase(path) == folder or (os.path.normcase(os.path.dirname(path)) == folder and
                                                os.path.basename(path).startswith(("openpyxl", "tmp")))


def written_outside(seen, *folders):
    """What was written outside these folders, leaving out the temporary files of the libraries."""
    return [path for kind, path in seen if kind == "write" and not library_temporary(path)
            and not any(inside(path, folder) for folder in folders)]


def inside(path, folder):
    """Whether path is folder or something in it."""
    path, folder = (os.path.normcase(os.path.realpath(os.path.join(COPY, p))) for p in (path, folder))
    try:
        return os.path.commonpath([path, folder]) == folder
    except ValueError:          # different drives
        return False


# ---------- helpers ----------
@pytest.fixture
def answers(monkeypatch):
    """answers("yes", "", ...): what the user types in each question, in order. One question more is an error, and
    the test can check that none is left over with the list it returns."""
    def prepare(*texts):
        left = list(texts)

        def answer(question=""):
            assert left, f"unexpected question: {question}"
            return left.pop(0)

        monkeypatch.setattr(builtins, "input", answer)
        return left
    return prepare


def png(size=(64, 64), mode="RGBA"):
    """The bytes of a red circle on a transparent background, like a sprite."""
    im = Image.new(mode, size, 0)
    ImageDraw.Draw(im).ellipse((size[0] // 8, size[1] // 16, size[0] * 7 // 8, size[1] * 15 // 16),
                               fill=(200, 40, 40, 255) if mode == "RGBA" else 1)
    content = io.BytesIO()
    im.save(content, "PNG")
    return content.getvalue()


class Asked(list):
    """The addresses asked for, in order. answers = {part of an address: bytes it gives, or an exception}."""
    def __init__(self):
        super().__init__()
        self.answers = {}


@pytest.fixture
def internet(monkeypatch):
    """A pretend internet with an image at every address. Returns the addresses asked for (Asked)."""
    image, asked = png(), Asked()

    def answer(url):
        asked.append(url)
        for part, given in asked.answers.items():
            if part in url:
                if isinstance(given, Exception):
                    raise given
                return io.BytesIO(given)
        if url.startswith(settings.POKEAPI_SPECIES_LIST_URL.split("?")[0]):
            total = int(url.split("=")[-1])
            species = [{"name": f"pokemon-{n}", "url": f"https://pokeapi.co/api/v2/pokemon-species/{n}/"}
                       for n in range(1, total + 1)]
            return io.BytesIO(json.dumps({"results": species}).encode())
        if url.startswith(settings.POKEAPI_POKEMON_URL.split("{")[0]):
            return io.BytesIO(b'{"id": 1}')
        if url == settings.SHOWDOWN_TRAINER_INDEX:
            return io.BytesIO(b"")
        return io.BytesIO(image)

    monkeypatch.setattr(web, "_open", answer)
    return asked


@pytest.fixture
def new_run(internet, answers):
    """new_run(game="Emerald", romhack="", banned="no", cap="max"): makes a run with init_run, up to generation 1."""
    def make(game="Emerald", romhack="", banned="no", cap="max"):
        left = answers(game, romhack, "1", banned, cap, "boy", "Ana", "girl", "Beto")
        init_run.run()
        assert not left
    return make


@pytest.fixture
def game(monkeypatch, internet):
    """game("emerald"): a run of that game, without its files."""
    def choose(key):
        from app.run import run_config
        config = {"game": key, "romhack_name": None, "rules": {}, "progress": {}, "leaders": [],
                  "players": [{"name": name, "gender": "boy", "image": "none.png"} for name in ("Ana", "Beto")]}
        monkeypatch.setattr(run_config, "load", lambda: config)
        return config
    return choose


@pytest.fixture
def draw(game, tmp_path):
    """draw(rows, ...): the image of those rows, in a run of Emerald."""
    game("emerald")

    def make(rows, **options):
        from app.rendering import render
        path = str(tmp_path / "image.png")
        render(rows, path, **options)
        with Image.open(path) as image:
            return image.convert("RGB")
    return make


PAIRS = [("Onix", "Onyx", "Zubat"), ("Pidgey*", "Bird", "Abra"), ("Gastly", "Boo+", "Ditto"), ("", "MISSED", ""),
         ("Eevee", "Vee", "")]


def fill(pairs=PAIRS):
    """Writes the pairs in the first rows of pokemon_list.xlsx, as the user would in Excel."""
    import openpyxl
    wb = openpyxl.load_workbook(paths.POKEMON_LIST)
    ws = wb.worksheets[0]
    for row, pair in enumerate(pairs, 2):
        for column, value in enumerate(pair, 1):
            ws.cell(row=row, column=column).value = value or None
    wb.save(paths.POKEMON_LIST)


def files_in(folder):
    return {os.path.relpath(os.path.join(path, name), folder).replace(os.sep, "/")
            for path, _, names in os.walk(folder) for name in names}


# ---------- reports ----------
@pytest.hookimpl(optionalhook=True)
def pytest_html_report_title(report):
    """The title of the report of pytest-html: the type of test that run_tests.py is running."""
    report.title = f"Pokémon Soullocker: {os.environ.get('SOULLOCKER_TEST_TYPE', 'tests')}"
