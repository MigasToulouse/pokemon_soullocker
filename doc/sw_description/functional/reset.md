# Reset mode

Removes a run. It deletes its folder, `<name>_run_generated`, and nothing else unless you ask for it. With several runs, it removes the active one: use [switch_run](switch_run.md) before to choose another.

## Steps

1. **Summary.** Shows the base game, the romhack, the players, the number of pairs and the number of images. If you've put something of yours in the folder of the run, it lists it too.
2. **History.** Asks if you want to keep the lists and images (Enter = yes) and with what name, of up to 50 characters (Enter = the romhack's name or, without one, the base game's, unless there's already one with that name from today).
3. **Downloaded Pokémon.** If there's a `shared_sprites` folder, asks if you want to delete it too (Enter = no). Every run uses those images: if you keep them, the next run is ready sooner, and if you delete them, they're downloaded again when they're needed.
4. **Confirmation.** Type `reset`. Anything else cancels, and nothing has changed until then.

## The history

Each run you keep is a folder such as `history/20261217_Emerald_history` (date, name and `_history`), with:

- `run_data`: both lists and the run config
- `images`: every image made
- Anything else you've put in the folder of the run, outside `resources`

**It's only to look back at:** you can't go on playing from it. The downloaded sprites aren't in it, and the program never reads it. If you don't keep the run, **everything is deleted for good**.

## Special cases

- Without a run, it says so and only offers to delete the downloaded Pokémon, if there are any.
- It also works on a run whose `init_run` was interrupted, or one whose `run_config.json` can't be read.
- If the run was the one chosen with `init_run` or `switch_run`, `.active_run` is deleted too, as it would name a run that isn't there. If it names another run, it's left as it is.
- If a file is open in another program, it asks you to close it and tries again.
- If the paths in `config.json` have been edited so that reset would delete the program, its Python (`.venv`), the history, `.git`, `.claude` or something outside the project, it refuses.
