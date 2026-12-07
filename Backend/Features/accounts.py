import re
import sqlite3
from datetime import date

from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash, generate_password_hash

from Backend.db_connection import get_db_connection

accounts_bp = Blueprint("accounts", __name__)


def _account_payload(user):
    return {
        "user_id": user["user_id"],
        "username": user["username"],
        "bio": user["bio"],
        "profile_picture": user["profile_picture"],
    }


@accounts_bp.route("/api/accounts/register", methods=["POST"])
def register_account():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON body is required"}), 400

    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    if not all(isinstance(value, str) for value in (username, email, password)):
        return jsonify({"error": "Username, email, and password are required"}), 400

    username, email = username.strip(), email.strip().lower()
    if not 2 <= len(username) <= 50 or not re.fullmatch(r"[\w.-]+", username):
        return jsonify({"error": "Username must be 2–50 letters, numbers, dots, dashes, or underscores"}), 400
    if len(email) > 255 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return jsonify({"error": "Enter a valid email address"}), 400
    if len(password) < 8:
        return jsonify({"error": "Password must be at least 8 characters"}), 400

    connection = get_db_connection()
    try:
        cursor = connection.execute(
            """
            INSERT INTO Users (username, email, password, created)
            VALUES (?, ?, ?, ?)
            """,
            (username, email, generate_password_hash(password), date.today().isoformat()),
        )
        connection.commit()
        user = connection.execute(
            "SELECT user_id, username, bio, profile_picture FROM Users WHERE user_id = ?",
            (cursor.lastrowid,),
        ).fetchone()
        return jsonify(_account_payload(user)), 201
    except sqlite3.IntegrityError:
        connection.rollback()
        return jsonify({"error": "That username or email is already registered"}), 409
    finally:
        connection.close()


@accounts_bp.route("/api/accounts/login", methods=["POST"])
def login_account():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON body is required"}), 400

    identity = data.get("identity")
    password = data.get("password")
    if not isinstance(identity, str) or not isinstance(password, str) or not identity.strip():
        return jsonify({"error": "Email or username and password are required"}), 400

    connection = get_db_connection()
    try:
        user = connection.execute(
            """
            SELECT user_id, username, email, password, bio, profile_picture
            FROM Users
            WHERE lower(email) = lower(?) OR lower(username) = lower(?)
            """,
            (identity.strip(), identity.strip()),
        ).fetchone()
        if not user:
            return jsonify({"error": "Email/username or password is incorrect"}), 401

        stored_password = user["password"]
        try:
            valid_password = check_password_hash(stored_password, password)
        except (ValueError, TypeError):
            valid_password = False

        if not valid_password and stored_password == password:
            connection.execute(
                "UPDATE Users SET password = ? WHERE user_id = ?",
                (generate_password_hash(password), user["user_id"]),
            )
            connection.commit()
            valid_password = True

        if not valid_password:
            return jsonify({"error": "Email/username or password is incorrect"}), 401
        return jsonify(_account_payload(user)), 200
    finally:
        connection.close()
