# Rendering

Box, gym and encounters all call `rendering.render()`. Only what they give it changes.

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
