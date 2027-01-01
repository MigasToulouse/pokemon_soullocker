# Errors and warnings

The program tells apart three kinds of problem.

## It asks again

A wrong answer, or a locked file. If a list or an image is open in Excel or another program, close it and press Enter. Nothing is lost.

If `init_run` says `There's already a run called ...`, type another name for the new one, or cancel with Ctrl+C and end the other with `end_run`.

## It warns and goes on

| Problem | What happens |
|---|---|
| An image can't be downloaded | It's listed, with the reason and where to save one of your own. What a site sends that isn't an image (an error page) or is too big to be a real one isn't kept either. |
| A Pokémon has no image | An empty slot with its name is drawn. |
| The Pokédex isn't available during `init_run` | There are no drop-down lists, and Pokémon are downloaded when they're first drawn. |
| An image that comes with the program is missing | The table is drawn without it. If it's a map, only the list of encounters is made. |
| No level cap has been saved (gym_start) | The image is made without it. |
| `Git hook: not installed` (init, install_dependencies; developers only) | Everything else is ready. Install it later with `uvx pre-commit install`. |
| `belongs to another tool, so it wasn't changed` | Your copy already has a git hook of another tool: it's left as it is. |

## It stops

| Message | What to do |
|---|---|
| `the program isn't ready to be used yet` | Type `soullocker init`, then try again. |
| `There's no run yet` | Use `init_run`. |
| `This run wasn't finished` | `init_run` was interrupted: use `end_run`, then `init_run`. |
| `there are several runs` | None is active: choose one with `switch_run`. |
| `isn't one of them, or it could be several` | `switch_run` doesn't know which run you mean: type its whole name, or use it without a name to see the list. |
| `run_config.json is not valid` | It's damaged, from an earlier version or edited by hand (a game the program doesn't know, an image that isn't a file of the run): `end_run`, then `init_run`. |
| `Can't find ...pokemon_list.xlsx` or `...gym_list.xlsx` | Put the file back, or start again with `end_run` and `init_run`. |
| `can't be read: it isn't an Excel file any more` | The list is damaged, or was saved in another format: restore it from a copy, or save it again from Excel as an Excel workbook (.xlsx). |
| `has no Pokémon rows` | Write at least one nickname in `pokemon_list.xlsx`. |
| `doesn't have the 6 rows init_run adds for` a leader | Add the missing rows to `gym_list.xlsx`, with the name in the Leader column. |
| `No pair can be chosen` | Every pair is dead, incomplete or tributed (`#`). |
| `Finish the gym against ... first, with gym_finish` | A gym was started with gym_start and not finished. Use gym_finish after the fight, or gym_start with the same leader to change its team. |
| `There's no gym to finish` | gym_finish was used without a gym started: use gym_start first. |
| `there are no leaders left` | Every leader's gym is finished. Empty a team to repeat it. |
| `these Python packages are missing` | Type `soullocker install_dependencies`, then try again. |
| `couldn't create the Python environment` | Check the messages above it. On Ubuntu and Debian, run `sudo apt install python3-venv`. |
| `couldn't install` a package | Check the messages above it and your internet connection, then try again. |
| `couldn't build the website` | Check the messages above it. The first time it needs internet. |
| `Can't find` or `is not valid JSON`, about a file in `app` | Restore that file from the repository. |
| `Something went wrong` | An error the program didn't expect. The details are in [the log](#the-log). |

When started with a double-click, the window stays open at the end so the message can be read.

## The log

The technical details are written in `soullocker.log`, in the project folder. It's the file to look at, or to send, when asking for help.

| Level | What it has |
|---|---|
| `INFO` | Each time the program is used: the mode or dev command, the run, and the versions of Python and the system |
| `WARNING` | What failed without stopping the program, such as each download with its address, and the messages of the table above |
| `ERROR` | Unexpected errors, with the place in the code |
| `DEBUG` | Every download, only when adding `--debug`: `box --debug` |

- **It stays on your computer:** the program never sends it. Before sharing it, note that it can have the names of your folders, which often include your user name.
- **One file for every run:** `end_run` doesn't delete it, `clean_project` does. You can delete it at any moment.
- **It doesn't keep growing:** at 500 KB it's renamed to `soullocker.log.1` and a new one starts. Only one old file is kept.
- **Before `.venv` is ready** there's no log, so unexpected errors are shown whole in the terminal. The messages of uv when installing packages aren't in the log either.
