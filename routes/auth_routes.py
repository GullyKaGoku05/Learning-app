# routes/auth_routes.py
# API endpoints for registration and login.

import sys
import os
from flask import Blueprint, request, jsonify

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from models.user import create_user, get_user_by_email, verify_password
from utils.auth import generate_token

# A Blueprint groups related routes together so app.py can register them cleanly.
auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/api/register", methods=["POST"])
def register():
    """
    Registers a new user.
    Expects JSON body: { "name": "...", "email": "...", "password": "..." }
    """
    data = request.get_json(silent=True) or {}
    # "or ''" guards against the client sending these fields as null,
    # not just omitting them - .strip() would otherwise crash on None.
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    # Basic validation
    if not name or not email or not password:
        return jsonify({"error": "name, email and password are all required"}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters"}), 400

    user_id = create_user(name, email, password)

    if user_id is None:
        return jsonify({"error": "An account with this email already exists"}), 409

    return jsonify({"message": "User registered successfully", "user_id": user_id}), 201


@auth_bp.route("/api/login", methods=["POST"])
def login():
    """
    Logs a user in.
    Expects JSON body: { "email": "...", "password": "..." }
    Returns a JWT token on success, which the frontend must store
    (e.g. in localStorage) and send in the Authorization header on future requests.
    """
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "email and password are required"}), 400

    user = get_user_by_email(email)

    # Check both "user exists" and "password matches" without revealing which one failed
    # (better security practice - don't tell attackers whether the email exists)
    if user is None or not verify_password(user, password):
        return jsonify({"error": "Invalid email or password"}), 401

    token = generate_token(user["id"], user["email"])

    return jsonify({
        "message": "Login successful",
        "token": token,
        "user": {"id": user["id"], "name": user["name"], "email": user["email"]}
    }), 200
