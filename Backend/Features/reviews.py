#This file handles submitting, editing and deleting reviews and ratings
import sqlite3
from flask import Blueprint, jsonify, request
from Backend.db_connection import get_db_connection

reviews_bp = Blueprint("reviews", __name__)

@reviews_bp.route("/api/reviews", methods=["POST"])
def add_review():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON body is required"}), 400
    user_id = data.get("user_id")
    game_id = data.get("game_id")
    rating = data.get("rating")
    review_text = data.get("review_text")
    if type(user_id) is not int or type(game_id) is not int:
        return jsonify({"error": "Valid user_id and game_id are required"}), 400
    if user_id <= 0 or game_id <= 0:
        return jsonify({"error": "IDs must be positive"}), 400
    if type(rating) is not int or rating < 1 or rating > 10:
        return jsonify({"error": "Rating must be an integer between 1 and 10"}), 400
    if review_text is not None:
        if not isinstance(review_text, str) or len(review_text) > 5000:
            return jsonify({"error": "Review must be 5000 characters or less"}), 400
    connection = get_db_connection()
    try:
        cursor = connection.execute("""INSERT INTO Reviews (user_id, game_id, rating, review_text, created) VALUES (?, ?, ?, ?, datetime('now'))""", (user_id, game_id, rating, review_text))
        connection.commit()
        return jsonify({"message": "Review added successfully", "review_id": cursor.lastrowid}), 201
    except sqlite3.IntegrityError:
        connection.rollback()
        return jsonify({"error": "Review already exists, or user/game does not exist"}), 409
    finally:
        connection.close()

@reviews_bp.route("/api/reviews/<int:review_id>", methods=["PATCH"])
def update_review(review_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON body is required"}), 400
    rating = data.get("rating")
    review_text = data.get("review_text")
    if type(rating) is not int or rating < 1 or rating > 10:
        return jsonify({"error": "Rating must be between 1 and 10"}), 400
    if review_text is not None:
        if not isinstance(review_text, str) or len(review_text) > 5000:
            return jsonify({"error": "Review must be 5000 characters or less"}), 400
    connection = get_db_connection()
    try:
        cursor = connection.execute("""UPDATE Reviews SET rating = ?, review_text = ? WHERE review_id = ?""", (rating, review_text, review_id))
        if cursor.rowcount == 0:
            return jsonify({"error": "Review not found"}), 404
        connection.commit()
        return jsonify({"message": "Review updated successfully", "review_id": review_id}), 200
    finally:
        connection.close()

@reviews_bp.route("/api/reviews/<int:review_id>", methods=["DELETE"])
def delete_review(review_id):
    connection = get_db_connection()
    try:
        cursor = connection.execute("""DELETE FROM Reviews WHERE review_id = ?""", (review_id,))
        if cursor.rowcount == 0:
            return jsonify({"error": "Review not found"}), 404
        connection.commit()
        return jsonify({"message": "Review deleted successfully", "review_id": review_id}), 200
    finally:
        connection.close()