# Q&A

The usual questions and problems while playing, and how to solve them. The [player guide](../../../readme.md) explains how to use the program.

## The file doesn't open on macOS or Linux

Open a terminal in the folder (see [Use the terminal](../../../readme.md#use-the-terminal)) and type `sh soullocker_macos` or `sh soullocker_linux`. The first time, macOS may block it because it was downloaded: allow it in System Settings, Privacy & Security.

## The terminal says it doesn't know `box` or the other words

Check that you opened it in the folder of the program. If you did, double-click the file you used at the start, type `init`, and it offers again to start the modes with just their name. If you accept, open a new terminal afterwards. If it doesn't offer it, your computer doesn't allow it: use the menu of that file instead.

## It says the program isn't ready to be used

Double-click the file you used at the start: it gets ready by itself.

## It says something is missing

Type `soullocker install_dependencies`, then try again.

## It says a file is locked

It's open in Excel or an image viewer. Close it and press Enter.

## It says a list can't be read

It was damaged, or saved in another format. Restore it from a copy, or open it in Excel and save it as an Excel workbook (`.xlsx`).

## A pair isn't in the image

Check that it has a nickname and that you saved the Excel file.

## I caught a legendary, a gift or another Pokémon outside the encounters

Add a row at the end of the list, with the place where you met it, and write <code>&#124;</code> after its nickname: it's a [static encounter](rules.md#static-encounters-and-shinies-kept-apart). It isn't counted as an encounter left, and it can fight as usual.

## I found a shiny where I already have the encounter

Add a row at the end of the list with the shiny (only your Pokémon cell is enough) and `~` after the nickname: it's a [shiny kept apart](rules.md#static-encounters-and-shinies-kept-apart). It's drawn in the box, but it can't fight until you decide which pair it replaces and remove the `~`.

## I can't choose a pair for a gym

The program says why: it's dead, a Pokémon is missing, it's tributed (`#`) or it's a shiny kept apart (`~`). To free a tributed pair, remove its `#`; to use a shiny kept apart, remove its `~`.

## I chose the wrong team

Use `gym_start` again and choose the same leader: the new team replaces the old one, and the gym has to be finished again with `gym_finish`. If every leader is finished, first empty that leader's pairs in `resources/run_data/gym_list.xlsx`, in the folder of your run, keeping the Leader column.

## It says to finish a gym first

You started one with `gym_start` and haven't used `gym_finish` after the fight. Use it, or `gym_start` with the same leader to change its team.

## An image is missing or I don't like it

Save your own over it, a Pokémon in `shared_sprites/pokemon` and the rest in `resources/sprites`, in the folder of your run, with the same name. When something can't be downloaded, the program tells you the name to use.

## The background of an image isn't removed well

Type `soullocker install_dependencies` and say yes to `rembg`, then make the image again.

## `init_run` was interrupted

Use `end_run`, then `init_run` again.

## It says something went wrong

It's an error in the program. The details are in the file `soullocker.log`, in the folder of the program: send it to whoever helps you. It can have your computer's user name, in the names of the folders.

More in [Errors and warnings](errors.md).
