import json
import sqlite3
from contextlib import closing
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "app.db"


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with closing(get_conn()) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS listings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                price REAL NOT NULL,
                quantity INTEGER NOT NULL DEFAULT 1,
                category_id TEXT,
                condition TEXT,
                sku TEXT UNIQUE,
                image_urls TEXT,
                status TEXT NOT NULL DEFAULT 'draft',
                ebay_offer_id TEXT,
                ebay_listing_id TEXT,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
        conn.commit()


def save_listing(payload: dict) -> int:
    with closing(get_conn()) as conn:
        cur = conn.execute(
            """
            INSERT INTO listings(title, description, price, quantity, category_id, condition, sku, image_urls, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["title"],
                payload["description"],
                payload["price"],
                payload["quantity"],
                payload.get("category_id"),
                payload.get("condition"),
                payload["sku"],
                json.dumps(payload.get("image_urls", [])),
                payload.get("status", "draft"),
            ),
        )
        conn.commit()
        return cur.lastrowid


def update_listing_after_publish(listing_id: int, offer_id: str, listing_id_ebay: str | None, status: str):
    with closing(get_conn()) as conn:
        conn.execute(
            """
            UPDATE listings
            SET ebay_offer_id = ?, ebay_listing_id = ?, status = ?
            WHERE id = ?
            """,
            (offer_id, listing_id_ebay, status, listing_id),
        )
        conn.commit()


def list_listings():
    with closing(get_conn()) as conn:
        rows = conn.execute("SELECT * FROM listings ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]


def get_listing(listing_id: int):
    with closing(get_conn()) as conn:
        row = conn.execute("SELECT * FROM listings WHERE id = ?", (listing_id,)).fetchone()
        return dict(row) if row else None


def set_setting(key: str, value: str):
    with closing(get_conn()) as conn:
        conn.execute(
            "INSERT INTO settings(key, value) VALUES(?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, value),
        )
        conn.commit()


def get_setting(key: str, default=None):
    with closing(get_conn()) as conn:
        row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        return row[0] if row else default
