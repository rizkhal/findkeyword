import sqlite3
import json
from datetime import datetime, timedelta
from threading import Thread

DB_PATH = "cache.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS cache_table (
            key TEXT PRIMARY KEY,
            payload TEXT,
            updated_at TEXT
        )
    """)
    conn.commit()
    conn.close()

def set_cache(key, payload):
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        INSERT OR REPLACE INTO cache_table (key, payload, updated_at)
        VALUES (?, ?, ?)
    """, (key, json.dumps(payload), datetime.utcnow().isoformat()))
    conn.commit()
    conn.close()

def get_cache(key):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute("SELECT payload, updated_at FROM cache_table WHERE key = ?", (key,)).fetchone()
    conn.close()

    if not row:
        return None

    payload, updated_at = row
    return {
        "payload": json.loads(payload),
        "updated_at": datetime.fromisoformat(updated_at)
    }
