# routes/content_routes.py
# API endpoints for viewing learning content (lessons).

import sys
import os
from flask import Blueprint, jsonify

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from models.content import get_all_content, get_content_by_id
from utils.auth import token_required

content_bp = Blueprint("content", __name__)


def _row_to_dict(row):
    """Converts a sqlite3.Row into a plain dict so jsonify can serialize it."""
    return dict(row)


@content_bp.route("/api/lessons", methods=["GET"])
@token_required
def list_lessons(current_user_id):
    """
    Returns all lessons, in order.
    Protected route: requires a valid JWT (current_user_id is injected by the decorator).
    """
    lessons = get_all_content()
    return jsonify([_row_to_dict(l) for l in lessons]), 200


@content_bp.route("/api/lessons/<int:lesson_id>", methods=["GET"])
@token_required
def get_lesson(current_user_id, lesson_id):
    """Returns a single lesson's full details (text/video)."""
    lesson = get_content_by_id(lesson_id)
    if lesson is None:
        return jsonify({"error": "Lesson not found"}), 404
    return jsonify(_row_to_dict(lesson)), 200
