# Modules

How the code in `app/` is split. An arrow means "imports".

```mermaid
flowchart TD
    launcher["soullocke.py<br/>launcher"]
    cli["cli.py<br/>picks the mode or command"]
    modes["modes/<br/>init, box, gym, encounters, reset"]
    commands["commands/<br/>install_dependencies,<br/>regen_docsite"]
    rendering["rendering/<br/>table, vs_banner, sparkles,<br/>background, text, style"]
    downloads["downloads/<br/>pokemon, trainers, leaders,<br/>medals, static_data"]
    imaging["imaging.py<br/>image operations"]
    run["run/<br/>lists, run_config"]
    core["core/<br/>settings, dependencies, naming, pairs, prompts,<br/>progress, files, static, web"]
    data[("app/config.json<br/>app/static/")]

    launcher --> cli
    cli -.->|"only after checking<br/>the packages"| modes
    cli -.-> commands
    cli --> core
    commands --> core
    modes --> rendering
    modes -->|"init only"| downloads
    modes --> run
    modes --> core
    rendering --> downloads
    rendering --> imaging
    rendering --> run
    rendering --> core
    downloads --> imaging
    downloads --> run
    downloads --> core
    run --> core
    core --> data
```

## Rules

- **Imports only go down.** `core` imports nothing else from the program, and `imaging` only Pillow.
- **`cli.py`, `core/` and `commands/install_dependencies.py` use only the standard library.** They run when Pillow and openpyxl may not be installed, which is why `cli` imports the mode or command at the last moment.
- **Only `core/settings.py` reads `config.json` and `games.json`.** The rest import its constants.
- **`init` writes `run_config.json` last.** The other modes need it, so an interrupted `init` can never pass for a finished one.
- **Every download goes through `core/web.py`,** except the packages, which pip installs.

| Package | Responsibility | Outside libraries |
|---|---|---|
| `core/` | Settings, names, the marks in the list, questions, downloads | None |
| `run/` | The run's files: both lists and `run_config.json` | openpyxl |
| `imaging.py` | Backgrounds, resizing, recolouring and joining images | Pillow, rembg (optional) |
| `downloads/` | Getting images and keeping them in `resources/sprites` | Pillow |
| `rendering/` | Drawing the table and the banner | Pillow |
| `modes/` | The steps of each mode, which work on the run | None directly |
| `commands/` | The commands, which look after the program | pip, MkDocs (run as separate programs) |
