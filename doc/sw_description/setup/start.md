# Ways to start the program

All of them do the same and can be mixed. `box` stands for any mode or dev command.

| How | Example | Needs |
|---|---|---|
| Just the name | `box` | `.venv` active, which `init` offers to do by itself. Only for modes: see [Just the name of the mode](uv.md#just-the-name-of-the-mode). |
| `soullocker` and the name | `soullocker install_dependencies` | The same, but it also works with dev commands. Without a name, it opens the menu. |
| Double-click the launcher | `soullocker_windows.bat` | Python |
| The launcher, from a terminal | `.\soullocker_windows box`, `./soullocker_linux box`, `./soullocker_macos box` | Python |
| uv | `uv run box`, or `uv run soullocker` for the menu | [uv](uv.md) and being in the project folder |
| Python | `python -m app box` | Python, `init` done before and being in the project folder |

**The launchers do more than the others.** The first time they start `init` by themselves and, if there isn't any run, `init_run`. They can be used from any folder, writing the path to the file. With a double-click they open the menu, and the window stays open at the end (*Press Enter to close...*) so the messages can be read.

**With Python,** any version from 3.8 will do: it continues with the one in `.venv`. It's useful for development.

To change run directly, write its name after the mode in any of them: `switch_run emerald`, `uv run switch_run emerald`...
