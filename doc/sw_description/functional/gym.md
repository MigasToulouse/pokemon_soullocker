# gym_start and gym_finish

A gym is played in two modes:

- **`gym_start`**, before the fight: chooses the team for a leader, saves it in `gym_list.xlsx` and draws it. No pair is tributed here.
- **`gym_finish`**, after the fight: asks which pairs died and, with the [tributes clause](init_run.md#the-optional-clauses), decides the tributed pairs. It marks them in `pokemon_list.xlsx`, `+` after the dead ones and `#` after the tributed ones, and finishes the gym.

`run_config.json` remembers which gym is started (`progress.started`): `gym_start` writes it and `gym_finish` clears it.

Only one gym can be started at a time (see the [state machine](overview.md#state-machine) of a run): `gym_start` won't start another leader's until `gym_finish` has finished the one there is. The other modes still work, so a run can end in the middle of a gym, but while one is started, `box`, `encounters` and the menu remind you:

```
The gym against Roxanne was started: use gym_finish after the fight.
```

## gym_start

**Needs:** a finished `init_run`, at least one pair that can be chosen and a leader whose gym isn't finished.

```mermaid
flowchart TD
    start(["gym_start"]) --> left{"Is there a leader<br/>not finished?"}
    left -->|no| stop1(["Stops: no leaders left"])
    left -->|yes| leader["1. Choose the leader"]
    leader --> other{"Another gym started<br/>and not finished?"}
    other -->|yes| stop3(["Stops: finish it first<br/>with gym_finish"])
    other -->|no| any{"Can any pair<br/>be chosen?"}
    any -->|no| stop2(["Stops: says why"])
    any -->|yes| team["2. Choose 1 to 6 pairs"]
    team --> valid{"Are they<br/>all valid?"}
    valid -->|"no: says why and<br/>keeps the valid ones"| team
    valid -->|yes| save["3. Save the team"]
    save --> draw["Draw the team, the level cap<br/>and the leader"]
    draw --> done(["Image in images/gyms"])
```

- **The leader is asked first** because, with the tributes clause, the pairs that can be chosen depend on it.
- **The team is saved before drawing,** so it isn't lost if the image fails.

### 1. The leader

Shows the leaders in the order they're fought, marking the one *started* and those *finished* (with a saved team). Answer with:

- the number (`5`), the name (`Norman`) or both (`5 Norman`)
- `E` for the Elite Four (`C` or `E` for the Champion Cup in Sword/Shield)
- Enter, for the gym that's started or else the next one: the first leader without a saved team

If a gym is started and not finished, only that leader can be chosen: choosing it again **replaces its team** (a wrong team, for example). Choosing a finished leader replaces its team too, and it's started again; the pairs tributed after it stay tributed (remove their `#` by hand to free them). Once every leader has a saved team, gym_start says so and stops. To repeat a leader then, empty its pairs in `gym_list.xlsx`, keeping the Leader column.

### 2. The team

Shows the nicknames that can be chosen, numbered, and asks for 1 to 6, separated by commas, in the order they'll be drawn. Each one can be its nickname or its number, mixed as you like: `3, Luna, 1`. Capitals don't matter. A nickname made only of digits, such as `7`, is read as that nickname, not as a number.

```
Available nicknames:

    1. Luna       3. Rocky
    2. Ruby       4. Solo

Team: 1 to 6 nicknames or numbers separated by ', ': 2, Luna
```

A pair can't be chosen if:

- it's dead or `MISSED`
- either Pokémon is missing
- it's tributed: its nickname ends with `#`, written by gym_finish with the [tributes clause](init_run.md#the-optional-clauses)

If some nicknames aren't valid, the program says why, keeps the valid ones and asks for the rest:

```
Team: 1 to 6 nicknames or numbers separated by ', ': Luna, Fallen, Solo, 9

  'Fallen' is dead.
  'Solo' has no Pokémon 2 yet. Fill it in pokemon_list.xlsx first.
  9 isn't one of the numbers: 1 to 4.

So far: Luna
Up to 5 more (Enter = continue with these):
```

If that would make more than 6, none of the new ones are added. If a dead or tributed pair and another one share a nickname, the one that can fight is used.

### 3. The result

1. The team is saved in the leader's rows of `gym_list.xlsx`, and the gym is started (`progress.started` in `run_config.json`).
2. The image is made: the team, the level cap from box mode (also one you typed yourself), and a banner with the leader and **Get Ready!** under the VS. Where the medal goes there's a Poké Ball covering it: the medal appears in gym_finish's image, once the gym is won. If box mode hasn't been used yet, there's no level cap.

| Leader | Image of gym_start | Image of gym_finish |
|---|---|---|
| A gym leader | `images/gyms/gym<number>_<name>_start.png` | `images/gyms/gym<number>_<name>_end.png` |
| The Elite Four | `images/gyms/elite_four_start.png` | `images/gyms/elite_four_end.png` |
| The Champion Cup (Sword/Shield) | `images/gyms/champion_cup_start.png` | `images/gyms/champion_cup_end.png` |

The Elite Four and the champion are one fight with one team. They come last, except in the [Johto games](games.md).

## gym_finish

**Needs:** a gym started with `gym_start`. Without one, it says so and stops.

```mermaid
flowchart TD
    start(["gym_finish"]) --> started{"Is a gym<br/>started?"}
    started -->|no| stop(["Stops: use gym_start"])
    started -->|yes| deaths["1. Which pairs died?<br/>(Enter = none)"]
    deaths --> clause{"Tributes<br/>clause?"}
    clause -->|yes| tributes["2. The tributed pairs: chosen<br/>and drawn, deaths first"]
    clause -->|no| image
    tributes --> image["3. The image of how it ended:<br/>the _end image in images/gyms"]
    image --> save["4. Mark them in pokemon_list.xlsx:<br/>+ dead, # tributed"]
    save --> cap["Gym finished<br/>Level cap: the next leader's"]
```

### 1. The deaths

Shows the leader and its team, numbered, and asks which pairs died in the fight, separated by commas: their nicknames or their numbers, as in gym_start. Enter means none. Only pairs of the team that are still alive are accepted; with a wrong one, the program says why and asks for them all again.

```
    1. Luna     2. Ruby     3. Rocky

Deaths: nicknames or numbers separated by ', ' (Enter = no deaths): 3
```

A pair of the team already marked dead in `pokemon_list.xlsx` (by hand, before gym_finish) counts as a death without being asked.

### 2. The tributes

Only with the tributes clause. Three pairs of the team are tributed: they can't fight any later leader, and box draws them in gold. Every death takes the place of one, the chosen ones first:

| Deaths | Chosen by the players | Drawn at random |
|---|---|---|
| 0 | 2: one by each player | 1, from the rest of the team |
| 1 | 1, chosen by the player whose Pokémon didn't die | 1 |
| 2 | none | 1 |
| 3 or more | none | none |

In order, by deaths:

- **0:** each player chooses a tribute, then the draw.
- **1:** gym_finish asks whose Pokémon died, then the other player chooses a tribute, then the draw. If both Pokémon of the pair fainted, answer `both`: you choose it together.
- **2:** nothing is asked: only the draw.
- **3 or more:** no tributes.

```
    1. Xenir     2. Leah     3. both

Whose Pokémon died? Name or number: 2
```

Before each choice, the pairs that can be chosen are shown numbered again, so each player types a nickname or a number. The chosen ones must be pairs of the team that are still alive; a wrong one is asked again. The draw is among the living pairs of the team that weren't chosen. With a small team there may be fewer: a team of 1 gives only the pair chosen by the first player.

The draw takes a moment: in the terminal, the names of the pool go round, slower and slower, until it stops on one.

```
================== THE DRAW ==================
In the draw: Luna, Ruby, Rocky

    >>>  Rocky  <<<

  *** Rocky is the random tribute! ***
==============================================
```

With the **childhood friend clause**, the starter pair (at the location `Starter`) can't be chosen, and it takes part in the draw as a **joker**: if the draw falls on it, there's no random tribute that time, and the starter can fight the next leader. When that happens, gym_finish celebrates it:

```
  *** Lucky! The draw fell on Onyx, your childhood friend. No random tribute! ***
```

It's never tributed, but it can die like any other pair: its death counts as one, and a dead starter is no joker.

### 3. The image of how the gym ended

The same image as gym_start's, but the leader is in greyscale with **Victory!** across it, in solid gold so it reads well. The team is as it ended: the dead pairs in red under a tombstone, the tributed ones in gold under the trophy, and the rest as they were. With the tributes clause, a band at the bottom has the heading **Tributes**, underlined, and below it who tributed each pair and the random one:

```
Tributes
Ana: Luna
Beto: Ruby
Random: Rocky
```

With one death, there's only the line of the player who chose (`Xenir: Ruby`), or `Both players: Ruby` if both Pokémon died. If the draw falls on the childhood friend, its line is `Random: Onyx, the childhood friend. No tribute!`. If no pair was tributed, the band has only **No tributes!**, underlined. Without the clause there's no band.

It's made before anything is written: if it can't be made, nothing has changed, and gym_finish can be used again.

### 4. The marks

1. The marks are written at the end of the nicknames in `pokemon_list.xlsx`, the only file with them:

   | Mark | Meaning |
   |---|---|
   | `+` | Died in the fight (`Rocky+`) |
   | `#` | Tributed: chosen by the players or drawn (`Rocky#`) |

   Each goes to the row of that nickname that can still fight. A tributed pair that dies later gets both: `Rocky#+`, drawn as dead. Nothing is written for the joker or the pairs that can fight again. To free a tributed pair, remove its `#`.
2. The gym is finished: `progress.started` is cleared in `run_config.json`.
3. The level cap becomes the next leader's, which box suggests from then on: the gym has been fought. After the last leader, it stays as it was.

If the started team was emptied in `gym_list.xlsx` by hand, gym_finish says so, clears the started gym and stops: start it again with gym_start.
