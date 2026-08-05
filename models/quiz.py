# models/quiz.py
# Handles all database operations related to quizzes and quiz attempts.

import sys
import os

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from database.db import get_db_connection


def get_quizzes_by_content(content_id):
    """Returns all quiz questions linked to a given lesson."""
    conn = get_db_connection()
    rows = conn.execute(
        "SELECT * FROM quizzes WHERE content_id = ?", (content_id,)
    ).fetchall()
    conn.close()
    return rows


def get_quiz_by_id(quiz_id):
    """Returns a single quiz question by id, or None if not found."""
    conn = get_db_connection()
    row = conn.execute("SELECT * FROM quizzes WHERE id = ?", (quiz_id,)).fetchone()
    conn.close()
    return row


def save_attempt(user_id, quiz_id, selected_option, is_correct):
    """
    Records a user's answer to a quiz question.
    is_correct is stored as 1 (true) or 0 (false) since SQLite has no boolean type.
    """
    conn = get_db_connection()
    conn.execute(
        """INSERT INTO quiz_attempts (user_id, quiz_id, selected_option, is_correct)
           VALUES (?, ?, ?, ?)""",
        (user_id, quiz_id, selected_option, 1 if is_correct else 0),
    )
    conn.commit()
    conn.close()
