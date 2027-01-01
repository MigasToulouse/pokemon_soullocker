# clean_project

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

It doesn't remove the [git hook](../setup/checks.md): to remove it, use `uvx pre-commit uninstall`.

If there's nothing to delete, it says so and only does the last three steps. If the paths in `config.json` have been edited so that it would delete the program, `.venv`, `.git`, `.claude` or something outside the project, it refuses and deletes nothing.
