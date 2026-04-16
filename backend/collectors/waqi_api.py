"""Optional WAQI token-based feed (JSON API). Not HTML scraping."""

from __future__ import annotations

from typing import Any

import requests

from backend.config import USER_AGENT, WAQI_TOKEN

_SESSION = requests.Session()
_SESSION.headers.update({"User-Agent": USER_AGENT})


def fetch_city_feed(city_slug: str) -> dict[str, Any] | None:
    """
    city_slug example: 'shanghai' or numeric station @1437.
    Requires WAQI_TOKEN; returns None if token missing or error.
    """
    if not WAQI_TOKEN:
        return None
    url = f"https://api.waqi.info/feed/{city_slug}/"
    r = _SESSION.get(url, params={"token": WAQI_TOKEN}, timeout=30)
    if not r.ok:
        return None
    body = r.json()
    if body.get("status") != "ok":
        return None
    return body.get("data") or {}
