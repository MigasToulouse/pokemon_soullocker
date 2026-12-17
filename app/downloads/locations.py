"""Locations of a game where Pokémon can be obtained (wild encounters, gifts and trades)."""
from ..core.settings import GAMES, POKEAPI_VERSION_URL, ROUTES_URL
from ..core.web import get_json, get_text

NUZLOCKE_DATA = "Nuzlocke Tracker data"
POKEAPI = "PokeAPI"


def tidy_location(slug_name, region):
    """'hoenn-route-101' -> 'Route 101', 'petalburg-woods' -> 'Petalburg Woods'."""
    n = slug_name[len(region) + 1:] if slug_name.startswith(region + "-") else slug_name
    return " ".join(w if w.isdigit() else w.capitalize() for w in n.split("-"))


def locations_from_nuzlocke_data(game):
    file_id = GAMES[game].get("route_file")
    if not file_id:
        return []
    text = get_text(ROUTES_URL.format(file_id))
    # Each line is "Location|encounter1,encounter2,..." (wild, gift and trade Pokémon).
    # "--..." lines are boss battles and "#..." lines are comments. Locations listed without
    # any Pokémon (e.g. the Battle Frontier) are skipped: there's nothing to catch there.
    names = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith(("--", "#")):
            continue
        name, _, encounters = line.partition("|")
        if encounters.strip(" ,"):
            names.append(name.strip())
    return names


def locations_from_pokeapi(game):
    version = get_json(POKEAPI_VERSION_URL.format(GAMES[game].get("pokeapi_version", game)))
    group = get_json(version["version_group"]["url"])
    names = []
    for region in group["regions"]:
        data = get_json(region["url"])
        names += [tidy_location(loc["name"], data["name"]) for loc in data["locations"]]
    return names


def fetch_locations(game):
    """(locations, source). In play order and only where Pokémon can be obtained when the source
    is the Nuzlocke Tracker data; the PokeAPI fallback lists every location of the region.
    ([], None) if nothing could be fetched."""
    for label, fetch in ((NUZLOCKE_DATA, locations_from_nuzlocke_data), (POKEAPI, locations_from_pokeapi)):
        try:
            names = list(dict.fromkeys(n for n in fetch(game) if n))      # no duplicates, order kept
        except Exception as e:
            print(f"  couldn't get the locations from {label}: {e}")
            continue
        if names:
            print(f"Found {len(names)} locations ({label})")
            return names, label
    return [], None
