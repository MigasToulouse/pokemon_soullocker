# Box mode

Draws every pair with a nickname, alive or dead, in `images/box.png`, with the name of the game and the level cap across the top.

**Needs:** a finished `init_run` and at least one row with a nickname.

## The level cap

It's a whole number from 1 to 100. Press Enter to accept the suggestion, which is the first of these that exists:

1. **Your own level cap,** if you typed one that isn't the next leader's: it's kept until the next gym.
2. The level of the **next leader**, which is the first one whose gym isn't finished. It's their highest level or their lowest, as chosen in `init_run`.
3. The last level cap used, once every gym is finished.

```
Lvl cap (1 to 100, Enter = 17, Bugsy's highest lvl):
```

In a romhack, the levels known are the **base game's**, and the question says so. Check the level before you accept it, as the romhack may have changed it. For example, in Radical Red, based on FireRed:

```
Lvl cap (1 to 100, Enter = 14, Brock's highest base game lvl):
```

The answer is saved, and gym_start shows it too. gym_start never asks for it.

**Your own level cap lasts until the next gym.** For example, after the first gym you type `12`: every box from then on suggests 12, and the image of the second gym shows it too. Once that gym is finished with gym_finish, the level cap goes back to the next leader's, and box suggests it again.

The Elite Four's levels include the champion's, except in Black/White, where Alder is only fought after the story. To correct a level for this run only, edit `levels` in [run_config.json](../technical/run-config.md).

## What is drawn

- With the [tributes clause](init_run.md#the-optional-clauses): the tributed pairs (`#` after the nickname), out of the later gyms, are golden, with a medal above the nickname. A tributed pair that died (`#+`) is drawn as dead.
- Dead, missed, shiny and unknown Pokémon: see [Images](images.md).
- Rows without a nickname are left out, and the program says how many.
