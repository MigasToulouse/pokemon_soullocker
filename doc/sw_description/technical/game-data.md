# Game data

The four files in `app/static/data` come with the program.

## games.json

`app/static/data/games.json` has one entry for each of the 34 supported games, with everything init_run mode needs for it. Emerald, for example:

```json
"emerald": {
  "name": "Emerald", "generation": 3,
  "boy": "brendan", "girl": "may",
  "trainer_tags": ["gen3", "gen3rs"],
  "gyms": [
    {"name": "Roxanne", "medal": "badges/17"},
    ...
    {"name": "Juan", "medal": "badges/24"}
  ],
  "elite_four": ["Sidney", "Phoebe", "Glacia", "Drake"], "champion": "Wallace",
  "route_file": "em", "league_file": "em"
}
```

Paired versions only say what's different: `"sapphire": {"same_as": "ruby", "name": "Sapphire", "route_file": "saph"}`.

| Field | Meaning |
|---|---|
| `name` | The name shown to the user. |
| `same_as` | Another game whose data this one has, except for the fields written here. That game can't have a `same_as` itself. |
| `boy` / `girl` | The main character for each gender (the Pokémon Showdown sprite name). |
| `generation` | The generation of the Pokémon that can be caught in the game. Remakes have the original game's: FireRed/LeafGreen 1, HeartGold/SoulSilver 2, Omega Ruby/Alpha Sapphire 3, Brilliant Diamond/Shining Pearl 4. This is only the **default** offered in init_run mode; the players choose how many generations their run includes. |
| `trainer_tags` | Pokémon Showdown sprite variants, tried in order, so the trainers and leaders match the game's art style. These are not generations. |
| `renders` | `true` in the games with 3D characters (X/Y and later, including Omega Ruby/Alpha Sapphire and Brilliant Diamond/Shining Pearl): trainers and leaders use 3D renders instead of sprites. |
| `maps` | The game's maps in `region_maps.json`. All have one; without it, only the list of encounters is made. |
| `map_places` | Locations that in this game are in another place of the map, e.g. Platinum's Starter, or in none (`null`). |
| `map_grey` | What the map shows but this game doesn't have, which is drawn in grey. It has its `places` (from `areas`, or a whole map) and `only_in`, the games that do have them, named below the map. One of each pair of versions is enough, e.g. `firered` without `leafgreen`. So games with small differences can share a map. |
| `route_file`, `league_file` | The game's files in the Nuzlocke Tracker data. Only used to make the data files again. |
| `level_fixes` | Levels, `[min, max]`, that replace the wrong or unsuitable ones in that data. |
| `gyms` | The gyms in order: gym 1 first. Each has the leader's `name` and the image of its `medal` in the PokeAPI sprites. `sprites` lists several trainers to put in one image, e.g. Black/White's Cilan, Chili & Cress. |
| `elite_four`, `champion` | The trainers combined into the Elite Four image. |
| `elite_four_after` | Only in Gold, Silver, Crystal, HeartGold and SoulSilver: the gym the Elite Four comes after (8). Otherwise it comes after the last gym. |
| `elite_four_name` | Only in Sword/Shield: what the game calls the Elite Four (`Champion Cup`). It's the name shown in gym_start, its image and `gym_list.xlsx`, and the one used in `leaders_levels.json`. |

## leaders_levels.json and location_encounters.json

The game's key (`emerald`) also finds its entry in the other two files in `app/static/data`. If one of those two is missing, init_run mode downloads the data and makes it again for every game, right after the questions. If it can't, it stops without creating a run.

| File | Contents |
|---|---|
| `leaders_levels.json` | The lowest and highest level among each leader's Pokémon, e.g. `"Roxanne": {"min": 12, "max": 15}`. The Elite Four is one leader and includes the champion, except in Black/White, where Alder is only fought after the story. |
| `location_encounters.json` | The locations where Pokémon can be obtained (wild, gift or trade), in play order. Made with the Nuzlocke Tracker data, with some misspellings corrected. |

## region_maps.json

Where each location is on the region maps, for [encounters mode](../functional/encounters.md#the-map). The positions come from the maps of [Serebii](https://www.serebii.net/pokearth/), with some corrected. Alola's map is [FrontierNav](https://frontiernav.net/)'s. The images do too, and are in `app/static/maps`. Paldea's areas were drawn by hand, around the trainers Serebii places in each. It can't be made again like the other two: restore it from the repository if it's missing.

| Field | Meaning |
|---|---|
| `image` | The map's file, in `app/static/maps`, without `.png`. Kanto and the Sevii Islands are parts of the same one. |
| `crop` | The part of the image that's drawn: `[left, top, right, bottom]`. |
| `smooth` | `true` if it's enlarged smoothly, for maps that aren't pixel art (Galar). |
| `below` | `true` if it's drawn under the previous map and not beside it (the Crown Tundra, Poni and Ula'ula). |
| `areas` | Each place, as rectangles (`[left, top, right, bottom]`) or polygons (`[x1, y1, x2, y2...]`), in pixels of the whole image. |
| `inside` | Locations that aren't drawn on the map, and the place of `areas` where their entrance is, e.g. `"Petalburg Woods": "Route 104"`. |
| `hints` | Optional. How to get to a location of `inside` that isn't really there, e.g. the Nature Preserve. It's written below the map when that location is left. |

The names are compared without capitals, spaces or symbols. The first of the game's maps that has the location is used.

## Games with special handling

- **Sun/Moon and Ultra Sun/Ultra Moon** have no gyms. Their "gyms" are the four island kahunas.
- **Sword/Shield** has no Elite Four. Its `elite_four` holds the Champion Cup opponents, the champion is Leon, and `elite_four_name` is Champion Cup.

The Johto games use `elite_four_after`. [Games](../functional/games.md) explains what each case means for the players.

## Adding a game

1. Add its entry to `games.json`, with `same_as` if it's a paired version, `route_file` and `league_file`.
2. Add its levels and locations to the other two files. The leaders' names must be the same as in `gyms` and `elite_four_name`. If both files are deleted, `init_run` makes them again for every game. Use `level_fixes` where the source is wrong.
3. For the map of encounters mode, add `maps` to its entry, and to `region_maps.json` the locations that aren't there yet. A new region also needs its image in `app/static/maps`.
