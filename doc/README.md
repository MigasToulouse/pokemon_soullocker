# Pokémon Soullocker

## What is a Soullocke?

A **Nuzlocke** is a harder way of playing Pokémon: you can only catch the first Pokémon of each place, and one that faints is dead and can't be used again.

A **Soullocke** (Soul Link Nuzlocke) is a Nuzlocke for two players. The Pokémon that both catch in the same place are linked as a pair, and share their fate: if one dies, so does the other.

**Pokémon Soullocker** makes the images of your Soullocke, to share with your friends or show on stream. You write your pairs in an Excel list, and it draws your box, your team for each gym and the encounters you have left.

## Where to start

| Section | What's inside |
|---|---|
| [Requirements](sw_description/setup/requirements.md) | What you need on your computer before using the program. |
| [Player guide](../readme.md) | How to start a run, make the images, have several runs and remove them. **Enough to play.** |
| [How it works](#how-it-works) | Every mode in detail: questions, rules, results and messages. |
| [Project setup](#project-setup) | How the program is installed and started, for those who want to know or change it. |
| [Tests](#tests) | How the program is checked, and the results of the last run. |
| [System design](#system-design) | How the program is built, for programmers. |

## How it works

What the program does, seen from outside. No programming knowledge needed.

| Document | Contents |
|---|---|
| [Overview](sw_description/functional/overview.md) | What a Soullocke is, the terms used, the modes and the life of a run. |
| [Rules and clauses](sw_description/functional/rules.md) | The basic rules of a Nuzlocke and a Soul Link, and the optional clauses of this program: tributes, soul overdrive and childhood friend. |
| [The Excel lists](sw_description/functional/lists.md) | The pairs list, the teams list and the marks you can write in them. |
| [init_run](sw_description/functional/init_run.md) | Setting up a run. |
| [Box](sw_description/functional/box.md) | The image with every pair, and the level cap. |
| [gym_start and gym_finish](sw_description/functional/gym.md) | The team against each leader, then the deaths and the tributes after the fight. |
| [Encounters](sw_description/functional/encounters.md) | The encounters still to be done, as a list and on the map. |
| [switch_run](sw_description/functional/switch_run.md) | Going from one run to another. |
| [end_run](sw_description/functional/end_run.md) | Ending a run: its summary image, and its lists and images in the history if you want. |
| [Dev commands](sw_description/functional/dev-commands.md) | `init`, `install_dependencies`, `build_docsite` and `clean_project`: getting the program ready, building the website of this documentation, and testing from scratch. |
| [Images](sw_description/functional/images.md) | How the images are laid out and how each Pokémon is drawn. |
| [Games](sw_description/functional/games.md) | The supported games and their special cases. |
| [Errors and warnings](sw_description/functional/errors.md) | What the program does when something goes wrong. |

## Project setup

How the program gets what it needs, and the other ways to use it.

| Document | Contents |
|---|---|
| [Project setup](sw_description/setup/overview.md) | Python, uv, `.venv` and the launchers: how it all works. |
| [Ways to start the program](sw_description/setup/start.md) | With just the name, the launchers, uv or Python. |
| [Using uv](sw_description/setup/uv.md) | The uv commands, and starting a mode with just its name. |
| [Packages](sw_description/setup/packages.md) | How the Python packages are managed, and how to change them. |
| [Code style](sw_description/setup/code-style.md) | The standard of the code, and how to check it. |
| [This documentation as a website](sw_description/setup/docsite.md) | How to build it and add documents. |

## Tests

How the program is checked, and how it went the last time.

| Document | Contents |
|---|---|
| [Tests](sw_description/setup/tests.md) | The four types of test, how to run them, and the reports they make. |
| [Test results](../app/testing/reports/index.html) | The summary of the last run: tests, findings and coverage, with links to every report. |

## System design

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
| [Game data](sw_description/technical/game-data.md) | `games.json`, `leaders_levels.json`, `location_encounters.json` and `region_maps.json`. |
| [run_config.json](sw_description/technical/run-config.md) | The file that records a run. |

## Diagrams

| About | Diagrams |
|---|---|
| Setup | [How the program gets ready](sw_description/setup/overview.md#how-it-works) |
| What it does | [Life of a run](sw_description/functional/overview.md#life-of-a-run), [the clauses](sw_description/functional/rules.md#the-clauses), [how a pair ends a gym](sw_description/functional/rules.md#how-a-pair-of-the-team-ends-a-gym), [init_run](sw_description/functional/init_run.md#flow), [gym_start](sw_description/functional/gym.md#gym_start), [gym_finish](sw_description/functional/gym.md#gym_finish), [how a pair is drawn](sw_description/functional/images.md#how-a-pair-is-drawn) |
| How it's built | [System context](sw_description/technical/system-context.md), [modules](sw_description/technical/modules.md), [data flow](sw_description/technical/data-flow.md), [rendering](sw_description/technical/rendering.md) |

They're written in [Mermaid](https://mermaid.js.org), which GitHub draws by itself. In an editor you may need a Mermaid extension.

[To do](ToDo.md) is the list of things to come.
