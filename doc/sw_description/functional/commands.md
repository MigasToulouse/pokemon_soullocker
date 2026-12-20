# Commands

Modes work on the run. Commands look after the program itself: they can be used at any time, with or without a run, and never touch it. They're started like a mode, such as `python soullocke.py regen_docsite`, and are in the same menu.

## install_dependencies

Installs the Python packages the program needs. Use it once, before the first `init`. It needs internet.

| Packages | What for | Installed |
|---|---|---|
| `pillow`, `openpyxl` | Making the images and reading the Excel lists | Always |
| `rembg[cpu]` | Removing the background of images much better | Only if you say yes (Enter = no) |
| `mkdocs`, `mkdocs-material` | Making the website of the documentation | Only if you say yes (Enter = no) |

- Packages already installed are left as they are, so it can be used again, for example to add an optional one.
- If one can't be installed, it stops and shows the command to do it by hand.

**Nothing else installs packages.** The modes and `regen_docsite` check the ones they need and, if any is missing, they say which, ask you to use `install_dependencies` and stop without changing anything. If only `rembg` is missing, `init` mentions it and goes on.

## regen_docsite

Makes the website of the documentation again, from the documents in `doc`. Use it after changing any of them, or the first time you want to read it as a website. Then open `documentation.html`, in the project folder.

It needs the `mkdocs` packages, and internet the first time. If a document has a broken link, it shows a warning and makes the website anyway.
