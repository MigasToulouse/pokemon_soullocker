"""run_data/run_config.json: the game, the players, the rules and the leaders of this run, written by init_run, and
its progress, kept up to date by later modes: level_cap (box) and winners (gym)."""
import json
import sys

from ..core import paths
from ..core.files import rel
from ..core.settings import GAMES, LEVEL_MAX, LEVEL_MIN

ELITE_FOUR = "Elite Four"      # its name, unless the game has elite_four_name

NOT_SET_UP = "There's no run yet. Use init_run first."
NOT_FINISHED = "This run wasn't finished: init_run was interrupted. Use reset, and then init_run again."


def _dump(data):
    """JSON that's easy to read: one line per player, leader, rule..."""
    def line(value):
        return json.dumps(value, ensure_ascii=False)

    parts = []
    for key, value in data.items():
        if isinstance(value, dict) and value:
            text = "{\n" + ",\n".join(f"    {line(k)}: {line(v)}" for k, v in value.items()) + "\n  }"
        elif isinstance(value, list) and value:
            text = "[\n" + ",\n".join(f"    {line(v)}" for v in value) + "\n  ]"
        else:
            text = line(value)
        parts.append(f"  {line(key)}: {text}")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def save(data):
    text = _dump(data)
    with open(paths.RUN_CONFIG, "w", encoding="utf-8") as f:
        f.write(text)
    print("Saved", rel(paths.RUN_CONFIG))


def load():
    """The run config. Stops the program if init_run hasn't been run (or the file is broken)."""
    try:
        with open(paths.RUN_CONFIG, encoding="utf-8") as f:
            data = json.load(f)
        if len(data["players"]) != 2:
            raise ValueError("it must have exactly 2 players")
        for key, kind in (("game", str), ("rules", dict), ("progress", dict), ("leaders", list)):
            if not isinstance(data.get(key), kind):
                raise ValueError(f"'{key}' is missing or wrong; runs made by an earlier version can't be used")
        return data
    except FileNotFoundError:
        sys.exit(NOT_FINISHED if paths.runs() else NOT_SET_UP)
    except Exception as e:
        sys.exit(f'{rel(paths.RUN_CONFIG)} is not valid ({e}). Use reset and then init_run.')


def game_name(config):
    """The name shown in the images: the romhack's or, without one, the base game's."""
    return config.get("romhack_name") or GAMES[config["game"]]["name"]


def valid_level(value):
    return type(value) is int and LEVEL_MIN <= value <= LEVEL_MAX


def level_cap(config):
    """The level cap saved by box mode, or None."""
    value = config["progress"].get("level_cap")
    return value if valid_level(value) else None


def elite_four_name(game):
    """What the game calls the Elite Four, e.g. Champion Cup in Sword/Shield: its name in the list of
    leaders, gym_list.xlsx and the banner."""
    return GAMES[game].get("elite_four_name", ELITE_FOUR)


def fight_order(game, gyms, elite_four):
    """The leaders in the order they're fought: the Elite Four goes last, or after gym elite_four_after in the
    games that continue with more gyms (Johto, then Kanto)."""
    after = GAMES[game].get("elite_four_after", len(gyms))
    return gyms[:after] + [elite_four] + gyms[after:]


def leader_order(config):
    """[(gym number, name)] of the run's leaders, in the order they're fought. The Elite Four has no number (None)."""
    return [(leader["number"], leader["name"]) for leader in config["leaders"]]
