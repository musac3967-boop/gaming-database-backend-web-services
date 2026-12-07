import sqlite3
from datetime import date

from flask import Blueprint, jsonify, request

from Backend.db_connection import get_db_connection

reviews_bp = Blueprint("reviews", __name__)


@reviews_bp.route("/api/reviews", methods=["GET"])
def get_reviews():
    game_id = request.args.get("game_id", type=int)
    user_id = request.args.get("user_id", type=int)
    connection = get_db_connection()
    try:
        reviews = connection.execute(
            """
            SELECT r.review_id, r.user_id, u.username, r.game_id, g.title,
                   r.rating, r.review_text, r.created
            FROM Reviews r
            JOIN Users u ON u.user_id = r.user_id
            JOIN Games g ON g.game_id = r.game_id
            WHERE (? IS NULL OR r.game_id = ?)
              AND (? IS NULL OR r.user_id = ?)
              AND g.archived = 0
            ORDER BY r.created DESC, r.review_id DESC
            """,
            (game_id, game_id, user_id, user_id),
        ).fetchall()
        return jsonify([dict(review) for review in reviews]), 200
    finally:
        connection.close()


@reviews_bp.route("/api/reviews", methods=["POST"])
def create_review():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON body is required"}), 400

    user_id = data.get("user_id")
    game_id = data.get("game_id")
    rating = data.get("rating")
    review_text = data.get("review_text", "")
    if type(user_id) is not int or type(game_id) is not int:
        return jsonify({"error": "Valid user_id and game_id are required"}), 400
    if user_id <= 0 or game_id <= 0:
        return jsonify({"error": "IDs must be positive"}), 400
    if type(rating) is not int or not 1 <= rating <= 10:
        return jsonify({"error": "Rating must be an integer from 1 to 10"}), 400
    if not isinstance(review_text, str) or len(review_text) > 5000:
        return jsonify({"error": "Review text must be 5000 characters or fewer"}), 400
    if not review_text.strip():
        return jsonify({"error": "Review text is required"}), 400

    connection = get_db_connection()
    try:
        cursor = connection.execute(
            """
            INSERT INTO Reviews (user_id, game_id, rating, review_text, created)
            VALUES (?, ?, ?, ?, ?)
            """,
            (user_id, game_id, rating, review_text.strip(), date.today().isoformat()),
        )
        connection.execute(
            """
            INSERT INTO Activities (user_id, game_id, activity_type, created)
            VALUES (?, ?, 'Posted Review', date('now'))
            """,
            (user_id, game_id),
        )
        connection.commit()
        review = connection.execute(
            """
            SELECT r.review_id, r.user_id, u.username, r.game_id, g.title,
                   r.rating, r.review_text, r.created
            FROM Reviews r
            JOIN Users u ON u.user_id = r.user_id
            JOIN Games g ON g.game_id = r.game_id
            WHERE r.review_id = ?
            """,
            (cursor.lastrowid,),
        ).fetchone()
        return jsonify(dict(review)), 201
    except sqlite3.IntegrityError:
        connection.rollback()
        return jsonify({
            "error": "You have already reviewed this game, or the user/game does not exist"
        }), 409
    finally:
        connection.close()


@reviews_bp.route("/api/reviews/<int:review_id>", methods=["PATCH"])
def update_review(review_id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON body is required"}), 400

    user_id = data.get("user_id")
    rating = data.get("rating")
    review_text = data.get("review_text")
    if type(user_id) is not int or user_id <= 0:
        return jsonify({"error": "Valid user_id is required"}), 400
    if type(rating) is not int or not 1 <= rating <= 10:
        return jsonify({"error": "Rating must be an integer from 1 to 10"}), 400
    if not isinstance(review_text, str) or not review_text.strip() or len(review_text) > 5000:
        return jsonify({"error": "Review text is required and must be 5000 characters or fewer"}), 400

    connection = get_db_connection()
    try:
        review = connection.execute(
            "SELECT user_id, game_id FROM Reviews WHERE review_id = ?",
            (review_id,),
        ).fetchone()
        if not review:
            return jsonify({"error": "Review not found"}), 404
        if review["user_id"] != user_id:
            return jsonify({"error": "You can only edit your own review"}), 403

        connection.execute(
            """
            UPDATE Reviews
            SET rating = ?, review_text = ?, created = date('now')
            WHERE review_id = ?
            """,
            (rating, review_text.strip(), review_id),
        )
        connection.execute(
            """
            INSERT INTO Activities (user_id, game_id, activity_type, created)
            VALUES (?, ?, 'Posted Review', date('now'))
            """,
            (user_id, review["game_id"]),
        )
        connection.commit()
        return jsonify({"message": "Review updated", "review_id": review_id}), 200
    finally:
        connection.close()
