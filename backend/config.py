"""Application configuration from environment variables."""

import os
from pathlib import Path

from dotenv import load_dotenv

_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(_ROOT / ".env")


def _db_path() -> str:
    url = os.environ.get("DATABASE_URL", "sqlite:///instance/airscope.sqlite3")
    if url.startswith("sqlite:///"):
        rel = url.replace("sqlite:///", "", 1)
        p = Path(rel)
        if not p.is_absolute():
            p = _ROOT / p
        p.parent.mkdir(parents=True, exist_ok=True)
        return str(p)
    raise ValueError("Only sqlite:/// URLs are supported in this project template.")


DATABASE_PATH = _db_path()
REQUEST_DELAY_SEC = float(os.environ.get("REQUEST_DELAY_SEC", "2"))
INGEST_INTERVAL_MINUTES = int(os.environ.get("INGEST_INTERVAL_MINUTES", "30"))
WAQI_TOKEN = os.environ.get("WAQI_TOKEN", "").strip() or None
USER_AGENT = os.environ.get(
    "HTTP_USER_AGENT",
    "AirScope/1.0 (+https://github.com/; academic air-quality dashboard)",
)
