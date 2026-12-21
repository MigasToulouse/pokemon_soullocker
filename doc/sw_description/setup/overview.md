# Project setup

What the project needs to run, and how it gets it. To only play, the [requirements](requirements.md) and the [player guide](../../../readme.md) are enough: the launchers do all of this by themselves.

## The pieces

| Piece | What it is |
|---|---|
| Python | 3.8 or newer, installed in the system. It's the only thing you need to install yourself. |
| [uv](https://docs.astral.sh/uv/) | The tool that installs the packages. If the system doesn't have it, or has a version that isn't accepted, the program puts a copy in `.venv`. |
| `pyproject.toml` | The packages the project needs, the names for `uv run` and the rules of the [code style](code-style.md) and the settings of the [tests](tests.md). |
| `uv.lock` | The exact version of each package, the same for everyone. |
| `.venv` | The project's own Python environment, with the packages. The program always runs in it, and nothing is installed in the system. Git ignores it. |

## How it works

```mermaid
flowchart TD
    launcher(["soullocker_windows.bat,<br/>soullocker_linux, soullocker_macos"]) --> ready{"Was init<br/>already done?"}
    ready -->|no| init["init<br/>creates .venv and<br/>installs the packages"]
    ready -->|yes| named{"Opened with<br/>a name?"}
    init --> named
    named -->|"yes, e.g. box"| mode["That mode or dev command"]
    named -->|no| run{"Is there<br/>a run?"}
    run -->|no| init_run["init_run<br/>sets up the run"]
    run -->|yes| menu["Menu"]
    uv(["uv run box"]) --> sync["uv creates .venv and installs<br/>the required packages,<br/>if they're missing"]
    sync --> mode
```

- **`init` counts as done** if `.venv` works and has the required packages. Otherwise the launcher starts it again, for example if it was interrupted.
- **With `init` or `install_dependencies` as the name,** it goes straight to them.
- **If `init` fails or is cancelled,** the launcher stops there.
- **A run counts as existing** if there's a `<name>_run_generated` folder, even if it wasn't finished. When the last one is removed with `end_run` or `clean_project`, the launcher starts `init_run` again.

## Set it up by hand

From the project folder, in one of these ways:

| With | First time | Then |
|---|---|---|
| A launcher | Double-click it | Double-click it, or `.\soullocker_windows box` |
| uv | `uv run init` | `uv run box` (see [Using uv](uv.md)) |
| Only Python | `python -m app init` | `python -m app box` |

All of them use the same `.venv`, so they can be mixed. Without a launcher, `init_run` has to be started by its name.

## Start again

Delete the `.venv` folder and open the program: it's created again. The run isn't touched. Do it too if you move the project to another folder, as `.venv` keeps the old path.
