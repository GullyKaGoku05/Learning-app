# models/user.py
# Handles all database operations related to users: creating and fetching them.

import sys
import os
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from database.db import get_db_connection


def create_user(name, email, password):
    """
    Registers a new user.
    The password is hashed before storing - we NEVER store plain text passwords.
    Returns the new user's id, or None if the email is already taken.
    """
    password_hash = generate_password_hash(password)
    conn = get_db_connection()
    try:
        cursor = conn.execute(
            "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
            (name, email, password_hash),
        )
        conn.commit()
        new_user_id = cursor.lastrowid
        return new_user_id
    except sqlite3.IntegrityError:
        # This means the UNIQUE constraint on "email" failed - it's already registered.
        # We catch this specific error (not a bare Exception) so real bugs elsewhere
        # aren't accidentally hidden.
        return None
    finally:
        conn.close()


def get_user_by_email(email):
    """Fetches a user row by email. Returns None if not found."""
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()
    return user


def get_user_by_id(user_id):
    """Fetches a user row by id. Returns None if not found."""
    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    return user


def verify_password(user_row, password):
    """Checks a plain text password against the stored hash."""
    return check_password_hash(user_row["password_hash"], password)
