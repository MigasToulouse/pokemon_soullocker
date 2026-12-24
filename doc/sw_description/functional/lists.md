# The Excel lists

A run has two lists, in `resources/run_data`, inside the [folder of the run](init_run.md#questions). `init_run` creates both. Only the first sheet of each is read, and its first row holds the headers.

## pokemon_list.xlsx: the pairs

You fill in this one. It has a row for each pair:

| Pokemon 1 | Nickname | Pokemon 2 | Location |
|---|---|---|---|
| Pokémon of player 1 | The pair's nickname | Pokémon of player 2 | Where they were caught |

`init_run` writes the Location column, with every place of the game where Pokémon can be obtained (wild, gift or trade), in play order. You can add rows, for example for a second gift in the same place.

In the rows with a location, both Pokémon cells have a **drop-down list** with every Pokémon of the run in alphabetical order. You can also type something that isn't in it, such as `Onix*` or `Rotom-Wash`. The names are in a hidden sheet called `Pokemon`, only to keep the list tidy: nothing is protected, so you can unhide it in Excel (right-click on the tab of the list, Unhide) and add or change names. The list must stay the first sheet.

**Everything is plain text.** The program writes every cell as text, and reads each one as it's written: a formula (anything starting with `=`) isn't calculated, so a nickname such as `=1+1` is drawn as `=1+1`.

### Marks

| You write | Where | Meaning |
|---|---|---|
| `Onix*` | Pokémon | Shiny |
| `Pikachu-f`, `Meowstic-m` | Pokémon | Female or male: its own image. Only for Pokémon whose female and male look different: with the others it changes nothing. With both marks, `Pikachu-f*`. Box [asks for it](box.md#forms) when it's missing, and writes it. `Nidoran-f` and `Nidoran-m` are the two Nidoran, as `Nidoran♀` and `Nidoran♂`. |
| `Meowth-g`, `Diglett-a` | Pokémon | Regional form: `-a` Alola, `-g` Galar, `-h` Hisui, `-p` Paldea, in capitals or not. It goes before the other marks: `Meowth-g-f*`. The drop-down list only has the species, so type it, or let box [ask for it](box.md#forms). PokeAPI's own name (`Diglett-Alola`) works too. |
| `?`, or nothing | Pokémon | Not caught yet |
| `Kaladink+` | Nickname | The pair is dead. The `+` isn't shown. |
| `Kaladink#` | Nickname | The pair is tributed ([tributes clause](rules.md#the-tributes-clause)): it can't fight any more leaders. gym_finish writes it. If it dies later, `Kaladink#+`. The `#` isn't shown. |
| `Kaladink^` | Nickname | The pair is in soul overdrive ([soul overdrive clause](rules.md#the-soul-overdrive-clause)): never tributed, so `Kaladink^#` can fight. The program writes it, and you can too; only you remove it. If it dies, `Kaladink^+`. The `^` isn't shown. |
| `MISSED` | Nickname, exactly like this, in capitals | Missed encounter |
| <code>Zzz&#124;</code> | Nickname | A static encounter, in a row you add. It isn't an encounter left, and the box draws it after the other pairs, before the shinies kept apart. Like any other pair, it can fight and go into soul overdrive (<code>Zzz&#124;^</code>). The <code>&#124;</code> isn't shown. |
| `Gleam~` | Nickname | A shiny kept apart, in a row you add, that can replace any pair that isn't dead. One Pokémon cell is enough. It's always drawn shiny, even without `*`, with its nickname in rainbow letters, and only in the box, last. It can't fight and doesn't go into soul overdrive until the players remove the `~` to replace a pair. The `~` isn't shown. |
| nothing | Nickname | The row only appears in encounters mode |

The same rules are written as hints to the right of the list. `Unown` is an ordinary Pokémon, always drawn as the letter A.

### What each mode does with a row

| Row | box | gym_start | encounters |
|---|---|---|---|
| Both Pokémon and a nickname | Drawn | Can be chosen | – |
| One or both Pokémon missing, with a nickname | Drawn, with Unown "?" | Can't be chosen | Drawn, with a blank |
| One or both Pokémon missing, without a nickname | – | – | Drawn, with a blank |
| Both Pokémon, without a nickname | – | – | – |
| Dead, with both Pokémon | Drawn in grey | Can't be chosen | – |
| Dead, with a Pokémon missing | Drawn in grey, with Unown "?" | Can't be chosen | Drawn, with a blank |
| `MISSED` | Drawn with the balloon | Can't be chosen | – |
| <code>&#124;</code> (static) | Drawn after the others, before `~` | Like any other | – |
| `~` (shiny kept apart) | Drawn last, always shiny | Can't be chosen | – |

Completely empty rows are ignored.

## gym_list.xlsx: the teams

gym_start fills in this one. It has the same columns plus **Leader**, with 6 rows for each leader in the order they're fought.

- A leader **has a saved team** if any of its rows has a nickname. Which gym is started isn't here, but in `run_config.json`.
- gym_start writes in the leader's rows and never adds any, so **don't delete rows** or change the Leader column.
- To remove a team, empty its pairs and keep the Leader column.
- The rows are a copy made when the team was saved. What happens to a pair afterwards, death or tribute, is only marked in `pokemon_list.xlsx`.
- Lists made by a version with a **Banned** column keep it, but it isn't read any more: delete it if you want.
