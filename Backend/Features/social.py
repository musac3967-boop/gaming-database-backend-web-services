import sqlite3
from flask import Blueprint, jsonify, request

from Backend.db_connection import get_db_connection

social_bp = Blueprint("social", __name__)


def _positive_id(value):
    return type(value) is int and value > 0


@social_bp.route("/api/social/following", methods=["GET"])
def get_following():
    user_id = request.args.get("user_id", type=int)
    if user_id is None:
        return jsonify({"error": "User ID is required"}), 400

    connection = get_db_connection()
    try:
        users = connection.execute(
            """
            SELECT u.user_id, u.username, u.bio, u.profile_picture, f.added
            FROM Follows f
            JOIN Users u ON u.user_id = f.followed_id
            WHERE f.follower_id = ?
            ORDER BY u.username COLLATE NOCASE
            """,
            (user_id,),
        ).fetchall()
        return jsonify([dict(user) for user in users]), 200
    finally:
        connection.close()


@social_bp.route("/api/social/suggestions", methods=["GET"])
def get_suggestions():
    user_id = request.args.get("user_id", type=int)
    if user_id is None:
        return jsonify({"error": "User ID is required"}), 400

    connection = get_db_connection()
    try:
        users = connection.execute(
            """
            SELECT u.user_id, u.username, u.bio, u.profile_picture
            FROM Users u
            WHERE u.user_id <> ?
              AND u.role = 'USER'
              AND NOT EXISTS (
                  SELECT 1 FROM Follows f
                  WHERE f.follower_id = ? AND f.followed_id = u.user_id
              )
            ORDER BY u.username COLLATE NOCASE
            """,
            (user_id, user_id),
        ).fetchall()
        return jsonify([dict(user) for user in users]), 200
    finally:
        connection.close()


@social_bp.route("/api/social/follows", methods=["POST"])
def follow_user():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "JSON body is required"}), 400

    follower_id = data.get("follower_id")
    followed_id = data.get("followed_id")
    if not _positive_id(follower_id) or not _positive_id(followed_id):
        return jsonify({"error": "Valid follower_id and followed_id are required"}), 400
    if follower_id == followed_id:
        return jsonify({"error": "You cannot follow yourself"}), 400

    connection = get_db_connection()
    try:
        connection.execute(
            """
            INSERT INTO Follows (follower_id, followed_id, added)
            VALUES (?, ?, date('now'))
            """,
            (follower_id, followed_id),
        )
        connection.commit()
        return jsonify({
            "message": "User followed",
            "follower_id": follower_id,
            "followed_id": followed_id,
        }), 201
    except sqlite3.IntegrityError:
        connection.rollback()
        return jsonify({"error": "Already following this user, or a user ID is invalid"}), 409
    finally:
        connection.close()


@social_bp.route("/api/social/follows/<int:followed_id>", methods=["DELETE"])
def unfollow_user(followed_id):
    follower_id = request.args.get("user_id", type=int)
    if follower_id is None:
        return jsonify({"error": "User ID is required"}), 400

    connection = get_db_connection()
    try:
        cursor = connection.execute(
            "DELETE FROM Follows WHERE follower_id = ? AND followed_id = ?",
            (follower_id, followed_id),
        )
        if cursor.rowcount == 0:
            return jsonify({"error": "Follow relationship not found"}), 404
        connection.commit()
        return jsonify({"message": "User unfollowed", "followed_id": followed_id}), 200
    finally:
        connection.close()


@social_bp.route("/api/social/activity", methods=["GET"])
def get_activity():
    user_id = request.args.get("user_id", type=int)
    if user_id is None:
        return jsonify({"error": "User ID is required"}), 400

    connection = get_db_connection()
    try:
        activities = connection.execute(
            """
            SELECT feed.activity_id, feed.user_id, feed.username, feed.game_id,
                   feed.title, feed.activity_type, feed.created,
                   feed.rating, feed.review_text
            FROM (
                SELECT a.activity_id, a.user_id, u.username, a.game_id,
                       g.title, a.activity_type, a.created,
                       r.rating, r.review_text
                FROM Activities a
                JOIN Users u ON u.user_id = a.user_id
                LEFT JOIN Games g ON g.game_id = a.game_id
                LEFT JOIN Reviews r
                    ON r.user_id = a.user_id
                   AND r.game_id = a.game_id
                   AND a.activity_type = 'Posted Review'
                UNION ALL
                SELECT -r.review_id, r.user_id, u.username, r.game_id,
                       g.title, 'Posted Review', r.created,
                       r.rating, r.review_text
                FROM Reviews r
                JOIN Users u ON u.user_id = r.user_id
                JOIN Games g ON g.game_id = r.game_id
                WHERE NOT EXISTS (
                    SELECT 1 FROM Activities a
                    WHERE a.user_id = r.user_id
                      AND a.game_id = r.game_id
                      AND a.activity_type = 'Posted Review'
                )
            ) AS feed
            WHERE feed.user_id IN (
                SELECT followed_id FROM Follows WHERE follower_id = ?
            )
            ORDER BY feed.created DESC, feed.activity_id DESC
            LIMIT 100
            """,
            (user_id,),
        ).fetchall()
        return jsonify([dict(activity) for activity in activities]), 200
    finally:
        connection.close()
