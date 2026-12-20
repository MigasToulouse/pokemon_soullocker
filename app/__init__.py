"""Soullocke program package (run by the launchers in the project folder): Pokémon 1 | Nickname | Pokémon 2 | Location.

Run with "python -m app [init_run|box|gym|encounters|switch_run|reset|init|install_dependencies|build_docsite]". See readme.md for usage and doc/README.md for the rest.

Packages (imports go one way: core <- run, imaging <- downloads <- rendering <- modes <- cli):
    cli           picks the mode or command, checks its packages, then runs it
    core/         standard library only, safe before the dependencies are installed:
                  settings (loads config.json), paths (of the run), environment (.venv), dependencies, naming, pairs, prompts, progress, web, files,
                  static (the files in app/static)
    modes/        init_run, box, gym, encounters, switch_run, reset: one module per mode, each with run()
    commands/     init, install_dependencies, build_docsite: the same for commands, which never touch the run
    run/          the run's own files: the Excel lists and run_config.json
    downloads/    Pokémon, trainer and leader sprites, and the files in app/static/data if they're missing
    imaging       image operations shared by downloads/ and rendering/ (Pillow)
    rendering/    drawing the box / gym / encounters images
"""
