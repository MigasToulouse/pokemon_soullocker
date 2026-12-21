# The run: `run_config.json`

`resources/run_data/run_config.json`, in the folder of the run, records everything init_run mode chose and generated. Box, gym_start, gym_finish and Encounters read it instead of asking again.

| Key | Contents |
|---|---|
| `created` | Date and time of the init_run run. |
| `game`, `game_name` | The base game: its key (e.g. `emerald`) and its display name. |
| `romhack_name` | The name of the romhack, as it was typed. `null` if the base game is played as it is. |
| `generations` | The generation chosen: the run includes every Pokémon up to it. |
| `players` | For each player: `name`, `gender`, and `image` (the trainer image's file). |
| `rules` | The clauses chosen in init_run. They don't change during the run. |
| `rules.tributes` | The tributes clause, `false` unless it was turned on. `true` if 3 pairs of each gym's team become tributes, banned from the later gyms. Runs of earlier versions have `winners_banned` instead, which isn't read: the clause counts as off. |
| `rules.childhood_friend` | The childhood friend clause, `false` unless it was turned on (only possible with the tributes clause). `true` if the starter pair can't be chosen as a tribute and is a joker in the draw. Runs of earlier versions may not have it: they count as `false`. |
| `rules.upper_cap` | `true` if the level cap is the highest level among each leader's Pokémon, `false` if it's the lowest. |
| `progress` | What the other modes keep up to date. |
| `progress.level_cap` | The level cap: the last one entered in Box mode, and the next leader's after each gym. `null` until box or gym_finish is used. |
| `progress.custom_cap` | `true` if the level cap was typed in Box mode and isn't the next leader's: Box offers it until the next gym, which sets it back to `false` (gym_finish). Runs of earlier versions may not have it: they count as `false`. |
| `progress.started` | The leader whose gym was started with gym_start and isn't finished, or `null`. A copy of what `gym_list.xlsx` says, kept up to date by gym_start, gym_finish, box and encounters, for the menu, which can't read Excel. Runs of earlier versions may not have it. |
| `progress.tributes` | The nicknames that are `Chosen` or `Random` in the Banned column of `gym_list.xlsx`, without repeating any. init_run writes it empty, and gym_finish updates it. Box only marks them if `rules.tributes` is `true`. |
| `leaders` | The leaders in the order they're fought, one per line: `number`, `name`, `levels` and `image` (the file in `sprites/leaders`). The Elite Four is one of them, with `number` `null`, its name in the game, its `members` and the `champion`. |

`levels` is the lowest and highest level among the leader's Pokémon, e.g. `{"min": 7, "max": 9}`, copied from `leaders_levels.json`. Box mode offers one of the next leader's as the default level cap, depending on `upper_cap`. In a romhack they're the base game's, and box says so. Changing them here only affects this run.

A run made by an earlier version, with another structure, can't be used: the modes say so and stop. end_run still works on it.

## Example

```json
{
  "created": "2026-12-18T22:34:27",
  "game": "soulsilver",
  "game_name": "SoulSilver",
  "romhack_name": null,
  "generations": 2,
  "players": [
    {"name": "Ana", "gender": "boy", "image": "soulsilver_trainer_boy.png"},
    {"name": "Beto", "gender": "girl", "image": "soulsilver_trainer_girl.png"}
  ],
  "rules": {
    "tributes": false,
    "childhood_friend": false,
    "upper_cap": true
  },
  "progress": {
    "level_cap": 17,
    "custom_cap": false,
    "tributes": ["Champ", "Ruby"],
    "started": null
  },
  "leaders": [
    {"number": 1, "name": "Falkner", "levels": {"min": 9, "max": 13}, "image": "gym1_falkner.png"},
    ...
    {"number": null, "name": "Elite Four", "levels": {"min": 40, "max": 50}, "image": "elite_four.png", "members": ["Will", "Koga", "Bruno", "Karen"], "champion": "Lance"},
    ...
  ]
}
```
