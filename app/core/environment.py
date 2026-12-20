"""The project's own Python environment, .venv: the program always runs in it, and install_dependencies installs
the packages there with uv, never in the system's Python. The command init creates it.
Standard library only: the Python that creates it may not have anything else."""
import os
import shutil
import subprocess
import sys

from .files import rel
from .settings import ROOT, VENV

_FOLDER, _EXE = ("Scripts", ".exe") if os.name == "nt" else ("bin", "")
PYTHON = os.path.join(VENV, _FOLDER, "python" + _EXE)
OWN_UV = os.path.join(VENV, _FOLDER, "uv" + _EXE)         # used if uv isn't installed in the system
UV_SETTINGS = {"UV_PROJECT_ENVIRONMENT": VENV, "UV_PYTHON_DOWNLOADS": "never",
               "UV_LINK_MODE": "copy"}                    # without a warning if its cache is on another disk


def inside():
    """Whether this is already the Python of .venv."""
    return os.path.normcase(os.path.realpath(sys.prefix)) == os.path.normcase(os.path.realpath(VENV))


def _works():
    """False if .venv isn't there or can't be used, e.g. because the Python it was made with was removed."""
    try:
        return subprocess.run([PYTHON, "-c", ""], stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    except OSError:
        return False


def ready(packages):
    """Whether init was already done: .venv works and has these packages (package -> module)."""
    code = "import sys, importlib.util as u; sys.exit(any(u.find_spec(m) is None for m in sys.argv[1:]))"
    return _works() and subprocess.run([PYTHON, "-c", code, *packages.values()]).returncode == 0


def check():
    """Stops with a warning if .venv can't be used. Only the command init creates it."""
    if not _works():
        sys.exit("WARNING: the program isn't ready to be used yet.\nUse the command init first, then try again. "
                 "Nothing was changed.")


def create():
    """Creates .venv, unless it's already there and works. Stops if it can't."""
    if _works():
        print(f"\nPython environment ({rel(VENV)}): ready")
        return
    print(f"\nCreating the Python environment in {rel(VENV)}...", flush=True)
    system_uv = shutil.which("uv")
    command = [system_uv, "venv", "--quiet", "--clear", "--python", sys.executable, VENV] if system_uv else \
        [sys.executable, "-m", "venv", "--clear", VENV]
    if subprocess.run(command).returncode or not _works():
        shutil.rmtree(VENV, ignore_errors=True)
        sys.exit("\nERROR: couldn't create the Python environment. Check the messages above.\n"
                 "On Ubuntu and Debian, install what is missing with: sudo apt install python3-venv")
    print("Created.", flush=True)


def _uv():
    """The uv to use: the system's or, without one, a copy in .venv, installed the first time. None if it can't be."""
    found = shutil.which("uv") or (OWN_UV if os.path.exists(OWN_UV) else None)
    if not found:
        print("\nInstalling uv, which manages the packages...\n", flush=True)
        subprocess.run([PYTHON, "-m", "pip", "install", "--quiet", "--disable-pip-version-check", "uv"])
        found = OWN_UV if os.path.exists(OWN_UV) else None
    return found


def sync(*groups):
    """Installs in .venv the project itself (linked, for the names of its scripts), the required packages and those of the groups of pyproject.toml, with the versions in
    uv.lock. The ones of other groups are kept if they were there. Returns whether it worked."""
    uv = _uv()
    if not uv:
        return False
    command = [uv, "sync", "--frozen", "--inexact"] + [option for g in groups for option in ("--group", g)]
    return subprocess.run(command, cwd=ROOT, env={**os.environ, **UV_SETTINGS}).returncode == 0


def run_again(name):
    """Runs a mode or command with the Python of .venv and returns its exit code."""
    sys.stdout.flush()                  # or its messages could come out after the other one's
    process = subprocess.Popen([PYTHON, "-m", "app", name])
    while True:
        try:
            return process.wait()
        except KeyboardInterrupt:       # Ctrl+C also reaches the other one, which says it's cancelled
            pass
