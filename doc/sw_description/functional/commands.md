# Commands

Modes work on the run. Commands look after the program itself: they can be used at any time, with or without a run, and never touch it. They're started like a mode, such as `.\soullocker_windows init`, and are in the same menu. With uv, `uv run init` works too (see [Using uv](../setup/uv.md)).

| Command | What it does | When |
|---|---|---|
| `init` | Creates the Python environment and installs the packages | The first time |
| `install_dependencies` | Installs the packages that are missing | To add an optional one, or if a mode asks for it |
| `build_docsite` | Builds the website of the documentation | After changing a document |

Don't confuse `init` with the mode [init_run](init_run.md): `init` gets the **program** ready, once, and `init_run` sets up each **run**.

## init

Gets the program ready to be used. The launchers start it by themselves the first time. Nothing else works until it has been used once, except with `uv run`, which gets the required packages by itself. It needs internet.

1. **Creates `.venv`,** a Python environment inside the project. The program always runs in it. Your system's Python is only used to create it.
2. **Installs the packages** in `.venv`, as `install_dependencies` does.
3. **Offers to activate `.venv` by itself** in the terminals opened in the project folder, to start the modes with just their name. It changes your terminal's settings, so it only does it if you say yes (Enter = no). If Windows doesn't let PowerShell run scripts, which this needs, it asks before if you want to allow them for your user. See [Using uv](../setup/uv.md#by-itself).

The packages are managed with [uv](https://docs.astral.sh/uv/). If you have it, the program uses it. If not, or if its version is too old or too new, `init` puts a copy in `.venv`.

It can be used again without any harm: what's already there is left as it is. If `.venv` no longer works, for example because the Python it was made with was removed, it's created again. To remove everything it installed, delete the `.venv` folder. The lines in your terminal's settings, if you accepted them, are removed by hand.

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

Builds the website of the documentation from the documents in `doc`. The website isn't part of the project's repository, so it has to be built to read it, and built again after changing a document. Then open `documentation.html`, in the project folder.

It needs the `mkdocs` packages, and internet the first time. If a document has a broken link, it shows a warning and builds the website anyway.

## What the other modes check

Nothing else in the program creates `.venv` or installs packages. Every mode, and `build_docsite`, checks what it needs before starting and stops without changing anything if it's missing:

- Without `.venv`, it asks you to use `init`. A launcher starts it instead.
- Without a package, it says which and asks you to use `install_dependencies`. If it's only `rembg`, `init_run` mentions it and goes on.
