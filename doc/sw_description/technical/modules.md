# Modules

How the code in `app/` is split. An arrow means "imports".

```mermaid
flowchart TD
    launcher["soullocker_windows.bat, soullocker_linux,<br/>soullocker_macos"]
    main["__main__.py<br/>errors, closing the window"]
    cli["cli.py<br/>picks the mode or command"]
    modes["modes/<br/>init_run, box, gym, encounters,<br/>switch_run, reset"]
    commands["commands/<br/>init, install_dependencies,<br/>build_docsite"]
    rendering["rendering/<br/>table, title, vs_banner, region_map,<br/>sparkles, background, text, style"]
    downloads["downloads/<br/>pokemon, trainers, leaders,<br/>medals, static_data"]
    imaging["imaging.py<br/>image operations"]
    run["run/<br/>lists, run_config"]
    core["core/<br/>settings, paths, environment, terminal, dependencies, naming,<br/>pairs, prompts, progress, files, static, web, log"]
    data[("app/config.json<br/>app/static/")]

    launcher -->|"python -m app"| main
    main --> cli
    cli -.->|"only after checking<br/>the packages"| modes
    cli -.-> commands
    cli --> core
    commands --> core
    modes --> rendering
    modes -->|"init_run only"| downloads
    modes --> run
    modes --> core
    rendering --> downloads
    rendering --> imaging
    rendering --> run
    rendering --> core
    downloads --> imaging
    downloads --> run
    downloads --> core
    imaging --> core
    run --> core
    core --> data
```

## Rules

- **Imports only go down.** `core` imports nothing else from the program, and `imaging` only Pillow and the log.
- **`cli.py`, `core/`, `commands/init.py` and `commands/install_dependencies.py` use only the standard library.** They run when Pillow and openpyxl may not be installed, which is why `cli` imports the mode or command at the last moment.
- **The program always runs with the Python of `.venv`.** `cli.py` runs the mode or command with that one if another Python started the program, so the packages never go in the system's.
- **Only `core/settings.py` reads `config.json` and `games.json`.** The rest import its constants.
- **The paths of the run are only in `core/paths.py`.** They depend on the name of its folder, so the other modules use `paths.X` each time instead of importing them.
- **`init_run` writes `run_config.json` last.** The other modes need it, so an interrupted `init_run` can never pass for a finished one.
- **Every download goes through `core/web.py`,** except the packages, which uv installs (`core/environment.py`).

| Package | Responsibility | Outside libraries |
|---|---|---|
| `core/` | Settings, names, the marks in the list, questions, downloads, the log | None |
| `run/` | The run's files: both lists and `run_config.json` | openpyxl |
| `imaging.py` | Backgrounds, resizing, recolouring and joining images | Pillow, rembg (optional) |
| `downloads/` | Getting images and keeping them in `resources/sprites` and `shared_sprites` | Pillow |
| `rendering/` | Drawing the table, the banner and the map | Pillow |
| `modes/` | The steps of each mode, which work on the run | None directly |
| `commands/` | The commands, which look after the program | uv, MkDocs (run as separate programs) |
