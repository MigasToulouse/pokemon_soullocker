# Encounters mode

Draws the encounters still to be done until the next [milestone](#until-the-next-milestone), in two images. It asks nothing.

| Image | Contents |
|---|---|
| `images/encounters_left.png` | The list of encounters left |
| `images/encounters_map.png` | Where they are on the map of the region |

**Needs:** a finished `init_run`.

It always makes both. For example, with eight encounters left in SoulSilver:

<table>
  <tr>
    <th align="center">Encounters (SoulSilver)</th>
  </tr>
  <tr>
    <td align="center" valign="top"><img src="../../examples/encounters.png" width="201" align="top" alt="List of eight places without both Pokémon"> <img src="../../examples/encounters_map.png" width="430" align="top" alt="Map of Johto and Kanto with the same eight places highlighted"></td>
  </tr>
</table>

## The list

- An encounter is **left** if Pokémon 1, Pokémon 2 or both are empty or `?`, with or without a nickname.
- `MISSED` rows aren't left: that chance is already used. Neither are static encounters (`|` after the nickname), nor shinies kept apart (`~`).
- The missing Pokémon are blank, not an Unown "?" as in box mode, because most of the image would be Unowns.
- A dead pair with a Pokémon missing counts as left.
- The name of the game is across the top and, below it, the next milestone: `Encounters until Rustboro City gym is cleared`.

If no encounters are left until the milestone, it says so and makes no image. The earlier images aren't deleted.

## Until the next milestone

Encounters mode shows only the encounters you can do **before the next leader** you haven't beaten: every location where you can catch something until then, even after reaching the gym's city. In Emerald, before Roxanne, that's up to Rustboro City plus Route 116 and Rusturf Tunnel, but not Route 105, as Mr. Briney only takes you there after her gym.

- The next leader is the one whose gym you started, or else the first one without a team saved. A started gym isn't beaten until gym_finish.
- Once every leader is beaten, it shows every encounter left, without the line below the name of the game.
- Rows you add with a location that isn't the game's are always shown.
- **You can turn it off:** init_run asks, and `rules.encounters_until_gym` of [run_config.json](../technical/run-config.md) changes it later. In a **romhack** it's off unless you turn it on, as it goes by the base game's routes, which the romhack may have changed.
- The locations of each leader are in [encounters_milestones.json](../technical/game-data.md#encounters_milestonesjson), made from the order of the Nuzlocke Tracker and corrected where the game lets you go further before a gym (Route 116 and Rusturf Tunnel before Roxanne). In Gold, Silver, Crystal, HeartGold and SoulSilver, Kanto's gyms can be done in any order, so they all have the same ones: all of Kanto except Route 28 and Mt. Silver. Scarlet and Violet are open, so they have none, and you always see every encounter left.

## The map

The map is slightly darkened, except for the places with an encounter left: those are brighter, with a yellow outline and a number. Below it, a list says what each number is.

- **Caves and buildings** that aren't drawn on the map are where their entrance is. So a number can be several encounters, such as Route 104 and Petalburg Woods.
- **The Nature Preserve** (Black 2 and White 2) is outside Unova, so it's marked at Mistralton City, where the plane leaves, and a line below says so.
- **Places that aren't anywhere on the map** are named at the end, such as the ones you add to the list yourself or the Underground of Brilliant Diamond.
- **In a romhack** it's the map of the base game, which the romhack may have changed.
- **The Johto games** have two maps, Johto and Kanto. The first games of Kanto and their remakes have Kanto and the Sevii Islands.
- **In grey** is what the map shows but the game doesn't have, with the games that do have it below. For example, the Sevii Islands in Red, or the new places of Black 2 and White 2 in Black.
- **In Paldea** (Scarlet and Violet) the borders between the areas are approximate.
- **Galar** (Sword and Shield) has three maps: the main region, the Isle of Armor and the Crown Tundra.
- **Alola** (Sun, Moon, Ultra Sun and Ultra Moon) has a map per island. Megalopolis isn't in Alola, so it's marked at the altar that leads to it, and a line below says so.

Every game has a map. They come with the program, so they don't need internet.
