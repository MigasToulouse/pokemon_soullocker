# Reset mode

Removes the run so that `init_run` can start a new one. It deletes `resources` (with every downloaded image) and `output`, and touches nothing else.

## Steps

1. **Summary.** Shows the game, the players, the number of pairs and the number of images.
2. **Backup.** Asks if you want one (Enter = yes) and its name (Enter = the game's name, unless there's already one with that name from today).
3. **Confirmation.** Type `reset`. Anything else cancels, and nothing has changed until then.

## The backup

It's a folder such as `backups/20261217_Emerald_backup`, with:

- `run_data`: both lists and the run config
- `output`: every image made

It's a record to look back at. It leaves out the downloaded sprites, and the program can't restore it. Without a backup, **everything is deleted for good**.

## Special cases

- If there's nothing to remove, it says so and ends.
- It also works on a run whose `init_run` was interrupted, or one made by an earlier version.
- If a file is open in another program, it asks you to close it and tries again.
- If the paths in `config.json` have been edited so that reset would delete the program or something outside the project, it refuses.
