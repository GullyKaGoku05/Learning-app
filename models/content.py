# models/content.py
# Handles all database operations related to learning content (lessons).

import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from database.db import get_db_connection


def get_all_content():
    """Returns all lessons, ordered by order_index (the intended sequence)."""
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM content ORDER BY order_index ASC").fetchall()
    conn.close()
    return rows


def get_content_by_id(content_id):
    """Returns a single lesson by id, or None if not found."""
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM content WHERE id = ?", (content_id,)).fetchone()
    conn.close()
    return row
