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
3. **The first time, it gets itself ready.** It installs the Python packages it needs, in a folder of the project (`.venv`) and not in your system. It also offers some optional things: press Enter to skip them.
4. **Set up your run.** It goes on by itself and asks for the game, the generations, your rules, and the gender and name of each player. Press Enter to accept a suggested answer.
5. **Wait until it says `Ready`.** It's downloading hundreds of images, so it can take a while, but it won't ask anything more.

From then on, opening the program shows a menu where you type what you want.

## Play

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

**2. Make your images.** Open the program again and type what you want:

| Type | You get | Where |
|---|---|---|
| `box` | All your pairs. It asks for the level cap and suggests the next leader's. | `output/box.png` |
| `gym` | Your team for a leader. It asks for the leader and up to 6 nicknames, separated by commas. | `output/gyms` |
| `encounters` | The encounters you have left. | `output/encounters_left.png` |

A typical round is `box` to see the level cap, `gym` before each leader, and `box` again after it: the pairs that fought are now golden and the level cap moves on to the next leader.

**3. Start another run.** Type `reset`. It can keep a backup of your lists and images, and asks you to confirm before deleting anything. The next time you open the program, it sets up the new one.

If you prefer the terminal, you can go straight to what you want: `.\soullocke_windows box` on Windows, `./soullocke_macos box` on macOS or `./soullocke_linux box` on Linux.

## Other commands

These look after the program and never touch your run. Type them in the same place as `box` or `gym`:

| Type | What it does | When |
|---|---|---|
| `init` | Gets the program ready: prepares Python and installs its packages | It starts by itself the first time |
| `install_dependencies` | Installs the packages that are missing | To add an optional one later, or if the program asks for it |
| `build_docsite` | Builds the documentation as a website. Then open `documentation.html`. | Only if you want to read it that way |

`build_docsite` needs some extra packages: say yes when `install_dependencies` offers them.

## Questions and problems

**The file doesn't open on macOS or Linux.** Open a terminal in the folder and type `sh soullocke_macos` or `sh soullocke_linux`. The first time, macOS may block it because it was downloaded: allow it in System Settings, Privacy & Security.

**It says the program isn't ready to be used.** Use `init`, then try again.

**It says Python packages are missing.** Use `install_dependencies`, then try again.

**It says a file is locked.** It's open in Excel or an image viewer. Close it and press Enter.

**A pair isn't in the image.** Check that it has a nickname and that you saved the Excel file.

**I can't choose a pair for a gym.** The program says why: it's dead, a Pokémon is missing, or it has already fought and you chose to ban winners.

**I chose the wrong team.** Use `gym` again and choose the same leader: the new team replaces the old one. If every leader already has a team, first empty that leader's pairs in `resources/run_data/gym_list.xlsx`, keeping the Leader column.

**An image is missing or I don't like it.** Save your own over it in `resources/sprites`, with the same name. When something can't be downloaded, the program tells you the name to use.

**The background of an image isn't removed well.** Use `install_dependencies` and say yes to `rembg`, then make the image again.

**`init_run` was interrupted.** Use `reset`, then `init_run` again.

**Can I have two runs at once?** Not in the same folder. Use a copy of the program for each one.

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
