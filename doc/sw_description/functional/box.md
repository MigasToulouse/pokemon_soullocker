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

## Forms

Before the level cap, box asks for what the Pokémon cells don't say, and writes the answer in `pokemon_list.xlsx`, so it's asked only once:

- **Gender,** for a Pokémon whose female looks different (Pikachu, Torchic, Eevee...) without `-f` or `-m`. Type `f` or `m`.
- **Regional form,** for a Pokémon that has one in the game (Meowth in Sword: Alolan or Galarian) without its mark. Type its number or its name; Enter is the original form, which has no mark, so the run remembers it (`progress.original_forms` of [run_config.json](../technical/run-config.md)) and doesn't ask again for that Pokémon of that pair.

```
Ana's Pokémon of Coin is Meowth. Which form?
    1. Original
    2. Alolan
    3. Galarian
Form (Enter = original): 3

Beto's Pokémon of Spark is Pikachu, whose female looks different.
Female or male? (f/m): f

Written in pokemon_list.xlsx: Meowth-g, Pikachu-f*
```

Only the regions whose forms can be caught in the game are asked: Alola's in Sun, Moon, Ultra Sun and Ultra Moon; Alola's and Galar's in Sword and Shield; all four in Scarlet and Violet (`regional_forms` in [games.json](../technical/game-data.md#gamesjson)), and all of them in a romhack. Which Pokémon have them is in [pokemon_forms.json](../technical/game-data.md#pokemon_formsjson). init_run has already downloaded their images, so box doesn't download them. The marks are explained in [Lists](lists.md#marks).

## What is drawn

- With the [soul overdrive clause](rules.md#the-soul-overdrive-clause), before asking for the level cap, it adds `^` to the pairs that have come into soul overdrive, and says why.
- Dead, missed, tributed, soul overdrive, shiny and unknown Pokémon: see [Images](images.md).
- The pairs are in the order of the list, except the [static encounters](rules.md#static-encounters-and-shinies-kept-apart) (<code>&#124;</code>), which come after the others, and then the shinies kept apart (`~`), last. The list itself isn't changed.
- Rows without a nickname are left out, and the program says how many.
