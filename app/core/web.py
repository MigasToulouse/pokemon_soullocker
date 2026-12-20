"""HTTP helpers (every download goes through here, with the same User-Agent)."""
import json
import urllib.request

from .files import save_whole
from .settings import UA


def _open(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30)


def download_url(url, dest):
    """Saves the file in dest, whole or not at all."""
    with _open(url) as r:
        content = r.read()

    def save(path):
        with open(path, "wb") as f:
            f.write(content)

    save_whole(dest, save)


def get_json(url):
    with _open(url) as r:
        return json.load(r)


def get_text(url):
    with _open(url) as r:
        return r.read().decode("utf-8")
