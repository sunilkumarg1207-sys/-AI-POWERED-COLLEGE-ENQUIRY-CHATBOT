"""Simple SQLite database helper functions for the Flask app."""

import sqlite3
from pathlib import Path
from flask import current_app, g


def get_db() -> sqlite3.Connection:
    """Return a SQLite connection for the current request."""
    if "db" not in g:
        db_path = Path(current_app.config["DATABASE_PATH"])
        db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        g.db = conn
    return g.db


def close_db(exception=None) -> None:
    """Close the SQLite connection at the end of a request."""
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_app(app) -> None:
    """Register database teardown with the Flask app."""
    app.teardown_appcontext(close_db)


def get_college_info_map() -> dict:
    """Return college_info table as a simple {info_key: info_value} dictionary."""
    rows = get_db().execute("SELECT info_key, info_value FROM college_info").fetchall()
    return {row["info_key"]: row["info_value"] for row in rows}
