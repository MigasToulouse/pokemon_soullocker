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
class Left(list):
    """The answers not given yet, and the questions asked."""
    def __init__(self, texts):
        super().__init__(texts)
        self.asked = []


@pytest.fixture
def answers(monkeypatch):
    """answers("yes", "", ...): what the user types in each question, in order. One question more is an error, and
    the test can check that none is left over with the list it returns, whose asked holds the questions."""
    def prepare(*texts):
        left = Left(texts)

        def answer(question=""):
            assert left, f"unexpected question: {question}"
            left.asked.append(question)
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
    """new_run(game="Emerald", romhack="", tributes="no", cap="max", overdrive="no", friend="no", until=""): makes a
    run with init_run, up to generation 1. overdrive (the soul overdrive clause) is only asked with tributes = yes (the
    tributes clause), and friend (the childhood friend clause) only with overdrive = yes. until = encounters only until
    the next gym (Enter: yes, no in a romhack)."""
    def make(game="Emerald", romhack="", tributes="no", cap="max", overdrive="no", friend="no", until=""):
        rules = (tributes,)
        if tributes == "yes":
            rules += (overdrive, friend) if overdrive == "yes" else (overdrive,)
        rules += (until,)
        left = answers(game, romhack, "1", cap, *rules, "boy", "Ana", "girl", "Beto")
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


PAIRS = [("Onix", "Onyx", "Machop"), ("Pidgey*", "Bird", "Abra"), ("Gastly", "Boo+", "Ditto"), ("", "MISSED", ""),
         ("Psyduck", "Vee", "")]


def fill(pairs=PAIRS):
    """Writes the pairs in the first rows of pokemon_list.xlsx, as the user would in Excel."""
    import openpyxl
    wb = openpyxl.load_workbook(paths.POKEMON_LIST)
    ws = wb.worksheets[0]
    for row, pair in enumerate(pairs, 2):
        for column, value in enumerate(pair, 1):
            ws.cell(row=row, column=column).value = value or None
    wb.save(paths.POKEMON_LIST)


def nuzlocke_files():
    """The files of the Nuzlocke Tracker that downloads/static_data.py reads, made in their format from the data that
    comes with the program: ({league file: text}, {route file: text}). Games that share a file share its text."""
    from app.run.run_config import elite_four_name
    with open(settings.LEADERS_LEVELS, encoding="utf-8") as f:
        levels = json.load(f)
    with open(settings.LOCATION_ENCOUNTERS, encoding="utf-8") as f:
        locations = json.load(f)
    leagues, routes = {}, {}

    def battle(lines, battle_id, trainer, level):
        lines += [f"--{battle_id}|{trainer}|", f"onix|{level['min']}|1|Rock Throw", f"geodude|{level['max']}|0|"]

    for key, game in settings.GAMES.items():
        lines = leagues.setdefault(game["league_file"], ["# battles of the gyms and the league"])
        for number, gym in enumerate(game["gyms"], 1):
            battle(lines, number, gym["name"], levels[key][gym["name"]])
        elite = levels[key][elite_four_name(key)]
        for number, member in enumerate(game["elite_four"], 1):
            battle(lines, f"e{number}", member, elite)
        battle(lines, "c", game["champion"], elite)
        routes.setdefault(game["route_file"], ["# where Pokémon are found", "--1|Youngster Joey|"]).extend(
            f"{name}|onix,geodude" for name in locations[key])
    return ({name: "\n".join(lines) for name, lines in leagues.items()},
            {name: "\n".join(lines) for name, lines in routes.items()})


def files_in(folder):
    return {os.path.relpath(os.path.join(path, name), folder).replace(os.sep, "/")
            for path, _, names in os.walk(folder) for name in names}


# ---------- the git hook ----------
PRE_COMMIT_HOOK = ("#!/usr/bin/env bash\n# File generated by pre-commit: https://pre-commit.com\n"
                   "# ID: 138fd403232d2ddd5efb44317e38bf03\n")         # how the ones pre-commit writes begin


def write_hook(content=PRE_COMMIT_HOOK):
    """Puts a hook in .git/hooks/pre-commit of the project: text or bytes."""
    os.makedirs(os.path.dirname(settings.GIT_HOOK), exist_ok=True)
    with open(settings.GIT_HOOK, "wb") as f:
        f.write(content.encode() if isinstance(content, str) else content)


@pytest.fixture
def git_copy():
    """The project as cloned with git: its .git folder and .pre-commit-config.yaml, without a hook."""
    os.makedirs(os.path.join(settings.GIT_FOLDER, "hooks"))
    with open(settings.HOOK_CONFIG, "w", encoding="utf-8") as f:
        f.write("repos: []\n")


