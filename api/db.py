import os
import sys
import importlib.util
from config.database import get_conn

MIGRATIONS_DIR = "migrations"

def ensure_migrations_table(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS migrations (
            id INT AUTO_INCREMENT PRIMARY KEY,
            migration VARCHAR(255) UNIQUE,
            batch INT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

def get_migration_files():
    return sorted(
        f for f in os.listdir(MIGRATIONS_DIR)
        if f.endswith(".py")
    )

def load_migration(path):
    spec = importlib.util.spec_from_file_location("migration", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

def migrate():
    conn = get_conn()
    cur = conn.cursor()
    ensure_migrations_table(cur)

    cur.execute("SELECT migration FROM migrations")
    ran = {row[0] for row in cur.fetchall()}

    files = get_migration_files()
    batch = 1
    cur.execute("SELECT MAX(batch) FROM migrations")
    last_batch = cur.fetchone()[0]
    if last_batch:
        batch = last_batch + 1

    for f in files:
        if f in ran:
            continue

        print(f"→ Migrating {f}")
        module = load_migration(f"{MIGRATIONS_DIR}/{f}")
        module.up(cur)

        cur.execute(
            "INSERT INTO migrations (migration, batch) VALUES (%s, %s)",
            (f, batch)
        )

    conn.close()

def rollback():
    conn = get_conn()
    cur = conn.cursor()
    ensure_migrations_table(cur)

    cur.execute("SELECT MAX(batch) FROM migrations")
    batch = cur.fetchone()[0]
    if not batch:
        print("Nothing to rollback")
        return

    cur.execute(
        "SELECT migration FROM migrations WHERE batch=%s ORDER BY id DESC",
        (batch,)
    )

    for (f,) in cur.fetchall():
        print(f"← Rolling back {f}")
        module = load_migration(f"{MIGRATIONS_DIR}/{f}")
        module.down(cur)

        cur.execute(
            "DELETE FROM migrations WHERE migration=%s",
            (f,)
        )

    conn.close()

if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else None

    if cmd == "migrate":
        migrate()
    elif cmd == "rollback":
        rollback()
    else:
        print("Usage: python migrate.py [migrate|rollback]")
