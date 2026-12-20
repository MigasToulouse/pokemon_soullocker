# Rendering

Box, gym and encounters all call `rendering.render()` for their table. Only what they give it changes.

```mermaid
flowchart TD
    box["box<br/>rows, level cap,<br/>winners (optional rule)"]
    gym["gym<br/>team, level cap, leader"]
    enc["encounters<br/>rows left, unknown ones blank"]

    box & gym & enc --> render["rendering/table.py<br/>render()"]
    render --> layout["Split into blocks of 10<br/>and work out the size"]
    layout --> bg["Grass background<br/>background.py"]
    bg --> cards["Strip with the game and the level cap,<br/>headers and row cards"]
    cards --> fetch["Download any<br/>missing Pokémon"]
    fetch --> cells["Draw each row:<br/>Pokémon, nickname, location"]
    cells --> isgym{"Is there<br/>a leader?"}
    isgym -->|yes| banner["VS banner with the leader<br/>and the medal, vs_banner.py"]
    isgym -->|no| save
    banner --> save[("PNG in images")]
```

[Images](../functional/images.md) explains how each Pokémon is drawn. If it has no image, an empty slot with its name takes its place.

## The map

Encounters mode then calls `rendering.render_map()` (`region_map.py`) with the locations left:

1. It finds the place of each one in [region_maps.json](game-data.md#region_mapsjson). Several can share one.
2. It draws each map enlarged and slightly darkened (`map_shade` in `config.json`), and the places in their full colour with an outline. What the game doesn't have (`map_grey` in `games.json`) is grey.
3. It puts the numbers, the smallest places first. One that would cover another moves along its own place.
4. It writes the list of numbers below, then the games that have what's in grey, and the locations that aren't on the map.
