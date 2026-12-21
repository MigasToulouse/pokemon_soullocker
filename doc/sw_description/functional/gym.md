# gym_start and gym_finish

A gym is played in two modes:

- **`gym_start`**, before the fight: chooses the team for a leader, saves it in `gym_list.xlsx` and draws it. Nothing is banned here.
- **`gym_finish`**, after the fight: asks which pairs died and, with the [tributes clause](init_run.md#the-optional-clauses), decides the tributes. It writes the result in `gym_list.xlsx`, which finishes the gym.

Only one gym can be started at a time: `gym_start` won't start another leader's until `gym_finish` has finished the one there is. The other modes still work, so a run can end in the middle of a gym, but while one is started, `box`, `encounters` and the menu remind you:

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

Shows the leaders in the order they're fought, marking those *started* (team saved, not finished) and *finished*. Answer with:

- the number (`5`), the name (`Norman`) or both (`5 Norman`)
- `E` for the Elite Four (`C` or `E` for the Champion Cup in Sword/Shield)
- Enter, for the gym that's started or else the next one: the first leader not finished

If a gym is started and not finished, only that leader can be chosen: choosing it again **replaces its team** (a wrong team, for example). Choosing a finished leader replaces its team too, and its result is emptied: it's started again. Once every leader is finished, gym_start says so and stops. To repeat a leader then, empty its pairs in `gym_list.xlsx`, keeping the Leader column.

### 2. The team

Shows the nicknames that can be chosen and asks for 1 to 6, separated by commas, in the order they'll be drawn. Capitals don't matter.

A pair can't be chosen if:

- it's dead or `MISSED`
- either Pokémon is missing
- only with the [tributes clause](init_run.md#the-optional-clauses): it was a tribute of **another** leader. The chosen leader's own tributes don't count, as its result is being replaced.

If some nicknames aren't valid, the program says why, keeps the valid ones and asks for the rest:

```
Team: 1 to 6 nicknames separated by ', ': Luna, Fallen, Solo

  'Fallen' is dead.
  'Solo' has no Pokémon 2 yet. Fill it in pokemon_list.xlsx first.

So far: Luna
Up to 5 more (Enter = continue with these):
```

If that would make more than 6, none of the new ones are added. If a dead pair and a living one share a nickname, the living one is used.

### 3. The result

1. The team is saved in the leader's rows of `gym_list.xlsx`, with the Banned column empty: the gym is started.
2. The image is made: the team, the level cap from box mode (also one you typed yourself), and a banner with the leader and their medal. If box mode hasn't been used yet, there's no level cap.

| Leader | Image |
|---|---|
| A gym leader | `images/gyms/gym<number>_<name>.png` |
| The Elite Four | `images/gyms/elite_four.png` |
| The Champion Cup (Sword/Shield) | `images/gyms/champion_cup.png` |

The Elite Four and the champion are one fight with one team. They come last, except in the [Johto games](games.md).

## gym_finish

**Needs:** a gym started with `gym_start`. Without one, it says so and stops.

```mermaid
flowchart TD
    start(["gym_finish"]) --> started{"Is a gym<br/>started?"}
    started -->|no| stop(["Stops: use gym_start"])
    started -->|yes| deaths["1. Which pairs died?<br/>(Enter = none)"]
    deaths --> mark["Mark them dead<br/>in pokemon_list.xlsx"]
    mark --> clause{"Tributes<br/>clause?"}
    clause -->|yes| tributes["2. The tributes: chosen<br/>and drawn, deaths first"]
    clause -->|no| save
    tributes --> save["3. Save the result<br/>in gym_list.xlsx"]
    save --> cap["Level cap: the next leader's"]
```

### 1. The deaths

Shows the leader and its team, and asks which pairs died in the fight, separated by commas. Enter means none. Only nicknames of the team that are still alive are accepted; with a wrong one, the program says why and asks for them all again. Each one gets the dead mark (`+`) in `pokemon_list.xlsx`.

A pair of the team already marked dead in `pokemon_list.xlsx` (by hand, before gym_finish) counts as a death without being asked.

### 2. The tributes

Only with the tributes clause. Three pairs of the team become tributes: they can't fight any later leader, and box draws them in gold. Every death takes the place of one, the chosen ones first:

| Deaths | Chosen by the players | Drawn at random |
|---|---|---|
| 0 | 2: one by each player | 1, from the rest of the team |
| 1 | 1, chosen by both | 1 |
| 2 | none | 1 |
| 3 or more | none | none |

The chosen ones must be pairs of the team that are still alive; a wrong one is asked again. The draw is among the living pairs of the team that weren't chosen. With a small team there may be fewer: a team of 1 gives only the pair chosen by the first player.

With the **childhood friend clause**, the starter pair (at the location `Starter`) can't be chosen, and it takes part in the draw as a **joker**: if the draw falls on it, there's no random tribute that time, and the starter can fight the next leader. A dead starter is no joker.

### 3. The result in the lists

1. The Banned column of the leader's rows in `gym_list.xlsx` says what happened to each pair, which finishes the gym:

   | Banned | Meaning |
   |---|---|
   | `Dead` | Died in the fight |
   | `Chosen` | Tribute chosen by the players |
   | `Random` | Tribute drawn at random |
   | `Joker` | The starter, drawn with the childhood friend clause: no tribute |
   | `No` | Nothing: it can fight again |

2. With the tributes clause, the list of tributes is updated in `run_config.json` for box mode. It's always worked out from `gym_list.xlsx`, which is the source of truth.
3. The level cap becomes the next leader's, which box suggests from then on: the gym has been fought. After the last leader, it stays as it was.
