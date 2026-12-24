# Pokémon Soullocker

Makes the images of your two-player **Soul Link Nuzlocke** ("Soullocke"). You write your pairs in an Excel list, and the program draws them in a table to share with your friends or show on stream:

- **Box:** all your pairs, with the dead and the missed ones marked.
- **Gym:** the team you take to each gym leader or the Elite Four, under the level cap.
- **Encounters:** the places where you still have to catch something, as a list and on the map of the region.

It's also a tracker for your run: the list has every location of your game, a drop-down list with the Pokémon you can choose, and the program keeps the dead and tributed pairs out of your gym teams, tells you which encounters are left, and suggests the level cap of the next leader.

It knows the leaders, levels and locations of [34 games](#games-compatible), from Red to Violet, and downloads every image it needs.

New to Nuzlockes? [Rules and clauses](doc/sw_description/functional/rules.md) has the basic rules, and the optional ones of this program.

Check the [requirements](doc/sw_description/setup/requirements.md) first: you mainly need Python.

## Examples

Each one is from a run of a different game:

<table>
  <tr>
    <th width="33%" align="center">Box (Crystal)</th>
    <th width="33%" align="center">Gym (X)</th>
    <th width="33%" align="center">Elite Four (Sword)</th>
  </tr>
  <tr>
    <td align="center" valign="top"><img src="doc/examples/box.png" width="193" alt="Box with eight pairs"><br>Every pair: alive, shiny (stars), dead (grey), missed (balloon) and not caught yet (<code>?</code>). Gold marks the tributed pairs, only with the optional <a href="#optional-clauses-tributes-soul-overdrive-and-childhood-friend">tributes clause</a>.</td>
    <td align="center" valign="top"><img src="doc/examples/gym.png" width="192" alt="Six pairs against Valerie"><br>The team against a leader, with the level cap and the medal.</td>
    <td align="center" valign="top"><img src="doc/examples/elite_four.png" width="192" alt="Six pairs against the Champion Cup"><br>The team for the final battles, with the champion in the centre. In Sword and Shield it's the Champion Cup.</td>
  </tr>
  <tr>
    <th colspan="3" align="center">Encounters (SoulSilver)</th>
  </tr>
  <tr>
    <td colspan="3" align="center" valign="top"><img src="doc/examples/encounters.png" width="201" align="top" alt="List of eight places without both Pokémon"> <img src="doc/examples/encounters_map.png" width="430" align="top" alt="Map of Johto and Kanto with the same eight places highlighted"><br>The places where one of you, or both, still has to catch something before the next gym. You always get both images: the list, and the same places highlighted on the map.</td>
  </tr>
  <tr>
    <th colspan="3" align="center">Summary (X)</th>
  </tr>
  <tr>
    <td colspan="3" align="center" valign="top"><img src="doc/examples/summary.png" width="640" alt="The teams of a whole run of X, from Viola to the Elite Four"><br>Made when you <a href="#end-a-run">end a run</a>: the team you took to each leader, in order, with your names and the start and end dates of the run.</td>
  </tr>
</table>

## Get the program

You only do this once:

1. **Download it.** On GitHub, click **Code**, then **Download ZIP**, and unzip it wherever you like.
2. **Open it** with a double-click on the file for your system: `soullocker_windows.bat`, `soullocker_macos` or `soullocker_linux`.
3. **Let it get ready.** It can take a few minutes. It asks if you want some extras, and you can press Enter to skip any of them. We recommend saying `yes` to **starting the modes with just their name**: it's the easiest way to use the program, and the one in this guide. On Windows it may ask first to allow scripts, a security setting that this needs. The question explains it, and it only changes it for your user. Without it, you can do everything from the menu.

When it's ready, it goes straight on to your first run.

## Start a run

The first time, it starts by itself. For the next ones, type `init_run` in the terminal, as explained [below](#use-the-terminal).

1. **Answer its questions.** Press Enter to accept a suggested answer:
   - the base game, and the name of the romhack if you play one (up to 50 characters)
   - up to which generation there are Pokémon
   - the clauses: if the level cap is each leader's lowest or highest level, and if you want the [optional ones](#optional-clauses-tributes-soul-overdrive-and-childhood-friend)
   - the gender and name of each player
2. **Wait until it says `Ready`.** It's downloading hundreds of images, but it won't ask anything more. Your next runs will be quicker.

Everything about the run is now in a folder with the name of your romhack or, without one, your game: for example, `Emerald_run_generated`. The files below are inside it.

## Use the terminal

Everything else is done by typing one word in a terminal, the window where you write orders to the computer:

1. **Open the folder** of the program, the one with the file you double-clicked.
2. **Open a terminal there:**
   - **Windows:** right-click an empty space in the folder and choose **Open in Terminal**. In Windows 10, hold Shift while you right-click and choose **Open PowerShell window here**.
   - **macOS:** right-click the folder and choose **Services**, then **New Terminal at Folder**.
   - **Linux:** right-click an empty space in the folder and choose **Open in Terminal**.
3. **Type what you want,** such as `box`, and press Enter. Answer its questions, and the image is ready.

| Type | What it does |
|---|---|
| `box` | Makes the image of all your pairs |
| `gym_start` | Before a gym: saves your team for a leader and makes its image |
| `gym_finish` | After a gym: marks the pairs that died and, with the tributes clause, decides the tributed ones |
| `encounters` | Makes the list of the encounters you have left until the next gym, and the map with them highlighted |
| `init_run` | Starts a new run |
| `switch_run` | Changes to another run, if you have several |
| `end_run` | Ends a run: makes its summary image and removes it, keeping its lists, images and videos if you want |
| `soullocker` | Shows a menu with all of these, if you don't remember the names |

To stop at any moment, press Ctrl+C.

**Doesn't the terminal know these words?** Double-click the file you opened at the start: it shows the menu, where you can type the same words.

## Write down your catches

Write them in `resources/run_data/pokemon_list.xlsx`. The locations of your game are already there, and the Pokémon cells have a drop-down list. Save the file when you finish.

| Pokemon 1 | Nickname | Pokemon 2 | Location |
|---|---|---|---|
| Pidgey | Luna | Ekans | Route 29 |
| Gyarados* | Ruby | Lapras | Route 30 |
| Machop | Rocky+ | Abra | Route 31 |
| | MISSED | | Dark Cave |

| To say that... | Write |
|---|---|
| a Pokémon is shiny | `*` after its name: `Gyarados*` |
| it's a female or a male, only for Pokémon whose female and male look different | `-f` or `-m` after its name: `Pikachu-f`, or `Pikachu-f*` if it's shiny too. If you don't, the box asks you |
| it's a regional form | `-a` (Alola), `-g` (Galar), `-h` (Hisui) or `-p` (Paldea) after its name: `Meowth-g` for Galarian Meowth, `Meowth-g*` if it's shiny too, and `Meowth-g-f` with the gender after it. The drop-down list doesn't have them: type them in the cell, or the box asks you, in the games that have them |
| a pair has died | `+` after its nickname: `Rocky+` |
| a pair is tributed, with the tributes clause | `#` after its nickname: `Rocky#`, or `Rocky#+` if it dies later. `gym_finish` writes it for you |
| a pair is in soul overdrive, with its clause | `^` after its nickname: `Rocky^`, or `Rocky^+` if it dies. The program writes it for you, and you can add it yourself too. Only you remove it |
| you missed the encounter | `MISSED` as the nickname, in capitals |
| it's a static encounter (a Pokémon you meet in a fixed place, like Snorlax), in a row you add | <code>&#124;</code> after its nickname: <code>Zzz&#124;</code>, or <code>Zzz&#124;^</code> in soul overdrive. It isn't an encounter left, and the box draws it after the others |
| you found a shiny to replace any living pair later, in a row you add | `~` after its nickname: `Gleam~`, with one Pokémon or both. Its Pokémon are always drawn shiny, its nickname in rainbow letters, and it goes last in the box. It can't go to a gym, isn't an encounter left and doesn't go into soul overdrive. When you decide which pair it replaces, remove the `~` |
| you haven't caught it yet | nothing, or `?` |

Static encounters and shinies kept apart are explained, with an example, in [Rules and clauses](doc/sw_description/functional/rules.md#static-encounters-and-shinies-kept-apart).

Every pair needs a nickname to appear in the box and to go to a gym. Write plain text: a formula (anything starting with `=`) isn't calculated, and its text is drawn as it is.

## Make your images

In the terminal, type:

| Type | What it asks | Your image |
|---|---|---|
| `box` | The level cap. It suggests the next leader's or, if you typed another one, yours until the next gym. In a romhack it's the *base game lvl*, so check it. | `images/box.png` |
| `gym_start` | The leader, and up to 6 pairs separated by commas: their nicknames, or their numbers in the list it shows | In `images/gyms` |
| `gym_finish` | The pairs that died in the fight (Enter = none) and, with the tributes clause, the tributes you choose: nicknames or numbers | In `images/gyms`, how the gym ended, with the tributes below: each player's, and the random one. It also adds `+` and `#` to the nicknames in `pokemon_list.xlsx` |
| `encounters` | Nothing | `images/encounters_left.png`, and `images/encounters_map.png` with the places on the map |

A typical round is `box` to see the level cap, `gym_start` before each leader, `gym_finish` after the fight, and `box` again: the level cap moves on to the next leader, even if you had typed your own. You can't start another gym until you finish the one you started, and until then `box`, `encounters` and the menu remind you to use `gym_finish`.

### Optional clauses: tributes, soul overdrive and childhood friend

They aren't usual Nuzlocke rules, but extras of this program. `init_run` asks about them when you start the run, and they're off unless you say yes. [Rules and clauses](doc/sw_description/functional/rules.md) explains them in detail, next to the basic rules of a Nuzlocke and a Soul Link.

- **The tributes clause** makes a run harder: after every gym, three pairs of the team are tributed (`#`), two chosen by you and one drawn at random, and can't fight any later leader. Your deaths take their place.
- **The soul overdrive clause**, only with the tributes clause: a pair of the same Pokémon or evolution line gets `^` and is never tributed.
- **The childhood friend clause**, only with soul overdrive: your starter pair gets `^` too.

<p align="center"><img src="doc/examples/rules.png" width="344" alt="Thirteen pairs: every kind, from the starter in soul overdrive to two shinies kept apart"><br>Every kind of pair: in soul overdrive (the starter, and Pichu and Pikachu), alive, shiny, dead, missed, tributed, not caught yet, two static encounters (one on a place that already has its encounter) and two shinies kept apart. Each one is explained in <a href="doc/sw_description/functional/rules.md#example">Rules and clauses</a>.</p>

## Have several runs

You can play several at once, for example one with each friend:

- **Start another one** with `init_run`. The ones you have stay as they are, and the new one is the one in use.
- **Change to another** with `switch_run`, and choose it from the list. Or go straight to it with its name: `switch_run emerald`.

`box`, `gym_start`, `gym_finish`, `encounters` and `end_run` always work on the run in use. If you have several, they say which one it is before they start.

Each run has its own folder, so nothing you do in one changes the others. With Emerald and the romhack Radical Red:

```
Emerald_run_generated/
    resources/run_data/pokemon_list.xlsx        your pairs in Emerald
    images/                                     your images of Emerald
Radical_Red_run_generated/
    resources/run_data/pokemon_list.xlsx        your pairs in Radical Red
    images/                                     your images of Radical Red
```

Each run also has an empty `videos` folder: put the recordings of your gyms there, so they stay with the run and go to the history with it.

## End a run

Type `end_run` when a run is over, or to start it again from zero:

1. **It shows the run** that will be removed. If it isn't the one you want, press Ctrl+C and use `switch_run` first.
2. **It makes the summary image,** `images/summary.png`: all your gym images together, in the order you fought them, with your names and the start and end dates of the run.
3. **It offers to keep your lists, images and videos** in the `history` folder, with the date and the name of the run. They're only to look back at: you can't go on playing from there.
4. **It asks if you want to delete the downloaded Pokémon too.** Press Enter to keep them: your next run will be ready sooner.
5. **Type `end_run` to confirm.** Anything else cancels, and only the summary image has been made.

If you don't keep the history, the summary image and your videos are deleted with the run: copy them before you confirm.

## Extras

You only need these if the program asks for them or you want something more. They never touch your runs:

| Type | What it does |
|---|---|
| `soullocker install_dependencies` | Adds what's missing, or an extra you skipped at the start |
| `soullocker build_docsite` | Makes the documentation website again, after changing a document. You don't need it to read it: just double-click `documentation.html`. |
| `soullocker init` | Gets the program ready again, if it stops working |

## Questions and problems

If something doesn't work as expected, see [Q&A](doc/sw_description/functional/questions.md): the usual problems and how to solve them.

## Games compatible

- **Gen 1:** Red, Blue, Yellow
- **Gen 2:** Gold, Silver, Crystal
- **Gen 3:** Ruby, Sapphire, Emerald, FireRed, LeafGreen
- **Gen 4:** Diamond, Pearl, Platinum, HeartGold, SoulSilver
- **Gen 5:** Black, White, Black 2, White 2
- **Gen 6:** X, Y, Omega Ruby, Alpha Sapphire
- **Gen 7:** Sun, Moon, Ultra Sun, Ultra Moon
- **Gen 8:** Sword, Shield, Brilliant Diamond, Shining Pearl
- **Gen 9:** Scarlet, Violet

## More documentation

The [index](doc/README.md) has everything: each mode in detail, the [other ways to start the program](doc/sw_description/setup/start.md) and how it's built. You can also read it as a website, with menus and search: double-click `documentation.html`, in the project folder.

## License and credits

Copyright (C) 2026 Juan Francisco Mateo

The code and documentation of this project are free software under the [GNU General Public License, version 3](LICENSE) (GPL-3.0). You can use, change and share them, but if you share a modified version it must have the same license and include its source code. They come without any warranty.

This is an unofficial fan project, not affiliated with or endorsed by Nintendo, Game Freak, Creatures or The Pokémon Company. Pokémon and its names, characters and images belong to them.

The license doesn't cover what isn't part of this project's own work, which belongs to its owners:
- **Images in `app/static/images` and `app/static/maps`**, and the ones the program downloads, also in the examples of `doc/examples`: Pokémon images and medals from [PokeAPI](https://github.com/PokeAPI/sprites), trainer sprites from [Pokémon Showdown](https://pokemonshowdown.com), 3D renders of the trainers (from Pokémon Masters) and region maps from [Serebii](https://www.serebii.net), and the map of Alola from [FrontierNav](https://frontiernav.net).
- **Locations and levels in `app/static/data`**, based on the [Nuzlocke Tracker data](https://github.com/domtronn/nuzlocke.data). The levels were checked against [Pokémon Database](https://pokemondb.net). The positions on the maps are based on Serebii's.

If something here is yours and you want it credited differently or removed, please open an issue.
