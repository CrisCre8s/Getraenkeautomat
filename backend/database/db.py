import sqlite3
from pathlib import Path

# Basisordner de rDatenbank festlegen (backend/database)
BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR / "datenbank.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"


def get_connection() -> sqlite3.Connection:
    """Erstellt eine neue Verbindung zur Datenbank."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(f"Schema-Datei nicht gefunden unter: {SCHEMA_PATH}")

    with get_connection() as conn:
        with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
            conn.executescript(f.read())

            