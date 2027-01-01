# Dev commands

Modes work on the run. Dev commands look after the project: they can be used at any time, with or without a run. Type them with `soullocker` in front, such as `soullocker init`, or choose them in the menu. See the [other ways to start them](../setup/start.md).

| Dev command | What it does | When |
|---|---|---|
| [init](init.md) | Creates the Python environment and installs the packages. Offers developers the [git hook](../setup/checks.md) | The first time |
| [install_dependencies](install_dependencies.md) | Installs the packages that are missing. Offers developers the [git hook](../setup/checks.md) | To add an optional one, or if a mode asks for it |
| [build_docsite](build_docsite.md) | Builds the website of the documentation | After changing a document, or running the tests |
| [clean_project](clean_project.md) | Removes every run, the history and the downloads, and offers to remove what `init` added to the terminal | To test the program from scratch |

Only `clean_project` touches the runs. The others never do.

Don't confuse `init` with the mode [init_run](init_run.md): `init` gets the **program** ready, once, and `init_run` sets up each **run**.

## What the other modes check

Nothing else in the program creates `.venv` or installs packages. Every mode, and every dev command, checks what it needs before starting and stops without changing anything if it's missing:

- Without `.venv`, it asks you to use `init`. A launcher starts it instead.
- Without a package, it says which and asks you to use `install_dependencies`. If it's only `rembg`, `init_run` mentions it and goes on.
