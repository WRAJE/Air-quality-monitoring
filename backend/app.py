"""Flask application: REST API, static UI, and scheduled ingestion."""

from __future__ import annotations

import logging
import os
import threading
from pathlib import Path

from apscheduler.schedulers.background import BackgroundScheduler
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from backend import db
from backend.config import INGEST_INTERVAL_MINUTES
from backend.scrapers import robots_compliance, wikipedia_aqi
from backend.services import ingest

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent


def create_app() -> Flask:
    app = Flask(__name__, static_folder=str(ROOT), static_url_path="/assets")

    CORS(app, resources={r"/api/*": {"origins": "*"}})

    db.init_db()

    @app.get("/")
    def index():
        return send_from_directory(str(ROOT), "air.html")

    @app.get("/air.html")
    def air_html():
        return send_from_directory(str(ROOT), "air.html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "airscope-backend"})

    @app.get("/api/cities")
    def api_cities():
        return jsonify(db.fetch_cities_payload())

    @app.get("/api/compliance-log")
    def compliance_log():
        limit = min(int(request.args.get("limit", "20")), 100)
        with db.db_session() as conn:
            rows = conn.execute(
                """
                SELECT source_url, kind, detail, created_at
                FROM compliance_log
                ORDER BY id DESC
                LIMIT ?
                """,
                (limit,),
            ).fetchall()
        return jsonify([dict(r) for r in rows])

    @app.get("/api/reference/aqi-bands")
    def reference_bands():
        with db.db_session() as conn:
            row = conn.execute(
                "SELECT payload_json, updated_at FROM reference_scrapes WHERE key = ?",
                ("wikipedia_epa_aqi_bands",),
            ).fetchone()
        if not row:
            return jsonify({"bands": [], "updated_at": None})
        import json

        return jsonify({"updated_at": row["updated_at"], **json.loads(row["payload_json"])})

    @app.post("/api/refresh")
    def api_refresh():
        secret = os.environ.get("REFRESH_SECRET")
        if secret and request.headers.get("X-Refresh-Secret") != secret:
            return jsonify({"error": "unauthorized"}), 401
        result = ingest.ingest_all()
        return jsonify(result)

    return app


def _background_bootstrap() -> None:
    def compliance_and_reference() -> None:
        try:
            robots_compliance.check_and_log_all()
        except Exception:  # noqa: BLE001
            log.exception("robots compliance job")
        try:
            wikipedia_aqi.scrape_epa_aqi_bands()
        except Exception:  # noqa: BLE001
            log.exception("wikipedia reference scrape")

    threading.Thread(target=compliance_and_reference, daemon=True).start()
    threading.Thread(target=ingest.ingest_all, daemon=True).start()


def _start_scheduler(app: Flask) -> None:
    scheduler = BackgroundScheduler(daemon=True)
    scheduler.add_job(
        ingest.ingest_all,
        "interval",
        minutes=INGEST_INTERVAL_MINUTES,
        id="ingest_all",
        max_instances=1,
        replace_existing=True,
    )
    scheduler.start()
    app.scheduler = scheduler  # noqa: SLF001 — attach for optional introspection


app = create_app()
_background_bootstrap()
_start_scheduler(app)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")), debug=os.environ.get("FLASK_DEBUG") == "1")
