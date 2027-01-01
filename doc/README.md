# Pokémon Soullocker

## What is a Soullocke?

A **Nuzlocke** is a harder way of playing Pokémon: you can only catch the first Pokémon of each place, and one that faints is dead and can't be used again.

A **Soullocke** (Soul Link Nuzlocke) is a Nuzlocke for two players. The Pokémon that both catch in the same place are linked as a pair, and share their fate: if one dies, so does the other.

**Pokémon Soullocker** makes the images of your Soullocke, to share with your friends or show on stream. You write your pairs in an Excel list, and it draws your box, your team for each gym and the encounters you have left. It's also a tracker: the list has every location of your game and a drop-down list of Pokémon, and the program knows the dead pairs, the encounters left and the level cap. Static encounters and shinies kept apart have their own marks.

## The tabs

Each tab of this website is a section, in this order. To play, the **Player guide** is enough; the rest is there when you need it.

| Tab | What's inside |
|---|---|
| [Player guide](#player-guide) | How to start a run, write your catches, make the images, have several runs and end them. |
| [Rules and clauses](#rules-and-clauses) | The rules of a Nuzlocke and a Soul Link, static encounters and shinies kept apart, and the optional clauses of this program. |
| [How this app works](#how-this-app-works) | Every mode and dev command in detail: questions, results and messages. |
| [Project setup](#project-setup) | What you need on your computer, and how the program is installed and started. |
| [System design](#system-design) | How the program is built, for programmers. |
| [Tests](#tests) | How the program is checked, and the results of the last run. |
| [Q&A](#qa) | The usual questions and problems while playing. |

## Player guide

[The player guide](../readme.md) is the readme of the project: everything needed to play, with an example of every image. **Enough to play.**

| Part | Contents |
|---|---|
| [Examples](../readme.md#examples) | The box, a gym, the Elite Four, the encounters and the summary of a run. |
| [Get the program](../readme.md#get-the-program) and [start a run](../readme.md#start-a-run) | Downloading it, and the questions of the first run. |
| [Write down your catches](../readme.md#write-down-your-catches) | The Excel list and the marks: shiny, gender, regional form, dead, tributed, soul overdrive, missed, static and shiny kept apart. |
| [Make your images](../readme.md#make-your-images) | The modes you use while playing. |
| [Have several runs](../readme.md#have-several-runs) and [end a run](../readme.md#end-a-run) | Going from one run to another, and the summary image at the end. |
| [Games compatible](../readme.md#games-compatible) | The 34 games the program knows. |

## Rules and clauses

[Rules and clauses](sw_description/functional/rules.md): what you play by, and how each rule is written in the lists. The program doesn't enforce any rule.

| Part | Contents |
|---|---|
| [The basic rules](sw_description/functional/rules.md#the-basic-rules) | Nuzlocke and Soul Link rules, and the common extras: shiny clause, dupes clause, level cap. |
| [Static encounters and shinies kept apart](sw_description/functional/rules.md#static-encounters-and-shinies-kept-apart) | Extra catches outside the one encounter of each place: <code>&#124;</code> and `~` after the nickname, with an example. |
| [The clauses](sw_description/functional/rules.md#the-clauses) | The optional extras of this program, off unless you choose them: tributes, soul overdrive and childhood friend, and how a pair ends a gym. |
| [Example](sw_description/functional/rules.md#example) | A box with every kind of pair. |

## How this app works

What the program does, seen from outside. No programming knowledge needed.

| Document | Contents |
|---|---|
| [Overview](sw_description/functional/overview.md) | The terms used, the modes and the life of a run. |
| [The Excel lists](sw_description/functional/lists.md) | The pairs list, the teams list, the marks you can write in them, and what each mode does with each kind of row. |

**Modes**, used while playing:

| Document | Contents |
|---|---|
| [init_run](sw_description/functional/init_run.md) | Setting up a run. |
| [Box](sw_description/functional/box.md) | The image with every pair, in which order, and the level cap. |
| [gym_start and gym_finish](sw_description/functional/gym.md) | The team against each leader, then the deaths and the tributes after the fight. |
| [Encounters](sw_description/functional/encounters.md) | The encounters still to be done, as a list and on the map. |
| [switch_run](sw_description/functional/switch_run.md) | Going from one run to another. |
| [end_run](sw_description/functional/end_run.md) | Ending a run: its summary image, and its lists and images in the history if you want. |

**Dev commands**, to look after the project:

| Document | Contents |
|---|---|
| [Overview](sw_description/functional/dev-commands.md) | What they are, and what the other modes check before starting. |
| [init](sw_description/functional/init.md) | Gets the program ready the first time. |
| [install_dependencies](sw_description/functional/install_dependencies.md) | Installs the Python packages that are missing, and the optional ones. |
| [build_docsite](sw_description/functional/build_docsite.md) | Builds this website. |
| [clean_project](sw_description/functional/clean_project.md) | Removes every run, the history and the downloads, to test from scratch. |

**Images, games and errors:**

| Document | Contents |
|---|---|
| [Images](sw_description/functional/images.md) | How the images are laid out, and how each pair and Pokémon is drawn: dead, tributed, soul overdrive, static, shiny. |
| [Games](sw_description/functional/games.md) | The supported games and their special cases. |
| [Errors and warnings](sw_description/functional/errors.md) | What the program does when something goes wrong. |

## Project setup

What you need first, how the program gets the rest, and the other ways to use it.

| Document | Contents |
|---|---|
| [Requirements](sw_description/setup/requirements.md) | What you need on your computer before using the program: the only part needed to play. |
| [How the program gets ready](sw_description/setup/overview.md) | Python, uv, `.venv` and the launchers: how it all works. |
| [Ways to start the program](sw_description/setup/start.md) | With just the name, the launchers, uv or Python. |
| [Using uv](sw_description/setup/uv.md) | The uv commands, and starting a mode with just its name. |
| [Packages](sw_description/setup/packages.md) | How the Python packages are managed, and how to change them. |
| [Code style](sw_description/setup/code-style.md) | The standard of the code, and how to check it. |
| [Checks before a commit](sw_description/setup/checks.md) | The git hook and Claude Code's guardrails, for those who change the project. |
| [This documentation as a website](sw_description/setup/docsite.md) | How to build it and add documents. |

## System design

How the program is built.

| Document | Contents |
|---|---|
| [System context](sw_description/technical/system-context.md) | What the program talks to. |
| [Modules](sw_description/technical/modules.md) | How the code is split, and what may import what. |
| [Data flow](sw_description/technical/data-flow.md) | Which mode reads and writes each file. |
| [Run states](sw_description/technical/run-states.md) | The states of a run, and which mode changes each. |
| [Rendering](sw_description/technical/rendering.md) | The steps to make an image. |
| [Launcher](sw_description/technical/launcher.md) | How the program starts, from a double-click to a mode. |
| [Folders](sw_description/technical/folders.md) | Every folder and file, and who creates it. |
| [config.json](sw_description/technical/config.md) | The settings. |
| [Game data](sw_description/technical/game-data.md) | `games.json`, `leaders_levels.json`, `location_encounters.json`, `encounters_milestones.json`, `pokemon_forms.json` and `region_maps.json`. |
| [run_config.json](sw_description/technical/run-config.md) | The file that records a run. |
| [Code guide](sw_description/technical/code-guide.md) | The detail of the code, module by module, and its conventions. |
| [Quality goals and risks](sw_description/technical/quality-and-risks.md) | What the program must be good at, and what could go wrong. |
| [Architecture Decision Records](sw_description/technical/ADR.md) | What was chosen and why, so it isn't undone without knowing. |
| [Glossary](sw_description/technical/glossary.md) | The words of the game and of the program. |
| [Specs](sw_description/specs/overview.md) | The features being designed: what they must do, approved before they're built. |

## Tests

How the program is checked, and how it went the last time.

| Document | Contents |
|---|---|
| [Tests](sw_description/setup/tests.md) | The four types of test, how to run them, and the reports they make. |
| [Test results](../app/testing/reports/index.html) | The summary of the last run: tests, findings and coverage, with links to every report. |

## Q&A

[Q&A](sw_description/functional/questions.md): what to do when a file doesn't open, a word isn't known in the terminal, a pair isn't in the image or can't go to a gym, you caught something outside the encounters, an image is missing, and other usual problems while playing.

[To do](ToDo.md) is the list of things to come.
