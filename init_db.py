"""Initialize the SQLite database using schema.sql and seed.sql.

Run:
    python init_db.py
"""

import os
import sqlite3
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("DATABASE_PATH", "instance/college_chatbot.db"))
if not DB_PATH.is_absolute():
    DB_PATH = BASE_DIR / DB_PATH


def init_database() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    schema_sql = (BASE_DIR / "schema.sql").read_text(encoding="utf-8")
    seed_sql = (BASE_DIR / "seed.sql").read_text(encoding="utf-8")

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("PRAGMA foreign_keys = ON;")
        conn.executescript(schema_sql)
        conn.executescript(seed_sql)
        conn.commit()
        print(f"Database initialized successfully at: {DB_PATH}")
    finally:
        conn.close()


if __name__ == "__main__":
    init_database()
