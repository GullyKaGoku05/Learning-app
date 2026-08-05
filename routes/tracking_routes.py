# routes/tracking_routes.py
# API endpoint for logging clickstream events sent from the frontend.

import sys
import os
import jwt
from flask import Blueprint, request, jsonify

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from models.clickstream import log_event
from utils.auth import decode_token

tracking_bp = Blueprint("tracking", __name__)


def _get_user_id_if_logged_in():
    """
    Tries to extract a user_id from the Authorization header if present.
    Unlike @token_required, this does NOT reject the request if there's no token -
    we still want to track anonymous/pre-login activity (e.g. viewing the login page).
    """
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return None
    token = auth_header.split(" ")[1]
    try:
        payload = decode_token(token)
        return payload["user_id"]
    except jwt.PyJWTError:
        return None


@tracking_bp.route("/api/track", methods=["POST"])
def track_event():
    """
    Logs a single clickstream event.
    Expects JSON body, e.g.:
    {
        "session_id": "abc123",
        "event_type": "button_click",
        "element_id": "start-lesson-btn",
        "page_url": "/lesson/3",
        "metadata": { "extra": "any details" }
    }
    """
    data = request.get_json(silent=True) or {}

    event_type = data.get("event_type")
    if not event_type:
        return jsonify({"error": "event_type is required"}), 400

    user_id = _get_user_id_if_logged_in()

    log_event(
        user_id=user_id,
        session_id=data.get("session_id"),
        event_type=event_type,
        element_id=data.get("element_id"),
        page_url=data.get("page_url"),
        metadata=data.get("metadata"),
    )

    # Respond quickly with minimal data - tracking should never slow down the UI
    return jsonify({"status": "logged"}), 201
