import sqlite3
from flask import Blueprint, jsonify, request
from Backend.db_connection import get_db_connection

accounts_bp = Blueprint('accounts', __name__)

@accounts_bp.route("/api/register", methods=["POST"])
def register():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON body is required"}), 400
    username = data.get("username")
    email = data.get("email")
    password = data.get("password")
    bio = data.get("bio")
    profile_picture = data.get("profile_picture")
    if not username or not email or not password:
        return jsonify({"error": "Username, email, and password are required"}), 400
    if len(username) > 50 or len(email) >255:
        return jsonify({"error": "Username or email is too long"}), 400
    if bio is not None and len(bio) > 500:
        return jsonify({"error": "Bio is too long"}), 400
    connection = get_db_connection()
    try:
        cursor = connection.execute("""INSERT INTO Users (username, email, password, bio, profile_picture, created) VALUES (?, ?, ?, ?, ?, datetime('now'))""", (username, email, password, bio, profile_picture))
        connection.commit()
        return jsonify({"message": "Account registered successfully", "user_id": cursor.lastrowid}), 201
    except sqlite3.IntegrityError:
        connection.rollback()
        return jsonify({"error": "Username or email already exists"}), 400
    finally:
        connection.close()

@accounts_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON body is required"}), 400
    username = data.get("username")
    password = data.get("password")
    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400
    connection = get_db_connection()
    try:
        user = connection.execute("""SELECT user_id, username, email, password, role FROM Users WHERE username = ? AND password = ?""", (username, password)).fetchone()
        if user is None:
            return jsonify({"error": "Invalid username or password"}), 401
        return jsonify({"message": "Login successful", "user_id": user["user_id"], "username": user["username"], "email": user["email"], "role": user["role"]}), 200
    finally:
        connection.close()


