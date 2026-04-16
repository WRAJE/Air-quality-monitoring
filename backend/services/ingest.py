"""Pull external air-quality data, persist readings and daily history."""

from __future__ import annotations

import logging
import time
from typing import Any

from backend import db
from backend.cities import CITIES
from backend.collectors import open_meteo
from backend.config import REQUEST_DELAY_SEC

log = logging.getLogger(__name__)


def ingest_one_city(meta: dict[str, Any]) -> None:
    """Fetch Open-Meteo for one city and write DB rows."""
    lat, lon, tz = meta["lat"], meta["lon"], meta["time_zone"]
    name = meta["name"]

    current = open_meteo.fetch_current(lat, lon, tz)
    daily_series = open_meteo.fetch_hourly_us_aqi(lat, lon, tz, past_days=40)

    with db.db_session() as conn:
        row = conn.execute("SELECT id FROM cities WHERE name = ?", (name,)).fetchone()
        if not row:
            log.warning("Unknown city in DB: %s", name)
            return
        city_id = int(row["id"])

    db.insert_reading(
        city_id,
        int(current["aqi"]),
        float(current["pm25"]),
        float(current["pm10"]),
        float(current["o3"]),
        float(current["no2"]),
        float(current["so2"]),
        float(current["co"]),
    )

    db.upsert_history_daily(city_id, daily_series)
    log.info("Ingested %s AQI=%s", name, current["aqi"])


def ingest_all() -> dict[str, Any]:
    """Sequential ingest with polite delay between cities."""
    errors: list[str] = []
    for meta in CITIES:
        try:
            ingest_one_city(meta)
        except Exception as exc:  # noqa: BLE001 — log and continue other cities
            log.exception("Ingest failed for %s", meta.get("name"))
            errors.append(f"{meta.get('name')}: {exc}")
        time.sleep(REQUEST_DELAY_SEC)
    return {"ok": len(errors) == 0, "errors": errors}
