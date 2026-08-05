# utils/auth.py
# Handles JWT token creation and verification.
# JWT = JSON Web Token: a signed piece of text the client stores (e.g. in localStorage)
# and sends back with each request to prove who they are, without the server
# needing to store session data.

import jwt
import datetime
import sys
import os
from functools import wraps
from flask import request, jsonify

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from config import SECRET_KEY, JWT_EXPIRY_HOURS


def generate_token(user_id, email):
    """
    Creates a JWT token containing the user's id and email.
    'exp' sets an expiry time so the token stops working after JWT_EXPIRY_HOURS.
    """
    payload = {
        "user_id": user_id,
        "email": email,
        "exp": datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=JWT_EXPIRY_HOURS),
        "iat": datetime.datetime.now(datetime.timezone.utc),  # issued-at time
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm="HS256")
    return token


def decode_token(token):
    """
    Verifies a token's signature and expiry, and returns its payload if valid.
    Raises jwt exceptions if invalid/expired - the caller handles those.
    """
    return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])


def token_required(f):
    """
    Decorator to protect routes that require a logged-in user.
    Usage:
        @token_required
        def some_route(current_user_id):
            ...

    Expects the client to send the token in the request header like:
        Authorization: Bearer <token>
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")

        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Missing or malformed Authorization header"}), 401

        token = auth_header.split(" ")[1]

        try:
            payload = decode_token(token)
            current_user_id = payload["user_id"]
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token has expired, please log in again"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401

        # Pass the logged-in user's id into the wrapped route function
        return f(current_user_id, *args, **kwargs)

    return decorated
