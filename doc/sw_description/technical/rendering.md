# Rendering

Box, gym_start, gym_finish and encounters all call `rendering.render()` for their table. Only what they give it changes.

```mermaid
flowchart TD
    box["box<br/>rows (# = tributed, in gold;<br/>^ = soul overdrive), level cap"]
    gym["gym_start<br/>team, level cap, leader"]
    finish["gym_finish<br/>team with ^, + and #, level cap,<br/>leader, notes (tributes)"]
    enc["encounters<br/>rows left, unknown ones blank"]

    box & gym & finish & enc --> render["rendering/table.py<br/>render()"]
    render --> layout["Split into blocks of 10<br/>and work out the size"]
    layout --> bg["Grass background<br/>background.py"]
    bg --> cards["Strip with the game and the level cap,<br/>headers and row cards"]
    cards --> fetch["Download any<br/>missing Pokémon"]
    fetch --> cells["Draw each row:<br/>Pokémon, nickname, location"]
    cells --> isgym{"Is there<br/>a leader?"}
    isgym -->|yes| banner["VS banner with the leader and the medal, vs_banner.py:<br/>a Poké Ball over the medal and Get Ready! (gym_start),<br/>or the medal and the leader in grey with Victory! (gym_finish, won=True)"]
    isgym -->|no| notes
    banner --> notes{"Are there<br/>notes?"}
    notes -->|yes| band["A band below with one line each<br/>(note_h, note_size)"]
    notes -->|no| save
    band --> save[("PNG in images")]
```

[Images](../functional/images.md) explains how each Pokémon is drawn. If it has no image, an empty slot with its name takes its place.

## The map

Encounters mode then calls `rendering.render_map()` (`region_map.py`) with the locations left:

1. It finds the place of each one in [region_maps.json](game-data.md#region_mapsjson). Several can share one.
2. It draws each map enlarged and slightly darkened (`map_shade` in `config.json`), and the places in their full colour with an outline. What the game doesn't have (`map_grey` in `games.json`) is grey.
3. It puts the numbers, the smallest places first. One that would cover another moves along its own place.
4. It writes the list of numbers below, then the games that have what's in grey, and the locations that aren't on the map.

## The summary

`end_run` calls `rendering.render_summary()` (`summary.py`) before it asks anything, and saves `images/summary.png`:

1. It takes the gym images there are, in the order the leaders are fought (`run_config.leader_order`, with the names of `paths.gym_image`): the `_end` image of each leader, or its `_start` one if the gym wasn't finished. A leader without either is left out, and without any it makes nothing.
2. It scales them all by the same factor, so that the tallest is `summary_h` pixels high, and places them in rows of `summary_columns`, with `summary_gap` between them, centring the last row.
3. It draws the name of the game on top (`title.draw_title`), and below it the players, the start date (`created` in `run_config.json`; a run of an earlier version may not have it) and the end date, today.

It's the first piece of the statistics of a run: what's added later goes in this module.
