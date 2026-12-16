"""HTTP helpers (every download goes through here, with the same User-Agent)."""
import json
import urllib.request

from ..settings import UA


def _open(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30)


def download_url(url, dest):
    with _open(url) as r, open(dest, "wb") as f:
        f.write(r.read())


def get_json(url):
    with _open(url) as r:
        return json.load(r)


def get_text(url):
    with _open(url) as r:
        return r.read().decode("utf-8")
