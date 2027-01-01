"""The project's own Python environment, .venv: the program always runs in it, and install_dependencies installs
the packages there with uv, never in the system's Python. The dev command init creates it.
Standard library only: the Python that creates it may not have anything else."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

from .files import rel
from .settings import ROOT, UV_VERSION, VENV

_FOLDER, _EXE = ("Scripts", ".exe") if os.name == "nt" else ("bin", "")
PYTHON = os.path.join(VENV, _FOLDER, "python" + _EXE)
OWN_UV = os.path.join(VENV, _FOLDER, "uv" + _EXE)         # used if the system's can't be
UV_SETTINGS = {"UV_PROJECT_ENVIRONMENT": VENV, "UV_PYTHON_DOWNLOADS": "never",
               "UV_LINK_MODE": "copy"}                    # without a warning if its cache is on another disk


def inside() -> bool:
    """Whether this is already the Python of .venv."""
    return os.path.normcase(os.path.realpath(sys.prefix)) == os.path.normcase(os.path.realpath(VENV))


def _works() -> bool:
    """False if .venv isn't there or can't be used, e.g. because the Python it was made with was removed."""
    try:
        return subprocess.run([PYTHON, "-c", ""], stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode == 0
    except OSError:
        return False


def ready() -> bool:
    """Whether init was already done: .venv works and has the required packages."""
    code = "import sys; from app.core.dependencies import ready; sys.exit(not ready())"
    return _works() and subprocess.run([PYTHON, "-c", code], cwd=ROOT).returncode == 0


def check() -> None:
    """Stops with a warning if .venv can't be used. Only the dev command init creates it."""
    if not _works():
        sys.exit("WARNING: the program isn't ready to be used yet.\nType soullocker init first, then try again. "
                 "Nothing was changed.")


def create() -> None:
    """Creates .venv, unless it's already there and works. Stops if it can't."""
    if _works():
        print(f"\nPython environment ({rel(VENV)}): ready")
        return
    print(f"\nCreating the Python environment in {rel(VENV)}...", flush=True)
    system_uv = _system_uv()
    command = [system_uv, "venv", "--quiet", "--clear", "--python", sys.executable, VENV] if system_uv else \
        [sys.executable, "-m", "venv", "--clear", VENV]
    if subprocess.run(command).returncode or not _works():
        shutil.rmtree(VENV, ignore_errors=True)
        sys.exit("\nERROR: couldn't create the Python environment. Check the messages above.\n"
                 "On Ubuntu and Debian, install what is missing with: sudo apt install python3-venv")
    print("Created.", flush=True)


def _system_uv() -> str | None:
    """The system's uv, or None without one or if its version isn't accepted (required-version in pyproject.toml)."""
    uv = shutil.which("uv")
    # "cache dir" does nothing, but it fails in this folder if the version isn't accepted
    if uv and subprocess.run([uv, "cache", "dir"], cwd=ROOT, stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL).returncode == 0:
        return uv
    return None


def find_uv() -> str | None:
    """The uv to use: the system's if its version is accepted, else the copy in .venv. None if neither works."""
    return _system_uv() or _own_uv()


def _own_uv() -> str | None:
    """The copy of uv in .venv, always UV_VERSION. It's installed the first time. None if it can't be."""
    def right() -> bool:
        return os.path.exists(OWN_UV) and \
            subprocess.run([OWN_UV, "--version"], capture_output=True, text=True).stdout.split()[1:2] == [UV_VERSION]

    if not right():
        print(f"\nInstalling uv {UV_VERSION}, which manages the packages...\n", flush=True)
        pip = [PYTHON, "-m", "pip"]
        if subprocess.run(pip + ["--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode:
            subprocess.run([PYTHON, "-m", "ensurepip"], stdout=subprocess.DEVNULL)     # uv creates .venv without pip
        subprocess.run(pip + ["install", "--quiet", "--disable-pip-version-check", f"uv=={UV_VERSION}"])
    return OWN_UV if right() else None


def sync(*groups: str) -> bool:
    """Installs in .venv the project itself (linked, for the names of its scripts), the required packages and
    those of the groups of pyproject.toml, with the versions in uv.lock. The ones of other groups are kept if they
    were there. Returns whether it worked."""
    uv = find_uv()
    if not uv:
        return False
    command = [uv, "sync", "--frozen", "--inexact"] + [option for g in groups for option in ("--group", g)]
    return subprocess.run(command, cwd=ROOT, env={**os.environ, **UV_SETTINGS}).returncode == 0


def run_again(name: str, *words: str) -> int:
    """Runs a mode or dev command with the Python of .venv and returns its exit code."""
    sys.stdout.flush()                  # or its messages could come out after the other one's
    process = subprocess.Popen([PYTHON, "-m", "app", name, *words])
    while True:
        try:
            return process.wait()
        except KeyboardInterrupt:       # Ctrl+C also reaches the other one, which says it's cancelled
            pass