# ---------- a pretend computer, for the code that starts other programs ----------
class Process:
    """A program started with Popen: the program in .venv, running a mode or command."""
    def __init__(self, code, interrupted):
        self.code, self.interrupted = code, interrupted

    def wait(self):
        if self.interrupted:            # the player presses Ctrl+C once while it runs
            self.interrupted = False
            raise KeyboardInterrupt
        return self.code


class Computer:
    """Python, uv (also running pre-commit), pip, PowerShell and MkDocs answer as the real ones do, from what this
    computer has, and change it as they would. A test says first what the computer has. started = every command, in
    order."""
    SCOPES = ("MachinePolicy", "UserPolicy", "CurrentUser", "LocalMachine")

    def __init__(self, folder):
        from app.core import environment
        self.env, self.folder = environment, folder
        self.uv = "accepted"            # the system's uv: "accepted", "other version" (required-version) or None
        self.uv_path = os.path.join(folder, "uv.exe")
        self.own_uv = None              # version of the copy of uv in .venv
        self.makes_venvs = True         # False: a Python without venv, as Ubuntu without python3-venv
        self.online = True              # uv and pip can download
        self.pip = False                # .venv has pip (uv makes it without)
        self.packages = set()           # installed in .venv
        self.unusable = set()           # installed, but they can't be imported (an interrupted installation)
        self.powershells = {}           # name: {scope: policy, "profile": path}
        self.locked = set()             # PowerShells where Windows doesn't let the user change the policy
        self.mkdocs_works = True
        self.hook_fails = None          # (exit code, stdout, stderr) of a pre-commit install that fails
        self.program = 0                # exit code of the program started in .venv
        self.interrupted = False        # Ctrl+C while it runs
        self.started = []

    # what the computer has
    def make_venv(self, packages=()):
        os.makedirs(os.path.dirname(self.env.PYTHON), exist_ok=True)
        open(self.env.PYTHON, "w").close()
        self.packages |= set(packages)

    def add_powershell(self, name, policy="Undefined", forced="Undefined"):
        """policy = the user's own (CurrentUser). forced = set by a company (MachinePolicy)."""
        self.powershells[name] = {"MachinePolicy": forced, "UserPolicy": "Undefined", "CurrentUser": policy,
                                  "LocalMachine": "Undefined",
                                  "profile": os.path.join(self.folder, name, "profile.ps1")}

    def installed(self, package, module):
        return package in self.packages - self.unusable

    def which(self, name, *args, **kwargs):
        if name == "uv":
            return self.uv_path if self.uv else None
        return name if name in self.powershells else None

    # the programs
    def run(self, command, **options):
        command = [str(part) for part in command]
        self.started.append(command)
        program, args = command[0], command[1:]
        if program == self.env.PYTHON:
            return self._python(args)
        if program in (self.uv_path, self.env.OWN_UV):
            return self._uv(program, args, options)
        if program == sys.executable and args[:2] == ["-m", "venv"]:
            return self._new_venv()
        if program == sys.executable and args[:2] == ["-m", "mkdocs"]:
            return self._mkdocs(options)
        if program in self.powershells:
            return self._powershell(program, args[-1])
        raise FileNotFoundError(2, "The system cannot find the file specified", program)

    def popen(self, command, **options):
        self.started.append([str(part) for part in command])
        if not os.path.exists(command[0]):
            raise FileNotFoundError(2, "The system cannot find the file specified", command[0])
        return Process(self.program, self.interrupted)

    @staticmethod
    def _done(command, code=0, out=""):
        return subprocess.CompletedProcess(command, code, out, "")

    def _python(self, args):
        if not os.path.exists(self.env.PYTHON):           # .venv isn't there, or its Python was removed
            raise FileNotFoundError(2, "The system cannot find the file specified", self.env.PYTHON)
        if args == ["-c", ""]:
            return self._done(args)
        if args[0] == "-c":                                 # whether the required packages are there
            return self._done(args, 0 if all(self.installed(p, m) for p, m in settings.REQUIRED_DEPENDENCIES.items())
                              else 1)
        if args[:3] == ["-m", "pip", "--version"]:
            return self._done(args, 0 if self.pip else 1)
        if args == ["-m", "ensurepip"]:
            self.pip = True
            return self._done(args)
        if args[:3] == ["-m", "pip", "install"] and self.pip and self.online:
            open(self.env.OWN_UV, "w").close()
            self.own_uv = args[-1].split("==")[1]
            return self._done(args)
        return self._done(args, 1)

    def _uv(self, program, args, options):
        if program == self.env.OWN_UV and not os.path.exists(program):
            raise FileNotFoundError(2, "The system cannot find the file specified", program)
        if args == ["--version"]:
            return self._done(args, out=f"uv {self.own_uv} (0f1e2d3 2026-01-01)\n")
        if args == ["cache", "dir"]:                       # fails if required-version doesn't accept it
            return self._done(args, 0 if program == self.env.OWN_UV or self.uv == "accepted" else 2)
        if args[0] == "venv":
            return self._new_venv()
        if args[0] == "sync":
            assert options["env"]["UV_PROJECT_ENVIRONMENT"] == self.env.VENV, "uv would install outside .venv"
            if not self.online:
                return self._done(args, 1)
            groups = {"optional": settings.OPTIONAL_DEPENDENCIES, "docs": settings.DOCS_DEPENDENCIES}
            self.packages |= set(settings.REQUIRED_DEPENDENCIES)
            self.packages |= {p for i, a in enumerate(args) if a == "--group" for p in groups[args[i + 1]]}
            return self._done(args)
        if args == ["tool", "run", "pre-commit", "install"]:
            return self._pre_commit_install(options["cwd"])
        return self._done(args, 2)

    def _pre_commit_install(self, cwd):
        assert cwd == settings.ROOT, "pre-commit would install the hook in another folder"
        if self.hook_fails:
            return subprocess.CompletedProcess([], *self.hook_fails)
        if not self.online:
            return subprocess.CompletedProcess([], 2, "", "error: Request failed after 3 retries\n"
                                                          "  Caused by: dns error\n")
        if os.path.isdir(settings.GIT_FOLDER):          # in a worktree it's a file and the hooks are elsewhere
            write_hook()
        return self._done([], out="pre-commit installed at .git/hooks/pre-commit\n")

    def _new_venv(self):
        if not self.makes_venvs:
            os.makedirs(self.env.VENV, exist_ok=True)       # it's left half made
            return self._done([], 1)
        self.make_venv()
        return self._done([])

    def _mkdocs(self, options):
        if "mkdocs" not in self.packages or not self.mkdocs_works:
            return self._done([], 1)
        assert options["env"].get("NO_MKDOCS_2_WARNING") == "1"
        os.makedirs(os.path.join(options["cwd"], "site"), exist_ok=True)
        open(os.path.join(options["cwd"], "site", "index.html"), "w").close()
        return self._done([])

    def _powershell(self, name, command):
        shell = self.powershells[name]
        if "Set-ExecutionPolicy RemoteSigned -Scope CurrentUser" in command:
            if name not in self.locked:
                shell["CurrentUser"] = "RemoteSigned"
            return self._done([])
        if "Get-ExecutionPolicy" in command:
            effective = next((shell[s] for s in self.SCOPES if shell[s] != "Undefined"), "Restricted")
            return self._done([], out="\n".join([effective] + [shell[s] for s in self.SCOPES]) + "\n")
        if "$PROFILE.CurrentUserAllHosts" in command:
            return self._done([], out=shell["profile"] + "\n")
        return self._done([], 1)


