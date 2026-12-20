# Documentation

To install and use the program, start with the [readme](../readme.md). These documents go into more detail.

## Functional documentation

What the program does, seen from outside: questions, rules, results and messages. No programming knowledge needed.

| Document | Contents |
|---|---|
| [Overview](sw_description/functional/overview.md) | What a Soullocke is, the terms used, the modes and the life of a run. |
| [The Excel lists](sw_description/functional/lists.md) | The pairs list, the teams list and the marks you can write in them. |
| [Init](sw_description/functional/init.md) | Setting up a run. |
| [Box](sw_description/functional/box.md) | The image with every pair, and the level cap. |
| [Gym](sw_description/functional/gym.md) | The team against each leader. |
| [Encounters](sw_description/functional/encounters.md) | The encounters still to be done. |
| [Reset](sw_description/functional/reset.md) | Ending a run, with an optional backup. |
| [Commands](sw_description/functional/commands.md) | `install_dependencies` and `regen_docsite`: installing the packages, and making the website of this documentation. |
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
| [Launcher](sw_description/technical/launcher.md) | How the program starts, from `soullocke.py` to a mode. |
| [Folders](sw_description/technical/folders.md) | Every folder and file, and who creates it. |
| [config.json](sw_description/technical/config.md) | The settings. |
| [Game data](sw_description/technical/game-data.md) | `games.json`, `leaders_levels.json` and `location_encounters.json`. |
| [run_config.json](sw_description/technical/run-config.md) | The file that records a run. |

## Diagrams

| About | Diagrams |
|---|---|
| What it does | [Life of a run](sw_description/functional/overview.md#life-of-a-run), [init](sw_description/functional/init.md#flow), [gym](sw_description/functional/gym.md#flow), [how a pair is drawn](sw_description/functional/images.md#how-a-pair-is-drawn) |
| How it's built | [System context](sw_description/technical/system-context.md), [modules](sw_description/technical/modules.md), [data flow](sw_description/technical/data-flow.md), [rendering](sw_description/technical/rendering.md) |

They're written in [Mermaid](https://mermaid.js.org), which GitHub draws by itself. In an editor you may need a Mermaid extension.

[Ideas.md](Ideas.md) is the list of things to do.

## HTML version

The same documents as a website, with menus and search. To make it, or to update it after changing a document, run this in the project folder:

```bash
python soullocke.py install_dependencies     # only the first time: answer yes to the website packages
python soullocke.py regen_docsite
```

Then double-click `documentation.html`. Making the website needs internet the first time; reading it doesn't.

- **See the changes while you write:** in `doc/doc_site`, run `python -m mkdocs serve` and open the address it shows. Ctrl+C stops it.
- **A new document** goes in `doc/sw_description`. Add it to `nav` in `doc/doc_site/mkdocs.yml`, so it appears in the menus, and to the tables above.
- **Never edit `doc/doc_site/site`:** it's replaced every time. It isn't in the repository either.

It's made with [MkDocs](https://www.mkdocs.org) and the [Material](https://squidfunk.github.io/mkdocs-material/) theme. Its settings are in `doc/doc_site`, and its packages in `app/config.json`.
