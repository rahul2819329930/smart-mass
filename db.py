"""SQLite storage for BMI history.

Locally the database is a file next to this script (smart_mass.db).
On Vercel the only writable folder is /tmp, so the file lives there.
Note: Vercel clears /tmp when the server goes to sleep, so history on the
live site is temporary.
"""

import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def get_db_path():
    if os.environ.get("SMART_MASS_DB"):
        return os.environ["SMART_MASS_DB"]
    if os.environ.get("VERCEL"):
        return "/tmp/smart_mass.db"
    return os.path.join(BASE_DIR, "smart_mass.db")


@contextmanager
def connect():
    """Open the database, commit on success, and always close it."""
    conn = sqlite3.connect(get_db_path())
    conn.row_factory = sqlite3.Row  # lets us use row["bmi"]
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db():
    with connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS records (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id    TEXT    NOT NULL,
                created_at TEXT    NOT NULL,
                age        INTEGER NOT NULL,
                height_cm  REAL    NOT NULL,
                weight_kg  REAL    NOT NULL,
                bmi        REAL    NOT NULL,
                category   TEXT    NOT NULL
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_records_user ON records (user_id)")


def save_record(user_id, age, height_cm, weight_kg, bmi, category):
    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    with connect() as conn:
        conn.execute(
            "INSERT INTO records (user_id, created_at, age, height_cm, weight_kg, bmi, category) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (user_id, created_at, age, round(height_cm, 1), round(weight_kg, 1), bmi, category),
        )


def get_history(user_id, limit=10):
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM records WHERE user_id = ? ORDER BY id DESC LIMIT ?",
            (user_id, limit),
        ).fetchall()
    return [dict(row) for row in rows]


def clear_history(user_id):
    with connect() as conn:
        conn.execute("DELETE FROM records WHERE user_id = ?", (user_id,))