@pytest.fixture
def computer(monkeypatch, tmp_path):
    """A pretend computer (Computer) for the code that starts other programs. Without .venv to begin with."""
    from app.core import dependencies
    pretend = Computer(str(tmp_path))
    monkeypatch.setattr(subprocess, "run", pretend.run)
    monkeypatch.setattr(subprocess, "Popen", pretend.popen)
    monkeypatch.setattr(shutil, "which", pretend.which)
    monkeypatch.setattr(dependencies, "_installed", pretend.installed)
    return pretend


# ---------- reports ----------
@pytest.hookimpl(optionalhook=True)
def pytest_html_report_title(report):
    """The title of the report of pytest-html: the type of test that run_tests.py is running."""
    report.title = f"Pokémon Soullocker: {os.environ.get('SOULLOCKER_TEST_TYPE', 'tests')}"


def case_of(item):
    """The case a test checks: the first paragraph of its docstring, in one line."""
    doc = getattr(item, "function", None).__doc__ if hasattr(item, "function") else None
    return " ".join((doc or "").strip().split("\n\n")[0].split())


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Gives every result its case, for the Case column of the report."""
    outcome = yield
    outcome.get_result().case = case_of(item)


@pytest.hookimpl(optionalhook=True)
def pytest_html_results_table_header(cells):
    cells.insert(2, "<th>Case</th>")


@pytest.hookimpl(optionalhook=True)
def pytest_html_results_table_row(report, cells):
    import html
    cells.insert(2, f"<td>{html.escape(getattr(report, 'case', ''))}</td>")
