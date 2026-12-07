import sqlite3
from flask import Blueprint, jsonify, request
from Backend.db_connection import get_db_connection

favourites_bp = Blueprint("favourites", __name__)


@favourites_bp.route("/api/favourites", methods=["GET"])
def get_favourites():

    # gets the user ID from Bruno
    user_id = request.args.get("user_id", type=int)

    if user_id is None:
        return jsonify({"error": "User ID is required"}), 400

    # connects to database
    connection = get_db_connection()

    # finds the user's favourite games
    favourites = connection.execute(
        """
        SELECT user_id, game_id, added
        FROM Favourites
        WHERE user_id = ?
        """,
        (user_id,)
    ).fetchall()

    # closes connection after retrieving data
    connection.close()

    # converts database rows into JSON
    results = [dict(row) for row in favourites]

    return jsonify(results), 200


@favourites_bp.route("/api/favourites", methods=["POST"])
def add_favourite():

    # gets the data sent from Bruno
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "JSON body is required"}), 400

    user_id = data.get("user_id")
    game_id = data.get("game_id")

    # checks that the user and game IDs are valid
    if type(user_id) is not int or type(game_id) is not int:
        return jsonify({"error": "Valid user_id and game_id are required"}), 400

    if user_id <= 0 or game_id <= 0:
        return jsonify({"error": "IDs must be positive"}), 400

    # connects to database
    connection = get_db_connection()

    try:
        # adds the game to the user's favourites
        connection.execute(
            """
            INSERT INTO Favourites (user_id, game_id, added)
            VALUES (?, ?, date('now'))
            """,
            (user_id, game_id)
        )

        connection.execute(
            """
            INSERT INTO Activities (user_id, game_id, activity_type, created)
            VALUES (?, ?, 'Favourited a Game', date('now'))
            """,
            (user_id, game_id)
        )

        # saves changes to database
        connection.commit()

        return jsonify({
            "message": "Game added to favourites",
            "user_id": user_id,
            "game_id": game_id
        }), 201

    except sqlite3.IntegrityError:
        connection.rollback()
        return jsonify({
            "error": "Game already favourited, or user/game does not exist"
        }), 409

    finally:
        # closes database connection
        connection.close()


@favourites_bp.route("/api/favourites/<int:game_id>", methods=["DELETE"])
def delete_favourite(game_id):

    # gets the user ID from Bruno
    user_id = request.args.get("user_id", type=int)

    if user_id is None:
        return jsonify({"error": "User ID is required"}), 400

    # connects to database
    connection = get_db_connection()

    try:
        # removes the game from the user's favourites
        cursor = connection.execute(
            """
            DELETE FROM Favourites
            WHERE user_id = ? AND game_id = ?
            """,
            (user_id, game_id)
        )

        # checks if the favourite exists
        if cursor.rowcount == 0:
            return jsonify({"error": "Favourite not found"}), 404

        # saves changes to database
        connection.commit()

        return jsonify({
            "message": "Game removed from favourites",
            "user_id": user_id,
            "game_id": game_id
        }), 200

    finally:
        # closes database connection
        connection.close()
