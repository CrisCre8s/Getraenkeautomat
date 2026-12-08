import sqlite3
from contextlib import contextmanager
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "datenbank.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"

COIN_VALUES = (10, 20, 50, 100, 200)

DEFAULT_DRINKS = (
    ("Cola", 150, 8, 20),
    ("Fanta", 150, 8, 20),
    ("Sprite", 140, 8, 20),
    ("Wasser", 100, 8, 20),
    ("Eistee", 180, 8, 20),
    ("Energy", 200, 8, 20),
)


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def transaction():
    """Fasst mehrere Datenbankänderungen zu einer Transaktion zusammen.

    Läuft der with-Block ohne Fehler durch, wird alles gemeinsam gespeichert
    (Commit). Tritt ein Fehler auf, wird alles rückgängig gemacht (Rollback).
    Die Verbindung wird in jedem Fall geschlossen.
    """
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db() -> None:
    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(f"Schema-Datei nicht gefunden unter: {SCHEMA_PATH}")

    with get_connection() as conn:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            conn.executescript(f.read())
        _migrate_legacy_tables(conn)
        _ensure_max_stock_column(conn)
        _ensure_coin_rows(conn)
        _seed_drinks_if_empty(conn)
        _seed_change_if_empty(conn)


def _table_columns(conn: sqlite3.Connection, table_name: str) -> list[str]:
    return [row[1] for row in conn.execute(f"PRAGMA table_info({table_name})")]


def _migrate_legacy_tables(conn: sqlite3.Connection) -> None:
    deposit_columns = _table_columns(conn, "deposit_vault")
    if deposit_columns and "quantity" not in deposit_columns:
        conn.execute("ALTER TABLE deposit_vault RENAME TO deposit_vault_old")
        conn.execute(
            """
            CREATE TABLE deposit_vault (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cents_value INTEGER NOT NULL UNIQUE,
                quantity INTEGER NOT NULL DEFAULT 0
            )
            """
        )
        conn.execute(
            """
            INSERT INTO deposit_vault (cents_value, quantity)
            SELECT cents_value, COUNT(*)
            FROM deposit_vault_old
            GROUP BY cents_value
            """
        )
        conn.execute("DROP TABLE deposit_vault_old")

    sales_columns = _table_columns(conn, "sales_log")
    if sales_columns and "drink_name" not in sales_columns:
        conn.execute("ALTER TABLE sales_log ADD COLUMN drink_name TEXT NOT NULL DEFAULT ''")
        conn.execute(
            """
            UPDATE sales_log
            SET drink_name = COALESCE(
                (SELECT name FROM drinks WHERE drinks.id = sales_log.drink_id),
                'Unbekannt'
            )
            WHERE drink_name = ''
            """
        )

    conn.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_change_cents ON change_vault(cents_value)"
    )
    conn.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS idx_deposit_cents ON deposit_vault(cents_value)"
    )


def _ensure_max_stock_column(conn: sqlite3.Connection) -> None:
    columns = _table_columns(conn, "drinks")
    if "max_stock" not in columns:
        conn.execute(
            "ALTER TABLE drinks ADD COLUMN max_stock INTEGER NOT NULL DEFAULT 20"
        )
    conn.execute(
        """
        UPDATE drinks
        SET max_stock = stock_quantity
        WHERE max_stock < stock_quantity
        """
    )


def _ensure_coin_rows(conn: sqlite3.Connection) -> None:
    for value in COIN_VALUES:
        conn.execute(
            "INSERT OR IGNORE INTO change_vault (cents_value, quantity) VALUES (?, 0)",
            (value,),
        )
        conn.execute(
            "INSERT OR IGNORE INTO deposit_vault (cents_value, quantity) VALUES (?, 0)",
            (value,),
        )


def _seed_drinks_if_empty(conn: sqlite3.Connection) -> None:
    count = conn.execute("SELECT COUNT(*) FROM drinks").fetchone()[0]
    if count:
        return
    conn.executemany(
        "INSERT INTO drinks (name, price_cents, stock_quantity, max_stock) VALUES (?, ?, ?, ?)",
        DEFAULT_DRINKS,
    )


def _seed_change_if_empty(conn: sqlite3.Connection) -> None:
    total = conn.execute("SELECT COALESCE(SUM(quantity), 0) FROM change_vault").fetchone()[0]
    if total:
        return
    conn.execute("UPDATE change_vault SET quantity = 10")
