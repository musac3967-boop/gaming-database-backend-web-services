#This file handles suggesting different games to users based on their favourite games
from flask import Blueprint, jsonify, request
from Backend.db_connection import get_db_connection

recommendations_bp = Blueprint("recommendations", __name__)

@recommendations_bp.route("/api/recommendations", methods = ["GET"])
def get_recommendations():
    # this gets the user ID from Bruno
    user_id = request.args.get("user_id", type = int)
    if user_id is None:
        return jsonify({"error": "A User ID is required"}), 400
    # this connects it to the database
    connection = get_db_connection()
    try:
        # this gets the genres of the user's favourite games and get new games from the same genres
        recommendations = connection.execute(
            """
            SELECT DISTINCT g.game_id, g.title
            FROM Games g JOIN Game_Genres gg ON g.game_id = gg.game_id
            WHERE gg.genre_id IN (
                SELECT gg2.genre_id FROM Favourites f
                JOIN Game_Genres gg2 ON f.game_id = gg2.game_id WHERE f.user_id = ?
            )
            AND g.archived = 0
            AND NOT EXISTS (
                SELECT 1 FROM Favourites f WHERE f.user_id = ? AND f.game_id = g.game_id
            )
            AND NOT EXISTS (
                SELECT 1 FROM Collections c WHERE c.user_id = ? AND c.game_id = g.game_id
            )
            """,
            (user_id, user_id, user_id)
        ).fetchall()
        results = [dict(row) for row in recommendations]
        return jsonify(results), 200
    finally:
        connection.close()

