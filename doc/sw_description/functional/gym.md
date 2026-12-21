# Gym mode

Chooses the team for a leader, saves it in `gym_list.xlsx` and draws it.

**Needs:** a finished `init_run`, at least one pair that can be chosen and a leader without a team.

## Flow

```mermaid
flowchart TD
    start(["gym"]) --> left{"Is there a leader<br/>without a team?"}
    left -->|no| stop1(["Stops: no leaders left"])
    left -->|yes| leader["1. Choose the leader"]
    leader --> any{"Can any pair<br/>be chosen?"}
    any -->|no| stop2(["Stops: says why"])
    any -->|yes| team["2. Choose 1 to 6 pairs"]
    team --> valid{"Are they<br/>all valid?"}
    valid -->|"no: says why and<br/>keeps the valid ones"| team
    valid -->|yes| save["3. Save the team<br/>and the winners"]
    save --> draw["Draw the team, the level cap<br/>and the leader"]
    draw --> done(["Image in images/gyms"])
```

- **The leader is asked first** because, with the winners clause, the pairs that can be chosen depend on it.
- **The team is saved before drawing,** so it isn't lost if the image fails.

## 1. The leader

Shows the leaders in the order they're fought, marking those with a saved team. Answer with:

- the number (`5`), the name (`Norman`) or both (`5 Norman`)
- `E` for the Elite Four (`C` or `E` for the Champion Cup in Sword/Shield)
- Enter, for the next one: the first leader without a team

Choosing a leader that already has a team **replaces it**. Once every leader has one, gym mode says so and stops. To repeat a leader then, empty its pairs in `gym_list.xlsx`, keeping the Leader column.

## 2. The team

Shows the nicknames that can be chosen and asks for 1 to 6, separated by commas, in the order they'll be drawn. Capitals don't matter.

A pair can't be chosen if:

- it's dead or `MISSED`
- either Pokémon is missing
- only with the [winners clause](init_run.md#the-optional-clauses): it's in **another** leader's team. The chosen leader's own team doesn't count, as it's being replaced. With the childhood friend clause too, the starter pair (at the location `Starter`) can always be chosen.

If some nicknames aren't valid, the program says why, keeps the valid ones and asks for the rest:

```
Team: 1 to 6 nicknames separated by ', ': Luna, Fallen, Solo

  'Fallen' is dead.
  'Solo' has no Pokémon 2 yet. Fill it in pokemon_list.xlsx first.

So far: Luna
Up to 5 more (Enter = continue with these):
```

If that would make more than 6, none of the new ones are added. If a dead pair and a living one share a nickname, the living one is used.

## 3. The result

1. The team is saved in the leader's rows of `gym_list.xlsx`.
2. The list of winners is updated, without the starter pair with the childhood friend clause. It's always worked out from `gym_list.xlsx`, so emptying a team by hand also removes its winners the next time a team is saved.
3. The image is made: the team, the level cap from box mode (also one you typed yourself), and a banner with the leader and their medal. If box mode hasn't been used yet, there's no level cap.
4. The level cap becomes the next leader's, which box suggests from then on: the gym has been fought. After the last leader, it stays as it was.

| Leader | Image |
|---|---|
| A gym leader | `images/gyms/gym<number>_<name>.png` |
| The Elite Four | `images/gyms/elite_four.png` |
| The Champion Cup (Sword/Shield) | `images/gyms/champion_cup.png` |

The Elite Four and the champion are one fight with one team. They come last, except in the [Johto games](games.md).
