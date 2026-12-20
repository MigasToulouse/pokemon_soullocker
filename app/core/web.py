"""HTTP helpers (every download goes through here, with the same User-Agent)."""
import json
import urllib.request

from .files import save_whole
from .log import log
from .settings import UA


def _open(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30)


def _read(url):
    log.debug("Downloading %s", url)
    try:
        with _open(url) as r:
            return r.read()
    except Exception as e:
        log.warning("%s: %s", url, e)       # here, as some callers just try another address
        raise


def download_url(url, dest):
    """Saves the file in dest, whole or not at all."""
    content = _read(url)

    def save(path):
        with open(path, "wb") as f:
            f.write(content)

    save_whole(dest, save)


def get_json(url):
    return json.loads(_read(url))


def get_text(url):
    return _read(url).decode("utf-8")
