"""SQLite helpers: schema creation, seeds, and queries."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from typing import Any, Generator

from backend import cities as cities_mod
from backend.config import DATABASE_PATH


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


@contextmanager
def db_session() -> Generator[sqlite3.Connection, None, None]:
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    with db_session() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS cities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                en TEXT NOT NULL,
                country TEXT NOT NULL,
                lat REAL NOT NULL,
                lon REAL NOT NULL,
                time_zone TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS readings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                city_id INTEGER NOT NULL,
                recorded_at TEXT NOT NULL,
                aqi INTEGER,
                pm25 REAL,
                pm10 REAL,
                o3 REAL,
                no2 REAL,
                so2 REAL,
                co REAL,
                FOREIGN KEY (city_id) REFERENCES cities(id)
            );
            CREATE INDEX IF NOT EXISTS idx_readings_city_time
                ON readings (city_id, recorded_at DESC);

            CREATE TABLE IF NOT EXISTS history_daily (
                city_id INTEGER NOT NULL,
                day TEXT NOT NULL,
                avg_aqi REAL NOT NULL,
                PRIMARY KEY (city_id, day),
                FOREIGN KEY (city_id) REFERENCES cities(id)
            );

            CREATE TABLE IF NOT EXISTS compliance_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                source_url TEXT NOT NULL,
                kind TEXT NOT NULL,
                detail TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS reference_scrapes (
                key TEXT PRIMARY KEY,
                payload_json TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );
            """
        )
        _seed_cities(conn)


def _seed_cities(conn: sqlite3.Connection) -> None:
    for c in cities_mod.CITIES:
        conn.execute(
            """
            INSERT OR IGNORE INTO cities (name, en, country, lat, lon, time_zone)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (c["name"], c["en"], c["country"], c["lat"], c["lon"], c["time_zone"]),
        )


def log_compliance(source_url: str, kind: str, detail: str) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        conn.execute(
            "INSERT INTO compliance_log (source_url, kind, detail, created_at) VALUES (?, ?, ?, ?)",
            (source_url, kind, detail, now),
        )


def save_reference_scrape(key: str, payload: dict[str, Any]) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO reference_scrapes (key, payload_json, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(key) DO UPDATE SET payload_json = excluded.payload_json,
                updated_at = excluded.updated_at
            """,
            (key, json.dumps(payload, ensure_ascii=False), now),
        )


def upsert_history_daily(city_id: int, series: list[tuple[str, float]]) -> None:
    with db_session() as conn:
        for day, avg_aqi in series:
            conn.execute(
                """
                INSERT INTO history_daily (city_id, day, avg_aqi)
                VALUES (?, ?, ?)
                ON CONFLICT(city_id, day) DO UPDATE SET avg_aqi = excluded.avg_aqi
                """,
                (city_id, day, avg_aqi),
            )


def insert_reading(
    city_id: int,
    aqi: int,
    pm25: float,
    pm10: float,
    o3: float,
    no2: float,
    so2: float,
    co: float,
) -> None:
    now = datetime.now(timezone.utc).isoformat()
    with db_session() as conn:
        conn.execute(
            """
            INSERT INTO readings (city_id, recorded_at, aqi, pm25, pm10, o3, no2, so2, co)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (city_id, now, aqi, pm25, pm10, o3, no2, so2, co),
        )


def latest_reading_subquery() -> str:
    return """
        SELECT r.* FROM readings r
        INNER JOIN (
            SELECT city_id, MAX(recorded_at) AS mx FROM readings GROUP BY city_id
        ) t ON r.city_id = t.city_id AND r.recorded_at = t.mx
    """


def fetch_cities_payload() -> list[dict[str, Any]]:
    """Build the JSON shape expected by air.html."""
    with db_session() as conn:
        rows = conn.execute(
            f"""
            SELECT c.id, c.name, c.en, c.country,
                   lr.aqi, lr.pm25, lr.pm10, lr.o3, lr.no2, lr.so2, lr.co
            FROM cities c
            LEFT JOIN ({latest_reading_subquery()}) lr ON lr.city_id = c.id
            ORDER BY c.id
            """
        ).fetchall()

        out: list[dict[str, Any]] = []
        for row in rows:
            cid = row["id"]
            hist = _history_arrays(conn, cid)
            out.append(
                {
                    "name": row["name"],
                    "en": row["en"],
                    "country": row["country"],
                    "aqi": int(row["aqi"] or 0),
                    "pm25": float(row["pm25"] or 0),
                    "pm10": float(row["pm10"] or 0),
                    "o3": float(row["o3"] or 0),
                    "no2": float(row["no2"] or 0),
                    "so2": float(row["so2"] or 0),
                    "co": float(row["co"] or 0),
                    "history7d": hist["history7d"],
                    "history30d": hist["history30d"],
                }
            )
        return out


def _history_arrays(conn: sqlite3.Connection, city_id: int) -> dict[str, list[int]]:
    rows = conn.execute(
        """
        SELECT day, avg_aqi FROM history_daily
        WHERE city_id = ?
        ORDER BY day ASC
        """,
        (city_id,),
    ).fetchall()
    vals = [int(round(r["avg_aqi"])) for r in rows]
    if len(vals) >= 30:
        return {"history7d": vals[-7:], "history30d": vals[-30:]}
    # Cold start / partial history: pad with last known or zeros then trim
    padded = ([vals[0]] * (30 - len(vals)) + vals) if vals else [0] * 30
    padded = padded[-30:]
    return {"history7d": padded[-7:], "history30d": padded}
