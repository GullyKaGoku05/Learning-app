# database/db.py
# Handles connecting to the SQLite database.
# All model files use get_db_connection() so we don't repeat connection logic.

import sqlite3
import os
import sys

# Allow importing config.py from the project root
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from config import DATABASE_PATH


def get_db_connection():
    """
    Opens a connection to the SQLite database file.
    row_factory = sqlite3.Row lets us access columns by name (e.g. row['email'])
    instead of only by index (e.g. row[1]), which is much easier to read.
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Creates all tables by running schema.sql.
    Safe to run multiple times because schema.sql uses "CREATE TABLE IF NOT EXISTS".
    """
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    conn = get_db_connection()
    with open(schema_path, "r") as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()
    print(f"Database initialized at {DATABASE_PATH}")


if __name__ == "__main__":
    # Allows running: python database/db.py  to set up the database manually
    init_db()
