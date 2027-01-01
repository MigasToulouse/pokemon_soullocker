# install_dependencies

Installs in `.venv` the Python packages that are missing. It doesn't create `.venv`: without it, it asks you to use `init`.

| Packages | What for | Installed |
|---|---|---|
| `pillow`, `openpyxl` | Making the images and reading the Excel lists | Always |
| `rembg` | Removing the background of images much better | Only if you say yes (Enter = no) |
| `mkdocs`, `mkdocs-material` | Building the website of the documentation | Only if you say yes (Enter = no) |

Everyone gets the same versions. If one can't be installed, it stops and says which.

Then, in a copy made with git, it offers developers the git hook of the checks, with the same question and messages as [init](init.md) (Enter = no).

It can take several minutes, above all the website packages on a hard disk, which have thousands of small files. If it's interrupted, use it again: it installs what was left half done.
