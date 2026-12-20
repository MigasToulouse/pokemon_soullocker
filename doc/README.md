# Documentation

To install and use the program, start with the [readme](../readme.md). These documents go into more detail.

## Project setup

What the project needs to run and how to use it from the terminal.

| Document | Contents |
|---|---|
| [Project setup](sw_description/setup/overview.md) | Python, uv, `.venv` and the launchers: how it all works. |
| [Ways to start the program](sw_description/setup/start.md) | With just the name, the launchers, uv or Python. |
| [Using uv](sw_description/setup/uv.md) | The uv commands, and starting a mode with just its name. |
| [Packages](sw_description/setup/packages.md) | How the Python packages are managed, and how to change them. |

In short:

- **With a launcher:** open `soullocke_windows.bat`, `soullocke_linux` or `soullocke_macos`. The first time it runs `init`, which creates `.venv` and installs the packages. Then it runs `init_run` if there's no run, or shows the menu.
- **With uv,** from the project folder:

```bash
uv run init         # only the first time: gets the program ready and offers the optional packages
uv run init_run     # sets up a run
uv run box          # any mode or command, by its name
uv run soullocke    # the menu
```

- **With just the name:** after `.venv\Scripts\activate` (on Linux or macOS, `source .venv/bin/activate`), type `box`, `gym` or any other mode. It only works in that terminal. `init` offers to do this by itself in the terminals opened in the project folder.

## Functional documentation

What the program does, seen from outside: questions, rules, results and messages. No programming knowledge needed.

| Document | Contents |
|---|---|
| [Overview](sw_description/functional/overview.md) | What a Soullocke is, the terms used, the modes and the life of a run. |
| [The Excel lists](sw_description/functional/lists.md) | The pairs list, the teams list and the marks you can write in them. |
| [init_run](sw_description/functional/init_run.md) | Setting up a run. |
| [Box](sw_description/functional/box.md) | The image with every pair, and the level cap. |
| [Gym](sw_description/functional/gym.md) | The team against each leader. |
| [Encounters](sw_description/functional/encounters.md) | The encounters still to be done. |
| [switch_run](sw_description/functional/switch_run.md) | Going from one run to another. |
| [Reset](sw_description/functional/reset.md) | Removing a run, with an optional backup. |
| [Commands](sw_description/functional/commands.md) | `init`, `install_dependencies` and `build_docsite`: getting the program ready, and building the website of this documentation. |
| [Images](sw_description/functional/images.md) | How the images are laid out and how each Pokémon is drawn. |
| [Games](sw_description/functional/games.md) | The supported games and their special cases. |
| [Errors and warnings](sw_description/functional/errors.md) | What the program does when something goes wrong. |

## Technical documentation

How the program is built.

| Document | Contents |
|---|---|
| [System context](sw_description/technical/system-context.md) | What the program talks to. |
| [Modules](sw_description/technical/modules.md) | How the code is split, and what may import what. |
| [Data flow](sw_description/technical/data-flow.md) | Which mode reads and writes each file. |
| [Rendering](sw_description/technical/rendering.md) | The steps to make an image. |
| [Launcher](sw_description/technical/launcher.md) | How the program starts, from a double-click to a mode. |
| [Folders](sw_description/technical/folders.md) | Every folder and file, and who creates it. |
| [config.json](sw_description/technical/config.md) | The settings. |
| [Game data](sw_description/technical/game-data.md) | `games.json`, `leaders_levels.json` and `location_encounters.json`. |
| [run_config.json](sw_description/technical/run-config.md) | The file that records a run. |

## Diagrams

| About | Diagrams |
|---|---|
| Setup | [How the program gets ready](sw_description/setup/overview.md#how-it-works) |
| What it does | [Life of a run](sw_description/functional/overview.md#life-of-a-run), [init_run](sw_description/functional/init_run.md#flow), [gym](sw_description/functional/gym.md#flow), [how a pair is drawn](sw_description/functional/images.md#how-a-pair-is-drawn) |
| How it's built | [System context](sw_description/technical/system-context.md), [modules](sw_description/technical/modules.md), [data flow](sw_description/technical/data-flow.md), [rendering](sw_description/technical/rendering.md) |

They're written in [Mermaid](https://mermaid.js.org), which GitHub draws by itself. In an editor you may need a Mermaid extension.

[Ideas.md](Ideas.md) is the list of things to do.

## HTML version

The same documents as a website, with menus and search. To build it, or to update it after changing a document, run this in the project folder:

```bash
uv run install_dependencies     # only the first time: answer yes to the website packages
uv run build_docsite
```

Without uv, write `.\soullocke_windows`, `./soullocke_linux` or `./soullocke_macos` instead of `uv run`.

Then double-click `documentation.html`. Building it needs internet the first time; reading it doesn't.

- **See the changes while you write:** in `doc/doc_site`, run `uv run mkdocs serve` and open the address it shows. Ctrl+C stops it.
- **A new document** goes in `doc/sw_description`. Add it to `nav` in `doc/doc_site/mkdocs.yml`, so it appears in the menus, and to the tables above.
- **Never edit `doc/doc_site/site`:** it's replaced every time. It isn't in the repository either.

It's made with [MkDocs](https://www.mkdocs.org) and the [Material](https://squidfunk.github.io/mkdocs-material/) theme. Its settings are in `doc/doc_site`, and its packages are the group `docs` of `pyproject.toml`.
