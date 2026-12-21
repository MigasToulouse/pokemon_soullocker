# Dev commands

Modes work on the run. Dev commands look after the project: they can be used at any time, with or without a run. Type them with `soullocker` in front, such as `soullocker init`, or choose them in the menu. See the [other ways to start them](../setup/start.md).

| Dev command | What it does | When |
|---|---|---|
| `init` | Creates the Python environment and installs the packages | The first time |
| `install_dependencies` | Installs the packages that are missing | To add an optional one, or if a mode asks for it |
| `build_docsite` | Builds the website of the documentation | After changing a document, or running the tests |
| `clean_project` | Removes every run, the history and the downloads, and offers to remove what `init` added to the terminal | To test the program from scratch |

Only `clean_project` touches the runs. The others never do.

Don't confuse `init` with the mode [init_run](init_run.md): `init` gets the **program** ready, once, and `init_run` sets up each **run**.

## init

Gets the program ready to be used. The launchers start it by themselves the first time. Nothing else works until it has been used once, except with `uv run`, which gets the required packages by itself. It needs internet.

1. **Creates `.venv`,** a Python environment inside the project. The program always runs in it. Your system's Python is only used to create it.
2. **Installs the packages** in `.venv`, as `install_dependencies` does.
3. **Offers to activate `.venv` by itself** in the terminals opened in the project folder, to start the modes with just their name. It changes your terminal's settings, so it only does it if you say yes (Enter = no). If Windows doesn't let PowerShell run scripts, which this needs, it asks before if you want to allow them for your user. See [Using uv](../setup/uv.md#by-itself).

The packages are managed with [uv](https://docs.astral.sh/uv/). If you have it, the program uses it. If not, or if its version is too old or too new, `init` puts a copy in `.venv`.

It can be used again without any harm: what's already there is left as it is. If `.venv` no longer works, for example because the Python it was made with was removed, it's created again. To remove everything it installed, delete the `.venv` folder. The lines in your terminal's settings, if you accepted them, are removed by `clean_project`, after asking.

## install_dependencies

Installs in `.venv` the Python packages that are missing. It doesn't create `.venv`: without it, it asks you to use `init`.

| Packages | What for | Installed |
|---|---|---|
| `pillow`, `openpyxl` | Making the images and reading the Excel lists | Always |
| `rembg` | Removing the background of images much better | Only if you say yes (Enter = no) |
| `mkdocs`, `mkdocs-material` | Building the website of the documentation | Only if you say yes (Enter = no) |

Everyone gets the same versions. If one can't be installed, it stops and says which.

It can take several minutes, above all the website packages on a hard disk, which have thousands of small files. If it's interrupted, use it again: it installs what was left half done.

## build_docsite

Builds the website of the documentation from the documents in `doc`, and the page with the [results of the tests](../test_results.md). The website comes with the project, so this is only needed after changing a document or running the tests. To read it, open `documentation.html`, in the project folder.

It needs the `mkdocs` packages, and internet the first time. If a document has a broken link, it shows a warning and builds the website anyway.

## clean_project

Takes the project back to how it was before any `init_run`, to test the program from scratch. It's for developers: **every run, with its videos, and the history are lost**.

1. **Lists what it will delete:** everything the program makes, and nothing that comes with it:

    | What | Made by |
    |---|---|
    | Every `<name>_run_generated` folder, and `.active_run` | `init_run`, `switch_run` and the other modes |
    | `shared_sprites` | `init_run` and the modes, when they download the Pokémon |
    | `history` | `end_run` |
    | `soullocker.log` and its old copy | every mode and dev command |

2. **Asks to type `clean_project`.** Anything else cancels, and nothing changes.
3. **Deletes them.**
4. **Offers to remove the two lines `init` added to your terminal's settings,** if you accepted them (see [Using uv](../setup/uv.md#by-itself)). They're outside the project, so only with a yes (Enter = no). It only removes the ones of this project folder: those of another copy of the program stay.
5. **Tells you how to undo the PowerShell setting** that lets your user run scripts, if it's on: `init` may have turned it on, but other programs may need it now, so it never changes it back.
6. **Reminds you to delete `.venv` by hand** to finish: the program runs from it, so it can't delete it. The launcher, or `init`, makes it again.

If there's nothing to delete, it says so and only does the last three steps. If the paths in `config.json` have been edited so that it would delete the program, `.venv`, `.git`, `.claude` or something outside the project, it refuses and deletes nothing.

## What the other modes check

Nothing else in the program creates `.venv` or installs packages. Every mode, and every dev command, checks what it needs before starting and stops without changing anything if it's missing:

- Without `.venv`, it asks you to use `init`. A launcher starts it instead.
- Without a package, it says which and asks you to use `install_dependencies`. If it's only `rembg`, `init_run` mentions it and goes on.
