# Errors and warnings

The program tells apart three kinds of problem.

## It asks again

A wrong answer, or a locked file. If a list or an image is open in Excel or another program, close it and press Enter. Nothing is lost.

If `init_run` says `There's already a run called ...`, type another name for the new one, or cancel with Ctrl+C and remove the other with `reset`.

## It warns and goes on

| Problem | What happens |
|---|---|
| An image can't be downloaded | It's listed, with the reason and where to save one of your own. |
| A Pokémon has no image | An empty slot with its name is drawn. |
| The Pokédex isn't available during `init_run` | There are no drop-down lists, and Pokémon are downloaded when they're first drawn. |
| An image that comes with the program is missing | The table is drawn without it. If it's a map, only the list of encounters is made. |
| The game has no map | Only the list is made. |
| No level cap has been saved (gym mode) | The image is made without it. |

## It stops

| Message | What to do |
|---|---|
| `the program isn't ready to be used yet` | Use `init`, then try again. |
| `There's no run yet` | Use `init_run`. |
| `This run wasn't finished` | `init_run` was interrupted: use `reset`, then `init_run`. |
| `there are several runs` | None is active: choose one with `switch_run`. |
| `isn't one of them, or it could be several` | `switch_run` doesn't know which run you mean: type its whole name, or use it without a name to see the list. |
| `run_config.json is not valid` | It's damaged or from an earlier version: `reset`, then `init_run`. |
| `Can't find ...pokemon_list.xlsx` or `...gym_list.xlsx` | Put the file back, or start again with `reset` and `init_run`. |
| `has no Pokémon rows` | Write at least one nickname in `pokemon_list.xlsx`. |
| `doesn't have the 6 rows init_run adds for` a leader | Add the missing rows to `gym_list.xlsx`, with the name in the Leader column. |
| `No pair can be chosen` | Every pair is dead, incomplete or, only with the optional rule that bans the winners, already used. |
| `there are no leaders left` | Every leader has a team. Empty one to repeat it. |
| `these Python packages are missing` | Use `install_dependencies`, then try again. |
| `couldn't create the Python environment` | Check the messages above it. On Ubuntu and Debian, run `sudo apt install python3-venv`. |
| `couldn't install` a package | Check the messages above it and your internet connection, then try again. |
| `couldn't build the website` | Check the messages above it. The first time it needs internet. |
| `Can't find` or `is not valid JSON`, about a file in `app` | Restore that file from the repository. |

When started with a double-click, the window stays open at the end so the message can be read.
