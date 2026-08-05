# routes/quiz_routes.py
# API endpoints for viewing quiz questions and submitting answers.

import sys
import os
from flask import Blueprint, request, jsonify

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from models.quiz import get_quizzes_by_content, get_quiz_by_id, save_attempt
from utils.auth import token_required

quiz_bp = Blueprint("quiz", __name__)


@quiz_bp.route("/api/quizzes/<int:content_id>", methods=["GET"])
@token_required
def get_quizzes(current_user_id, content_id):
    """
    Returns all quiz questions for a given lesson.
    Note: we do NOT send the correct_option field to the client,
    otherwise a user could just read it from the API response.
    """
    quizzes = get_quizzes_by_content(content_id)

    safe_quizzes = []
    for q in quizzes:
        q_dict = dict(q)
        q_dict.pop("correct_option", None)  # hide the answer from the client
        safe_quizzes.append(q_dict)

    return jsonify(safe_quizzes), 200


@quiz_bp.route("/api/quizzes/submit", methods=["POST"])
@token_required
def submit_quiz(current_user_id):
    """
    Submits an answer to a quiz question.
    Expects JSON body: { "quiz_id": 1, "selected_option": "b" }
    The server checks correctness itself - never trust the client to self-grade.
    """
    data = request.get_json(silent=True) or {}
    quiz_id = data.get("quiz_id")
    # Use "or ''" (not just a default) so this is also safe if the client
    # sends selected_option explicitly as null, not just omits it.
    selected_option = (data.get("selected_option") or "").strip().lower()

    if not quiz_id or selected_option not in ("a", "b", "c", "d"):
        return jsonify({"error": "quiz_id and a valid selected_option (a/b/c/d) are required"}), 400

    quiz = get_quiz_by_id(quiz_id)
    if quiz is None:
        return jsonify({"error": "Quiz question not found"}), 404

    is_correct = (selected_option == quiz["correct_option"].strip().lower())

    save_attempt(current_user_id, quiz_id, selected_option, is_correct)

    return jsonify({
        "is_correct": is_correct,
        "correct_option": quiz["correct_option"]  # reveal it now that they've answered
    }), 200
