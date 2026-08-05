# config.py
# Central place for all app configuration.
# Keeping settings here means we don't hardcode values across multiple files.

import os

# Secret key used to sign JWT tokens.
# In a real production app, this should come from an environment variable
# and never be committed to Git. For a student project, a hardcoded value is fine,
# but we still read from env var first as good practice.
SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-this")

# Path to the SQLite database file.
# SQLite stores the entire database as a single file on disk - no server needed.
DATABASE_PATH = os.path.join(os.path.dirname(__file__), "database", "learning_app.db")

# How long a JWT login token stays valid, in hours.
JWT_EXPIRY_HOURS = 24
