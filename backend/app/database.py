import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]
DB_SETTING = os.getenv("DATABASE_PATH", "./meetmind.db")
DB_PATH = Path(DB_SETTING)
if not DB_PATH.is_absolute():
    DB_PATH = BASE_DIR / DB_PATH

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS meetings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                transcript TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS action_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                meeting_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                owner TEXT,
                deadline TEXT,
                confidence REAL NOT NULL,
                commitment_type TEXT NOT NULL,
                evidence_quote TEXT NOT NULL,
                evidence_speaker TEXT,
                status TEXT NOT NULL DEFAULT 'needs_review',
                FOREIGN KEY(meeting_id) REFERENCES meetings(id) ON DELETE CASCADE
            )
        """)
        conn.commit()
