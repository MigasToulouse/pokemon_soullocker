"""Activates .venv by itself in the terminals opened in the project folder, so the modes work with just their name.
It adds a few lines to the end of the settings file of the user's shell: PowerShell on Windows, and bash or zsh on
Linux and macOS. It's outside the project, so init asks first. Standard library only."""
from __future__ import annotations

import codecs
import os
import shlex
import shutil
import subprocess
import sys

from .prompts import ask_yes_no
from .settings import ROOT, VENV

NOTE = "# Pokemon Soullocker: activates .venv in the terminals opened in its folder. Delete these lines to stop it."


def _powershell_lines() -> str:
    folder, script = (path.replace("'", "''") for path in (os.path.join(ROOT, ""),
                                                           os.path.join(VENV, "Scripts", "activate.ps1")))
    return (f"if (\"$PWD\\\".StartsWith('{folder}', 'OrdinalIgnoreCase') -and (Test-Path -LiteralPath '{script}')) "
            f"{{ . '{script}' }}")


def _sh_lines() -> str:
    folder, script = shlex.quote(os.path.join(ROOT, "")), shlex.quote(os.path.join(VENV, "bin", "activate"))
    return f'case "$PWD/" in {folder}*) if [ -f {script} ]; then . {script}; fi ;; esac'


def _powershell(name: str, command: str) -> list[str]:
    """The lines a command writes in that PowerShell."""
    # these two would give the settings of the terminal that started the program, not the user's
    env = {k: v for k, v in os.environ.items() if k.upper() not in ("PSMODULEPATH", "PSEXECUTIONPOLICYPREFERENCE")}
    command = "[Console]::OutputEncoding = [Text.Encoding]::UTF8; " + command
    result = subprocess.run([name, "-NoProfile", "-Command", command], stdin=subprocess.DEVNULL,
                            capture_output=True, encoding="utf-8", errors="replace", env=env)
    return [line.strip() for line in result.stdout.splitlines()]


def _policy(name: str) -> str:
    """Whether that PowerShell allows scripts: "allowed", "default" if it doesn't because nobody has changed the
    setting Windows comes with, or "blocked" if somebody did it on purpose (the user or a company)."""
    policy, *forced = (_powershell(name, "(Get-ExecutionPolicy).ToString(); foreach ($s in 'MachinePolicy', "
                                         "'UserPolicy', 'CurrentUser', 'LocalMachine') "
                                         "{ (Get-ExecutionPolicy -Scope $s).ToString() }") + [""])[:5]
    if policy in ("RemoteSigned", "Unrestricted", "Bypass"):
        return "allowed"
    return "default" if policy == "Restricted" and forced == ["Undefined"] * 4 else "blocked"


def _allow_scripts(name: str) -> bool:
    """Allows scripts in that PowerShell, only for this user. Returns whether it worked."""
    _powershell(name, "Set-ExecutionPolicy RemoteSigned -Scope CurrentUser -Force")
    return _policy(name) == "allowed"


def _ask_allow_scripts(names: list[str]) -> list[str]:
    """Asks whether to allow scripts in these PowerShells. Returns the ones where they're allowed now."""
    print("\nOptional: start the modes with just their name, such as box, in the terminals opened in this folder.\n"
          "Windows doesn't let PowerShell run scripts by default, and this needs one. They can be allowed for your\n"
          "user only (RemoteSigned: those made on this computer, and the downloaded ones only if they're signed).\n"
          "It's a security setting of Windows. Without it everything else works, from the menu.")
    if not ask_yes_no("Allow them? (yes / no, Enter = no): ", default=False):
        return []
    allowed = [name for name in names if _allow_scripts(name)]
    if len(allowed) < len(names):
        print("\nWindows didn't allow the change. Use the menu instead.")
    return allowed


def _powershells() -> list[tuple[str, str]]:
    """The settings file of each PowerShell there is (Windows comes with one, and version 7 is another program).
    Only of those that allow scripts: in the others the file would give an error in every terminal."""
    encodings = {"pwsh": "utf-8", "powershell": "mbcs"}
    policies = {name: _policy(name) for name in encodings if shutil.which(name)}
    names = [name for name, policy in policies.items() if policy == "allowed"]
    default = [name for name, policy in policies.items() if policy == "default"]
    if default:
        names += _ask_allow_scripts(default)
    found = [(next(iter(_powershell(name, "$PROFILE.CurrentUserAllHosts")), ""), encodings[name]) for name in names]
    return [(path, encoding) for path, encoding in found if path]


def _files() -> list[tuple[str, str]]:
    """The settings files to change, as (path, encoding if the file doesn't say it)."""
    if os.name == "nt":
        return _powershells()
    shell = os.path.basename(os.environ.get("SHELL", ""))
    names = {"zsh": ".zshrc", "bash": ".bash_profile" if sys.platform == "darwin" else ".bashrc"}
    return [(os.path.join(os.path.expanduser("~"), names[shell]), "utf-8")] if shell in names else []


def _read(path: str) -> bytes:
    try:
        with open(path, "rb") as f:
            return f.read()
    except FileNotFoundError:
        return b""


def _encoded(text: str, content: bytes, encoding: str) -> bytes:
    """The text in the encoding of the file, whose content is given."""
    if content.startswith(codecs.BOM_UTF16_LE):
        encoding = "utf-16-le"
    elif content.startswith(codecs.BOM_UTF8):
        encoding = "utf-8"
    return text.encode(encoding)


def offer() -> None:
    """Asks whether to do it, unless it's already done or can't be."""
    lines = _powershell_lines() if os.name == "nt" else _sh_lines()
    files = _files()
    if not files:
        return
    pending = []
    for path, encoding in files:
        content = _read(path)
        if _encoded(lines, content, encoding) not in content:
            pending.append((path, encoding, content))
    if not pending:
        print("\nTerminals opened in this folder: ready, the modes work with just their name")
        return
    print("\nOptional: in the terminals opened in this folder, start the modes with just their name, such as box.\n"
          "It adds two lines to the settings of your terminal, outside the project:")
    for path, _, _ in pending:
        print(f"    {path}")
    if not ask_yes_no("Add them? (yes / no, Enter = no): ", default=False):
        return
    for path, encoding, content in pending:
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "ab") as f:         # only adds at the end: what was there isn't touched
                if not content and os.name == "nt":
                    f.write(codecs.BOM_UTF8)    # so both PowerShells read any letter in the path
                    content = codecs.BOM_UTF8
                f.write(_encoded(f"\n{NOTE}\n{lines}\n", content, encoding))
        except (OSError, UnicodeEncodeError) as e:
            print(f"\nCouldn't change {path} ({e}). Everything else works without it.")
            return
    print("\nAdded. It works in the terminals you open from now on.")
