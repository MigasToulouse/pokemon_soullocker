# Encounters mode

Draws the encounters still to be done in `images/encounters_left.png`. It asks nothing.

**Needs:** a finished `init_run`.

- An encounter is **left** if Pokémon 1, Pokémon 2 or both are empty or `?`, with or without a nickname.
- `MISSED` rows aren't left: that chance is already used.
- The missing Pokémon are blank, not an Unown "?" as in box mode, because most of the image would be Unowns.
- A dead pair with a Pokémon missing counts as left.
- The name of the game is across the top, without a level cap, and winners aren't golden.

If no encounters are left, it says so and makes no image. An earlier `encounters_left.png` isn't deleted.
