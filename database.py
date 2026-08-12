"""
SQLite storage for registered students.

Table `users`:
    id              INTEGER PRIMARY KEY
    name            TEXT       -- student name entered on the web form
    phone_number    TEXT       -- +91XXXXXXXXXX
    ms_account_id   TEXT       -- Microsoft 'oid' claim, unique per MS account
    token_cache     TEXT       -- serialized MSAL token cache (JSON string)
    created_at      TEXT
"""

import sqlite3
import datetime
from contextlib import contextmanager

import config


def init_db():
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone_number TEXT NOT NULL,
                ms_account_id TEXT UNIQUE NOT NULL,
                token_cache TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


@contextmanager
def get_conn():
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def upsert_user(name: str, phone_number: str, ms_account_id: str, token_cache: str):
    with get_conn() as conn:
        existing = conn.execute(
            "SELECT id FROM users WHERE ms_account_id = ?", (ms_account_id,)
        ).fetchone()
        if existing:
            conn.execute(
                """UPDATE users SET name = ?, phone_number = ?, token_cache = ?
                   WHERE ms_account_id = ?""",
                (name, phone_number, token_cache, ms_account_id),
            )
        else:
            conn.execute(
                """INSERT INTO users (name, phone_number, ms_account_id, token_cache, created_at)
                   VALUES (?, ?, ?, ?, ?)""",
                (name, phone_number, ms_account_id, token_cache, datetime.datetime.utcnow().isoformat()),
            )
        conn.commit()


def get_all_users():
    with get_conn() as conn:
        rows = conn.execute("SELECT * FROM users").fetchall()
        return [dict(r) for r in rows]


def update_token_cache(ms_account_id: str, token_cache: str):
    with get_conn() as conn:
        conn.execute(
            "UPDATE users SET token_cache = ? WHERE ms_account_id = ?",
            (token_cache, ms_account_id),
        )
        conn.commit()
