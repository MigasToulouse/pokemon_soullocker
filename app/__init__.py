"""Soullocke program package (launched by soullocke.py): Pokémon 1 | Nickname | Pokémon 2 | Location.

Run with "python soullocke.py [init|box|gym|encounters|reset]". See readme.md for usage.

Packages (imports go one way: core <- run, imaging <- downloads <- rendering <- modes <- cli):
    cli           picks the mode, checks the dependencies, then runs modes/<mode>.py
    core/         standard library only, safe before the dependencies are installed:
                  settings (loads config.json), dependencies, naming, pairs, prompts, progress, web, files,
                  static (the files in app/static)
    modes/        init, box, gym, encounters, reset: one module per mode, each with run()
    run/          the run's own files: the Excel lists and run_config.json
    downloads/    Pokémon, trainer and leader sprites, and the files in app/static/data if they're missing
    imaging       image operations shared by downloads/ and rendering/ (Pillow)
    rendering/    drawing the box / gym / encounters images
"""
