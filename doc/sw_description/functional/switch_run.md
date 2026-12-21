# switch_run mode

Chooses the **active run**: the one that `box`, `gym_start`, `gym_finish`, `encounters` and `end_run` work on. It's only needed with several runs in the project.

## How to use it

- **`switch_run`** shows the runs, the active one first, and asks which one to use. Type its number or its name. Enter keeps the active one.
- **`switch_run radical red`** changes to that run without asking. It also shows the list first.

```
Runs in this project:

    1 - Emerald: Emerald, Ana / Beto   <- active
    2 - Radical Red: FireRed, Ana / Carla

Which one do you want to use? Number or name (Enter = Emerald):
```

Each line has the name of the run, its base game and its players, or *not finished* if `init_run` was interrupted.

**The name** can be written in capitals or not, with spaces or `_`. Part of it is enough if only one run has it. If it doesn't match any, or could be several, nothing changes.

## Which run is active

- With only one run, always that one.
- A new run becomes the active one.
- With several, the other modes say which one they're using before they start.
- If the active run is removed and there are still several, the modes stop until you choose one.

It's remembered in the file `.active_run`, in the project folder.
