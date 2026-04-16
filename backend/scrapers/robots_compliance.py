"""Fetch and record robots.txt from data sources (compliance audit trail)."""

from __future__ import annotations

import logging

import requests

from backend import db
from backend.config import USER_AGENT

log = logging.getLogger(__name__)

SOURCES = (
    "https://aqicn.org/robots.txt",
    "https://open-meteo.com/robots.txt",
)


def check_and_log_all() -> None:
    session = requests.Session()
    session.headers.update({"User-Agent": USER_AGENT})
    for url in SOURCES:
        try:
            r = session.get(url, timeout=20)
            snippet = (r.text or "")[:2000]
            db.log_compliance(
                url,
                "robots_txt",
                f"status={r.status_code} len={len(r.text or '')}\n{snippet}",
            )
        except Exception as exc:  # noqa: BLE001
            log.warning("robots fetch failed %s: %s", url, exc)
            db.log_compliance(url, "robots_txt_error", str(exc))
