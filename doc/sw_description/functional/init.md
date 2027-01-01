# init

Gets the program ready to be used. The launchers start it by themselves the first time. Nothing else works until it has been used once, except with `uv run`, which gets the required packages by itself. It needs internet.

1. **Creates `.venv`,** a Python environment inside the project. The program always runs in it. Your system's Python is only used to create it.
2. **Installs the packages** in `.venv`, as `install_dependencies` does.
3. **Offers the git hook of the checks,** only to developers: in a copy made with git (not a ZIP), it says `Git hook for developers: checks every commit for personal data, secrets and code style.` and asks `Install? (yes / no, Enter = no):`. See [Checks before a commit](../setup/checks.md). The program works the same without it.

    | What it finds | What it says |
    |---|---|
    | A yes, and it works | `Git hook: installed. git commit runs the checks from now on.` |
    | The hook is already there | `Git hook: ready`, without asking |
    | Another tool's hook | `Git hook: .git/hooks/pre-commit belongs to another tool, so it wasn't changed.`, without asking |
    | It can't be installed, or Ctrl+C | `Git hook: not installed (<reason>). Install it later with: uvx pre-commit install`, and it goes on |

4. **Offers to activate `.venv` by itself** in the terminals opened in the project folder, to start the modes with just their name. It changes your terminal's settings, so it only does it if you say yes (Enter = no). If Windows doesn't let PowerShell run scripts, which this needs, it asks before if you want to allow them for your user. See [Using uv](../setup/uv.md#by-itself).

The packages are managed with [uv](https://docs.astral.sh/uv/). If you have it, the program uses it. If not, or if its version is too old or too new, `init` puts a copy in `.venv`.

It can be used again without any harm: what's already there is left as it is. If `.venv` no longer works, for example because the Python it was made with was removed, it's created again. To remove everything it installed, delete the `.venv` folder. The lines in your terminal's settings, if you accepted them, are removed by `clean_project`, after asking.
