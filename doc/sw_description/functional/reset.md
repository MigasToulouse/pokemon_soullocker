# Reset mode

Removes a run. It deletes its folder, `<name>_run_generated`, and nothing else unless you ask for it. With several runs, it removes the active one: use [switch_run](switch_run.md) before to choose another.

## Steps

1. **Summary.** Shows the base game, the romhack, the players, the number of pairs and the number of images. If you've put something of yours in the folder of the run, it lists it too.
2. **Backup.** Asks if you want one (Enter = yes) and its name (Enter = the romhack's name or, without one, the base game's, unless there's already one with that name from today).
3. **Downloaded Pokémon.** If there's a `shared_sprites` folder, asks if you want to delete it too (Enter = no). Every run uses those images: if you keep them, the next run is ready sooner, and if you delete them, they're downloaded again when they're needed.
4. **Confirmation.** Type `reset`. Anything else cancels, and nothing has changed until then.

## The backup

It's a folder such as `backups/20261217_Emerald_backup` (date, name and `_backup`), with:

- `run_data`: both lists and the run config
- `images`: every image made
- Anything else you've put in the folder of the run, outside `resources`

It's a record to look back at. It leaves out the downloaded sprites, and the program can't restore it. Without a backup, **everything is deleted for good**.

## Special cases

- Without a run, it says so and only offers to delete the downloaded Pokémon, if there are any.
- It also works on a run whose `init_run` was interrupted, or one whose `run_config.json` can't be read.
- If a file is open in another program, it asks you to close it and tries again.
- If the paths in `config.json` have been edited so that reset would delete the program or something outside the project, it refuses.
