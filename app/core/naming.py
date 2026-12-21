"""Name normalisation shared by downloads, file names and user input."""
from __future__ import annotations

import unicodedata

from .settings import NAME_LENGTH


def slug(name: str) -> str:
    """'Mr. Mime' -> 'mr-mime', 'Nidoran♀' -> 'nidoran-f', 'Farfetch'd' -> 'farfetchd'."""
    n = name.strip().lower().replace("♀", "-f").replace("♂", "-m")
    n = unicodedata.normalize("NFKD", n).encode("ascii", "ignore").decode()
    n = n.replace(". ", "-").replace(" ", "-")
    n = "".join(c for c in n if c.isalnum() or c == "-")
    while "--" in n:
        n = n.replace("--", "-")
    return n.strip("-")


# names that can't be worked out from their slug. Each must give the same slug back
SPECIAL_NAMES = {
    "nidoran-f": "Nidoran♀", "nidoran-m": "Nidoran♂", "farfetchd": "Farfetch'd", "sirfetchd": "Sirfetch'd",
    "mr-mime": "Mr. Mime", "mime-jr": "Mime Jr.", "mr-rime": "Mr. Rime", "type-null": "Type: Null",
    "flabebe": "Flabébé", "ho-oh": "Ho-Oh", "porygon-z": "Porygon-Z", "jangmo-o": "Jangmo-o",
    "hakamo-o": "Hakamo-o", "kommo-o": "Kommo-o", "wo-chien": "Wo-Chien", "chien-pao": "Chien-Pao",
    "ting-lu": "Ting-Lu", "chi-yu": "Chi-Yu",
}


def pokemon_name(species: str) -> str:
    """'mr-mime' -> 'Mr. Mime', 'tapu-koko' -> 'Tapu Koko'. The opposite of slug()."""
    return SPECIAL_NAMES.get(species) or " ".join(word.capitalize() for word in species.split("-"))


def leader_slugs(name: str) -> list[str]:
    """'Tate & Liza' -> ['tateandliza', 'tate-liza', 'tate'], 'Norman' -> ['norman']."""
    base = slug(name.replace("&", " and "))
    options = [base.replace("-", ""), base.replace("-and-", "-"), base.split("-")[0]]
    return list(dict.fromkeys(o for o in options if o))


def game_key(text: str) -> str:
    """Key of a game in games.json, from its name as typed: 'Pokémon Ultra Sun' -> 'ultrasun'."""
    t = slug(text).replace("-", "")
    return t[len("pokemon"):] if t.startswith("pokemon") else t


def safe_filename(text: str) -> str:
    """The text with only letters, numbers, - and _, to use it in the name of a file or folder."""
    keep = "".join(c if c.isalnum() or c in "-_" else "_" for c in text.replace("&", "and").replace(" ", "_"))
    return "_".join(p for p in keep.split("_") if p)


def folder_name(typed: str) -> str:
    """The name typed for a folder, made safe; "" if it has no letters or numbers or is too long."""
    return safe_filename(typed) if len(typed.strip()) <= NAME_LENGTH else ""


def ordinal(n: int) -> str:
    """1 -> '1st', 2 -> '2nd'..."""
    if 10 <= n % 100 <= 20:
        return f"{n}th"
    return f"{n}{ {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th') }"
