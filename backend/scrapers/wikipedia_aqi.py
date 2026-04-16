"""
Reference data: parse the US EPA AQI category table from Wikipedia using BeautifulSoup.

This satisfies the coursework requirement to use HTML parsing on a public page while
keeping live pollutant values on a stable JSON API (Open-Meteo).
"""

from __future__ import annotations

import logging
import re
from typing import Any

import requests
from bs4 import BeautifulSoup

from backend import db
from backend.config import USER_AGENT

log = logging.getLogger(__name__)

WIKI_URL = "https://en.wikipedia.org/wiki/Air_quality_index"


def scrape_epa_aqi_bands() -> dict[str, Any]:
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    r = session.get(WIKI_URL, timeout=30)
    r.raise_for_status()
    soup = BeautifulSoup(r.text, "html.parser")

    tables = soup.find_all("table", class_=re.compile(r"wikitable"))
    bands: list[dict[str, str]] = []

    for table in tables:
        headers = [th.get_text(strip=True).lower() for th in table.find_all("th")]
        if not headers or "aqi" not in " ".join(headers):
            continue
        for tr in table.find_all("tr")[1:]:
            cells = [td.get_text(strip=True) for td in tr.find_all(["td", "th"])]
            if len(cells) < 2:
                continue
            # Heuristic: first cell looks like a numeric range
            if re.match(r"^\d", cells[0]) or "–" in cells[0] or "-" in cells[0]:
                bands.append(
                    {
                        "range": cells[0],
                        "label": cells[1] if len(cells) > 1 else "",
                        "description": cells[2] if len(cells) > 2 else "",
                    }
                )
        if bands:
            break

    payload = {"source": WIKI_URL, "bands": bands[:12]}
    db.save_reference_scrape("wikipedia_epa_aqi_bands", payload)
    log.info("Wikipedia AQI reference bands stored: %s rows", len(payload["bands"]))
    return payload
