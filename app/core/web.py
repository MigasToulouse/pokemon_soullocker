"""HTTP helpers (every download goes through here, with the same User-Agent)."""
from __future__ import annotations

import http.client
import json
import urllib.request
from typing import Any

from .files import save_whole
from .log import log
from .settings import UA


def _open(url: str) -> http.client.HTTPResponse:
    if not url.startswith("https://"):      # never file: or another kind of address
        raise ValueError(f"Only https addresses are downloaded: {url}")
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30)  # noqa: S310 (https only)


def _read(url: str) -> bytes:
    log.debug("Downloading %s", url)
    try:
        with _open(url) as r:
            return r.read()
    except Exception as e:
        log.warning("%s: %s", url, e)       # here, as some callers just try another address
        raise


def download_url(url: str, dest: str) -> None:
    """Saves the file in dest, whole or not at all."""
    content = _read(url)

    def save(path: str) -> None:
        with open(path, "wb") as f:
            f.write(content)

    save_whole(dest, save)


def get_json(url: str) -> Any:
    return json.loads(_read(url))


def get_text(url: str) -> str:
    return _read(url).decode("utf-8")
