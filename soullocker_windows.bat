@echo off
rem Pokemon Soullocker - Copyright (C) 2026 Juan Francisco Mateo
rem Licensed under the GNU General Public License, version 3. See LICENSE.
rem
rem Windows launcher: gets the program ready the first time (init) and sets up the run if there is none (init_run).
rem Double-click it, or run it from a terminal with a mode or command: .\soullocker_windows box
setlocal
title Pokemon Soullocker
cd /d "%~dp0"

rem they're run, not just looked for: without Python, "python" may be a shortcut to the Microsoft Store
set "PY="
python --version >nul 2>&1 && set "PY=python"
if not defined PY py -3 --version >nul 2>&1 && set "PY=py -3"
if not defined PY (
    echo Python isn't installed, or Windows can't find it.
    echo Download it from https://www.python.org/downloads/ and tick "Add python.exe to PATH" when you install it.
    echo.
    pause
    exit /b 1
)

%PY% -m app --launcher %*
