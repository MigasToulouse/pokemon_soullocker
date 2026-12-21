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
| `Pikachu-f`, `Meowstic-m` | Pokémon | Female or male: its own image, if it looks different. With both marks, `Pikachu-f*`. `Nidoran-f` and `Nidoran-m` are the two Nidoran, as `Nidoran♀` and `Nidoran♂`. |
| `Meowth-g`, `Diglett-a` | Pokémon | Regional form: `-a` Alola, `-g` Galar, `-h` Hisui, `-p` Paldea, in capitals or not. It goes before the other marks: `Meowth-g-f*`. The drop-down list only has the species, so type it. PokeAPI's own name (`Diglett-Alola`) works too. |
| `?`, or nothing | Pokémon | Not caught yet |
| `Kaladink+` | Nickname | The pair is dead. The `+` isn't shown. |
| `MISSED` | Nickname, exactly like this, in capitals | Missed encounter |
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

Completely empty rows are ignored.

## gym_list.xlsx: the teams

gym_start and gym_finish fill in this one. It has the same columns plus **Leader**, with 6 rows for each leader in the order they're fought, and **Banned**, the result of the gym.

- A leader's gym is **started** if any of its rows has a nickname, and **finished** once every pair of its team has a value in Banned: `Dead`, `Chosen`, `Random`, `Joker` or `No` (see [gym_finish](gym.md#3-the-result-in-the-lists)).
- gym_start writes the team in the leader's rows and empties Banned; gym_finish writes Banned. Neither adds rows, so **don't delete rows** or change the Leader column.
- To remove a team, empty its pairs and keep the Leader column.
- The pairs `Chosen` or `Random` are the **tributes**. That only matters with the [tributes clause](init_run.md#the-optional-clauses).
- Lists made by earlier versions have no Banned header: gym_finish adds it.
- The rows are a copy made when the team was saved. gym_finish marks the deaths in `pokemon_list.xlsx` too; a pair that dies later only changes there.
