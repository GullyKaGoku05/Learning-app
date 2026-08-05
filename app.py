# app.py
# Main entry point for the Learning App backend.
# Run with: python app.py

import os
from flask import Flask

from config import DATABASE_PATH
from database.db import init_db
from routes.auth_routes import auth_bp
from routes.content_routes import content_bp
from routes.quiz_routes import quiz_bp
from routes.tracking_routes import tracking_bp
from routes.pages_routes import pages_bp


def create_app():
    """
    Application factory: builds and configures the Flask app.
    Using a factory function (instead of a bare global app) is a common
    Flask best practice - it makes testing easier later.
    """
    app = Flask(__name__)

    # Register each group of routes (blueprints) with the app
    app.register_blueprint(auth_bp)
    app.register_blueprint(content_bp)
    app.register_blueprint(quiz_bp)
    app.register_blueprint(tracking_bp)
    app.register_blueprint(pages_bp)

    @app.route("/api/health", methods=["GET"])
    def health_check():
        """Simple endpoint to confirm the server is running."""
        return {"status": "ok"}, 200

    return app


app = create_app()

if __name__ == "__main__":
    # If the database file doesn't exist yet, create it automatically
    if not os.path.exists(DATABASE_PATH):
        print("Database not found - creating it now...")
        init_db()

    # debug=True auto-reloads on code changes - handy during development,
    # but should be turned off (False) in a real production deployment.
    app.run(debug=True, port=5000)
