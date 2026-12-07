import sqlite3
from flask import Blueprint, jsonify, request
from Backend.db_connection import get_db_connection

collections_bp = Blueprint("collections", __name__)


@collections_bp.route("/api/collections", methods=["GET"])
def get_collections():

    # get the user ID from bruno
    user_id = request.args.get("user_id", type=int)

    if user_id is None:
        return jsonify({"error": "User ID is required"}), 400

    # connects to database
    connection = get_db_connection()

    # finds games that the user owns
    collections = connection.execute(
        """
        SELECT collection_id, user_id, game_id, status, added
        FROM Collections
        WHERE user_id = ?
        """,
        (user_id,)
    ).fetchall()

    # closes connection after info is retrieved from database
    connection.close()

    # converts db rows into json
    results = [dict(row) for row in collections]

    return jsonify(results), 200


@collections_bp.route("/api/collections", methods=["POST"])
def add_collection():

    # gets the data sent from Bruno
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "JSON body is required"}), 400

    user_id = data.get("user_id")
    game_id = data.get("game_id")
    status = data.get("status")

    # checks that the user and game IDs are valid
    if type(user_id) is not int or type(game_id) is not int:
        return jsonify({"error": "Valid user_id and game_id are required"}), 400

    if user_id <= 0 or game_id <= 0:
        return jsonify({"error": "IDs must be positive"}), 400

    # checks that the game status is valid
    valid_statuses = ["OWNED", "PLAYED", "WANT_TO_PLAY"]

    if status not in valid_statuses:
        return jsonify({"error": "Invalid game status"}), 400

    # connects to database
    connection = get_db_connection()

    try:
        # adds the game to the user's collection
        cursor = connection.execute(
            """
            INSERT INTO Collections (user_id, game_id, status, added)
            VALUES (?, ?, ?, date('now'))
            """,
            (user_id, game_id, status)
        )

        connection.execute(
            """
            INSERT INTO Activities (user_id, game_id, activity_type, created)
            VALUES (?, ?, 'Game Added', date('now'))
            """,
            (user_id, game_id)
        )

        # saves changes to database
        connection.commit()

        return jsonify({
            "message": "Game added to collection",
            "collection_id": cursor.lastrowid
        }), 201

    except sqlite3.IntegrityError:
        connection.rollback()
        return jsonify({
            "error": "Game already added, or user/game does not exist"
        }), 409

    finally:
        # closes database connection
        connection.close()


@collections_bp.route("/api/collections/<int:collection_id>", methods=["PATCH"])
def update_collection(collection_id):

    # gets the data sent from Bruno
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "JSON body is required"}), 400

    status = data.get("status")

    # checks that the game status is valid
    valid_statuses = ["OWNED", "PLAYED", "WANT_TO_PLAY"]

    if status not in valid_statuses:
        return jsonify({"error": "Invalid game status"}), 400

    # connects to database
    connection = get_db_connection()

    try:
        previous = connection.execute(
            "SELECT user_id, game_id, status FROM Collections WHERE collection_id = ?",
            (collection_id,)
        ).fetchone()

        # updates the status of the game
        cursor = connection.execute(
            """
            UPDATE Collections
            SET status = ?
            WHERE collection_id = ?
            """,
            (status, collection_id)
        )

        # checks if the collection exists
        if cursor.rowcount == 0:
            return jsonify({"error": "Collection not found"}), 404

        if previous["status"] != status:
            connection.execute(
                """
                INSERT INTO Activities (user_id, game_id, activity_type, created)
                VALUES (?, ?, 'Status Changed', date('now'))
                """,
                (previous["user_id"], previous["game_id"])
            )

        # saves changes to database
        connection.commit()

        return jsonify({
            "message": "Collection updated successfully",
            "collection_id": collection_id,
            "status": status
        }), 200

    finally:
        # closes database connection
        connection.close()


@collections_bp.route("/api/collections/<int:collection_id>", methods=["DELETE"])
def delete_collection(collection_id):

    # connects to database
    connection = get_db_connection()

    try:
        # deletes the game from the user's collection
        cursor = connection.execute(
            """
            DELETE FROM Collections
            WHERE collection_id = ?
            """,
            (collection_id,)
        )

        # checks if the collection exists
        if cursor.rowcount == 0:
            return jsonify({"error": "Collection not found"}), 404

        # saves changes to database
        connection.commit()

        return jsonify({
            "message": "Game removed from collection",
            "collection_id": collection_id
        }), 200

    finally:
        # closes database connection
        connection.close()
