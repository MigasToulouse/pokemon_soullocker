Refactor:

- Modular structure:

  - Rendering format (for box, gym, encounters, etc.)
  - User selection logic
  - Data handling
  - Error handling
  - File generation
  - Initialization and configuration

Redefinition of features:
    - Gym mode: There shall be a
    - Unown handling: There shall be 2 unown renders. The 1st one is the actual captured unown, which will show for example the letter "A". The 2nd one is the unown render that will show the exclamation mark "!" to indicate that the unown is not captured yet. The last one is already working withing the code. Its mark will be "?" or empty cell if there is a nickname for that location in the pokemon_list file
    - Pokemon / Leaders database: On init download all pokemon and leaders based on init config
    - Configuration layout: Configuration now shall include all static paths to directories or hardcoded names.
    - Init mode: make a selection list of accumulated generations (with the total pokemon number in brackets) so the user can select up to which generation they want to download the pokemon.
    - Init mode: When selecting a base pokemon game, download all the leaders for that game. Elite four shall be an image composition of the four leaders and the champion.
    - Settings must be a .json for easy editing and sharing. The settings file shall include all static paths to directories or hardcoded names.
---

Create a mode remove, which removes all files except soullocke.py and config.json.
