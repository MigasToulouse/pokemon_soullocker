"""Soullocke program package (launched by soullocke.py): Pokémon 1 | Nickname | Pokémon 2 | Location.

Run with "python soullocke.py [init|box|gym|reset]". See readme.md for usage.

Modules:
    settings      loads config.json (paths, file names, download sources, generations, style, games)
    dependencies  checks / installs the Python packages
    initialize    init mode (folders, lists, leaders, Pokémon sprites, players, run_config.json)
    reset         reset mode (removes resources/ and output/, with an optional backup)
    data/         project files and their sources: Excel lists, run_config.json, images, locations
    rendering/    drawing the box / gym images
    cli           mode selection and gym-mode questions
"""
