# models/clickstream.py
# Handles storing clickstream events - every tracked user interaction.
# This is the core data-tracking requirement of the assignment.

import sys
import os
import json

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from database.db import get_db_connection


def log_event(user_id, session_id, event_type, element_id, page_url, metadata=None):
    """
    Inserts one clickstream event into the database.

    user_id     - who triggered the event (can be None if not logged in yet)
    session_id  - a random id generated per browser session, so we can group
                  events even if the user is not logged in
    event_type  - what kind of event, e.g. 'page_view', 'click', 'video_play', 'quiz_submit'
    element_id  - which button/link/element caused it (optional)
    page_url    - which page it happened on
    metadata    - a dict of any extra details, stored as a JSON string
    """
    metadata_json = json.dumps(metadata) if metadata else None

    conn = get_db_connection()
    conn.execute(
        """INSERT INTO clickstream_events
           (user_id, session_id, event_type, element_id, page_url, metadata)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (user_id, session_id, event_type, element_id, page_url, metadata_json),
    )
    conn.commit()
    conn.close()


def get_all_events(limit=100):
    """
    Returns the most recent clickstream events (useful for an admin/analytics view).
    """
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT * FROM clickstream_events ORDER BY timestamp DESC LIMIT ?", (limit,)
    ).fetchall()
    conn.close()
    return rows
