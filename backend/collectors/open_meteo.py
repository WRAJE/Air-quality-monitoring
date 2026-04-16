"""Fetch air-quality metrics from Open-Meteo (open REST API, no API key)."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

import requests

from backend.config import USER_AGENT

OPEN_METEO_AIR = "https://air-quality-api.open-meteo.com/v1/air-quality"

_SESSION = requests.Session()
_SESSION.headers.update({"User-Agent": USER_AGENT})


def _get(params: dict[str, Any]) -> dict[str, Any]:
    r = _SESSION.get(OPEN_METEO_AIR, params=params, timeout=45)
    r.raise_for_status()
    return r.json()


def fetch_current(lat: float, lon: float, time_zone: str) -> dict[str, float | int]:
    """Current US AQI and pollutant concentrations for one coordinate pair."""
    data = _get(
        {
            "latitude": lat,
            "longitude": lon,
            "timezone": time_zone,
            "current": [
                "us_aqi",
                "pm10",
                "pm2_5",
                "carbon_monoxide",
                "nitrogen_dioxide",
                "sulphur_dioxide",
                "ozone",
            ],
        }
    )
    cur = data.get("current") or {}
    co_ug = float(cur.get("carbon_monoxide") or 0)
    return {
        "aqi": int(cur.get("us_aqi") or 0),
        "pm25": float(cur.get("pm2_5") or 0),
        "pm10": float(cur.get("pm10") or 0),
        "o3": float(cur.get("ozone") or 0),
        "no2": float(cur.get("nitrogen_dioxide") or 0),
        "so2": float(cur.get("sulphur_dioxide") or 0),
        "co": co_ug / 1000.0,
    }


def fetch_hourly_us_aqi(
    lat: float, lon: float, time_zone: str, past_days: int = 35
) -> list[tuple[str, float]]:
    """Return list of (local_date YYYY-MM-DD, daily_mean_us_aqi), chronologically ordered."""
    data = _get(
        {
            "latitude": lat,
            "longitude": lon,
            "timezone": time_zone,
            "hourly": ["us_aqi"],
            "past_days": past_days,
        }
    )
    hourly = data.get("hourly") or {}
    times: list[str] = hourly.get("time") or []
    aqis: list[float | None] = hourly.get("us_aqi") or []
    day_buckets: dict[str, list[float]] = defaultdict(list)
    for t, v in zip(times, aqis):
        if v is None:
            continue
        day = t[:10]
        day_buckets[day].append(float(v))
    ordered_days = sorted(day_buckets.keys())
    return [(d, sum(day_buckets[d]) / len(day_buckets[d])) for d in ordered_days]


