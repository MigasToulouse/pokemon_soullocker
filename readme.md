# Pokémon Soullocker

Makes the images of your two-player **Soul Link Nuzlocke** ("Soullocke"). You write your pairs in an Excel list, and the program draws them in a table to share with your friends or show on stream:

- **Box:** all your pairs, with the dead ones, the missed ones and the gym winners marked.
- **Gym:** the team you take to each gym leader or the Elite Four, under the level cap.
- **Encounters:** the places where you still have to catch something.

It knows the leaders, levels and locations of [34 games](#games), from Red to Violet, and downloads every image it needs.

## What you need

- A computer with [Python](https://www.python.org/downloads/) 3.8 or newer. On Windows, tick **Add python.exe to PATH** when you install it.
- Excel, or another program that opens `.xlsx` files.
- Internet, mainly the first time.

## Get started

1. **Download it.** On GitHub, click **Code**, then **Download ZIP**, and unzip it wherever you like.
2. **Open it** with a double-click on the file for your system:
   - **Windows:** `soullocke_windows.bat`
   - **macOS:** `soullocke_macos`
   - **Linux:** `soullocke_linux`
3. **Let it get ready.** This only happens the first time, and can take a few minutes. It asks if you want some extras, and you can press Enter to skip any of them. We recommend saying `yes` to **starting the modes with just their name**: it's the easiest way to use the program, and the one in this guide. On Windows it may ask first to allow scripts, a security setting that this needs. The question explains it, and it only changes it for your user. Without it, you can do everything from the menu.
4. **Set up your run.** It asks for the base game, the name of the romhack if you play one, the generations, your rules, and the gender and name of each player. Press Enter to accept a suggested answer.
5. **Wait until it says `Ready`.** It's downloading hundreds of images, but it won't ask anything more. Your next runs will be quicker.

## How to use it

Everything is done by typing one word in a terminal, the window where you write orders to the computer:

1. **Open the folder** of the program, the one with the file you double-clicked.
2. **Open a terminal there:**
   - **Windows:** right-click an empty space in the folder and choose **Open in Terminal**. In Windows 10, hold Shift while you right-click and choose **Open PowerShell window here**.
   - **macOS:** right-click the folder and choose **Services**, then **New Terminal at Folder**.
   - **Linux:** right-click an empty space in the folder and choose **Open in Terminal**.
3. **Type what you want,** such as `box`, and press Enter. Answer its questions, and the image is ready.

| Type | What it does |
|---|---|
| `box` | Makes the image of all your pairs |
| `gym` | Saves your team for a leader and makes its image |
| `encounters` | Makes the image of the encounters you have left |
| `init_run` | Sets up a new run |
| `switch_run` | Changes to another run, if you have several |
| `reset` | Removes a run |
| `soullocke` | Shows a menu with all of these, if you don't remember the names |

To stop at any moment, press Ctrl+C.

**Doesn't the terminal know these words?** Double-click the file you used at the start: it opens the menu, where you can type the same words.

## Play

Everything about your run is in one folder of the project, named after your romhack or, without one, your game: for example, `Emerald_run_generated`. The paths below are inside it.

**1. Write down your catches** in `resources/run_data/pokemon_list.xlsx`. The locations of your game are already there, and the Pokémon cells have a drop-down list. Save the file when you finish.

| Pokemon 1 | Nickname | Pokemon 2 | Location |
|---|---|---|---|
| Pidgey | Luna | Ekans | Route 29 |
| Gyarados* | Ruby | Lapras | Route 30 |
| Machop | Rocky+ | Abra | Route 31 |
| | MISSED | | Dark Cave |

| To say that... | Write |
|---|---|
| a Pokémon is shiny | `*` after its name: `Gyarados*` |
| a pair has died | `+` after its nickname: `Rocky+` |
| you missed the encounter | `MISSED` as the nickname, in capitals |
| you haven't caught it yet | nothing, or `?` |

Every pair needs a nickname to appear in the box and to go to a gym.

**2. Make your images.** In the terminal, type:

| Type | What it asks | Your image |
|---|---|---|
| `box` | The level cap. It suggests the next leader's. | `images/box.png` |
| `gym` | The leader, and up to 6 nicknames separated by commas | In `images/gyms` |
| `encounters` | Nothing | `images/encounters_left.png` |

A typical round is `box` to see the level cap, `gym` before each leader, and `box` again after it: the pairs that fought are now golden and the level cap moves on to the next leader.

**3. Start another run.** Type `init_run`. The runs you already have stay as they are, and the new one is the one in use.

**4. Change to another run.** Type `switch_run` and choose one from the list, or go straight to it with its name: `switch_run emerald`. From then on, `box`, `gym`, `encounters` and `reset` work on that run.

**5. Remove a run.** Type `reset`. It can keep a copy of your lists and images, and asks you to confirm before deleting anything.

## Extras

You only need these if the program asks for them or you want something more. They never touch your runs:

| Type | What it does |
|---|---|
| `soullocke install_dependencies` | Adds what's missing, or an extra you skipped at the start |
| `soullocke build_docsite` | Makes a website with all the documentation, to read on your computer. It needs an extra from the one above. Then double-click `documentation.html`. |
| `soullocke init` | Gets the program ready again, if it stops working |

## Questions and problems

**The file doesn't open on macOS or Linux.** Open a terminal in the folder (see [How to use it](#how-to-use-it)) and type `sh soullocke_macos` or `sh soullocke_linux`. The first time, macOS may block it because it was downloaded: allow it in System Settings, Privacy & Security.

**The terminal says it doesn't know `box` or the other words.** Check that you opened it in the folder of the program. If you did, double-click the file you used at the start, type `init`, and it offers again to start the modes with just their name. If you accept, open a new terminal afterwards. If it doesn't offer it, your computer doesn't allow it: use the menu of that file instead.

**It says the program isn't ready to be used.** Double-click the file you used at the start: it gets ready by itself.

**It says something is missing.** Type `soullocke install_dependencies`, then try again.

**It says a file is locked.** It's open in Excel or an image viewer. Close it and press Enter.

**A pair isn't in the image.** Check that it has a nickname and that you saved the Excel file.

**I can't choose a pair for a gym.** The program says why: it's dead, a Pokémon is missing, or it has already fought and you chose to ban winners.

**I chose the wrong team.** Use `gym` again and choose the same leader: the new team replaces the old one. If every leader already has a team, first empty that leader's pairs in `resources/run_data/gym_list.xlsx`, in the folder of your run, keeping the Leader column.

**An image is missing or I don't like it.** Save your own over it, a Pokémon in `shared_sprites/pokemon` and the rest in `resources/sprites`, in the folder of your run, with the same name. When something can't be downloaded, the program tells you the name to use.

**The background of an image isn't removed well.** Type `soullocke install_dependencies` and say yes to `rembg`, then make the image again.

**`init_run` was interrupted.** Use `reset`, then `init_run` again.

More in [Errors and warnings](doc/sw_description/functional/errors.md).

## Games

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

- [Other ways to start it](doc/sw_description/setup/start.md)
- [What each mode does, in detail](doc/README.md#functional-documentation)
- [How it's built](doc/README.md#technical-documentation), if you want to change the program
- [As a website](doc/README.md#html-version), with menus and search

## License and credits

Copyright (C) 2026 Juan Francisco Mateo

The code and documentation of this project are free software under the [GNU General Public License, version 3](LICENSE) (GPL-3.0). You can use, change and share them, but if you share a modified version it must have the same license and include its source code. They come without any warranty.

This is an unofficial fan project, not affiliated with or endorsed by Nintendo, Game Freak, Creatures or The Pokémon Company. Pokémon and its names, characters and images belong to them.

The license doesn't cover what isn't part of this project's own work, which belongs to its owners:
- **Images in `app/static/images`**, and the ones the program downloads: Pokémon images and medals from [PokeAPI](https://github.com/PokeAPI/sprites), trainer sprites from [Pokémon Showdown](https://pokemonshowdown.com) and 3D renders of the trainers (from Pokémon Masters) from [Serebii](https://www.serebii.net).
- **Locations and levels in `app/static/data`**, based on the [Nuzlocke Tracker data](https://github.com/domtronn/nuzlocke.data). The levels were checked against [Pokémon Database](https://pokemondb.net).

If something here is yours and you want it credited differently or removed, please open an issue.
