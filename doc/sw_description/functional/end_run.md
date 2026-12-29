# end_run mode

Ends a run: makes its summary image, keeps its lists, images and videos in the history if you want, and removes it. It deletes its folder, `<name>_run_generated`, and nothing else unless you ask for it. With several runs, it ends the active one: use [switch_run](switch_run.md) before to choose another.

## Steps

1. **The run.** Shows the base game, the romhack, the players, the number of pairs and the number of images, and of videos if there are any in `videos`. If you've put something else of yours in the folder of the run, it lists it too.
2. **Summary.** Makes `images/summary.png`: every gym image of the run, in the order the leaders were fought (the images of `images/gyms/`: for each gym, its defeats first, then how it ended, made by gym_finish, or its team, made by gym_start, if it wasn't finished), under the name of the game, the players, the start date (the day of `init_run`) and the end date (the day of `end_run`). Without gym images, it isn't made.
3. **History.** Asks if you want to keep the lists, images and videos (Enter = yes) and with what name, of up to 50 characters (Enter = the romhack's name or, without one, the base game's, unless there's already one with that name from today).
4. **Downloaded Pokémon.** If there's a `shared_sprites` folder, asks if you want to delete it too (Enter = no). Every run uses those images: if you keep them, the next run is ready sooner, and if you delete them, they're downloaded again when they're needed.
5. **Confirmation.** Type `end_run`. Anything else cancels, and nothing but `summary.png` has changed until then.

## The history

Each run you keep is a folder such as `history/20261217_Emerald_history` (date, name and `_history`), with:

- `run_data`: both lists and the run config
- `images`: every image made, `summary.png` included
- `videos`: the recordings you put there
- Anything else you've put in the folder of the run, outside `resources`

**It's only to look back at:** you can't go on playing from it. The downloaded sprites aren't in it, and the program never reads it. If you don't keep the run, **everything is deleted for good**, `summary.png` and the videos too: before the confirmation, end_run names them, so you can copy them.

## The summary image

The gyms are in rows of up to 5, all at the same scale, so that a smaller team is a shorter image: the tallest is 850 pixels high. The last row is centred. A leader whose team was never saved with `gym_start` isn't in it. The size, the number in each row and the gap between them are in the style of `config.json` (`summary_h`, `summary_columns`, `summary_gap`). It's made by `app/rendering/summary.py`, the place for the statistics of a run in the future.

## Special cases

- Without a run, it says so and only offers to delete the downloaded Pokémon, if there are any.
- It also works on a run whose `init_run` was interrupted, or one whose `run_config.json` can't be read: then there's no summary.
- If the run was the one chosen with `init_run` or `switch_run`, `.active_run` is deleted too, as it would name a run that isn't there. If it names another run, it's left as it is.
- If a file is open in another program, it asks you to close it and tries again.
- If the paths in `config.json` have been edited so that end_run would delete the program, its Python (`.venv`), the history, `.git`, `.claude` or something outside the project, it refuses.
