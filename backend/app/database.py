"""SQLite — persistance simple des tirages."""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

_default = Path(__file__).resolve().parent.parent / "data" / "loto.db"
DB_PATH = Path(os.environ.get("LOTO_DB_PATH", str(_default)))


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def _column_exists(conn, table: str, column: str) -> bool:
    cur = conn.execute(f"PRAGMA table_info({table})")
    return any(row[1] == column for row in cur.fetchall())


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS draws (
                id TEXT PRIMARY KEY,
                journal_label TEXT NOT NULL,
                R_hex TEXT NOT NULL,
                D_hex TEXT,
                J TEXT,
                G_json TEXT,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        # Migration : colonnes prix or + date tirage
        if not _column_exists(conn, "draws", "draw_date"):
            conn.execute("ALTER TABLE draws ADD COLUMN draw_date TEXT")
        if not _column_exists(conn, "draws", "gold_price"):
            conn.execute("ALTER TABLE draws ADD COLUMN gold_price REAL")
        conn.commit()


@contextmanager
def db_session():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
