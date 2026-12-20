#!/usr/bin/env python3
# Pokémon Soullocker - Copyright (C) 2026 Juan Francisco Mateo
# Licensed under the GNU General Public License, version 3. See LICENSE.
"""Launcher: runs the Soullocke program (the app/ package next to this file).

    python soullocke.py            -> asks which mode to use
    python soullocke.py init       -> sets up a new run
    python soullocke.py box        -> box image
    python soullocke.py gym        -> gym image
    python soullocke.py encounters -> image of the encounters left
    python soullocke.py reset      -> removes the current run (with an optional backup)
    python soullocke.py install_dependencies -> installs the Python packages it needs
    python soullocke.py regen_docsite        -> makes the website of the documentation again

It can also be double-clicked: with no mode given it asks for one and keeps the window
open at the end, so the messages can be read."""
import os
import sys

if sys.version_info < (3, 8):
    sys.exit("Python 3.8 or newer is needed. Download it from https://www.python.org/downloads/")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))     # works from any folder

from app.cli import main  # noqa: E402

if __name__ == "__main__":
    interactive = len(sys.argv) == 1
    code = 0
    try:
        main()
    except SystemExit as e:              # the program stopped on purpose (message already given)
        if e.code not in (None, 0):
            print(e.code if isinstance(e.code, str) else "")
            code = 1
    except (KeyboardInterrupt, EOFError):  # Ctrl+C, or the input ended in the middle of a question
        print("\nCancelled.")
        code = 1
    except Exception:                    # unexpected error: show it instead of closing the window
        import traceback
        traceback.print_exc()
        code = 1
    if interactive:
        try:
            input("\nPress Enter to close...")
        except EOFError:
            pass
    sys.exit(code)
