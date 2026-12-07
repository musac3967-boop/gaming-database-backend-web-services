#This file handles browsing, searching, adding, editing and erchiving games


import sqlite3
from flask import Blueprint, jsonify, request
from Backend.db_connection import get_db_connection

games_bp = Blueprint("games", __name__)


@games_bp.route("/api/games", methods=["GET"])
def get_games():

  connection = get_db_connection()

  games= connection.execute(

    """
    SELECT game_id, title, description, release_date, developer, publisher
    FROM Games
    WHERE archived = 0
    """

  ).fetchall()

  connection.close()


  results = [dict(row) for row in games]

  return jsonify(results), 200





@games_bp.route("/api/games/<int:game_id>", methods=["GET"])
def get_game(game_id):


  connection = get_db_connection()


  game = connection.execute(

    """

    SELECT game_id, title, description, release_date, developer, publisher
    FROM Games
    WHERE game_id = ? AND archived = 0
    """,
    (game_id,)
  ).fetchone()


  connection.close()

  if game is None:
    return jsonify({"error": "Game not found"}), 404


  return jsonify(dict(game)), 200

@games_bp.route("/api/games", methods=["POST"])
def add_game():

  data = request.get_json()


  title = data.get("title")
  description = data.get("description")
  release_date = data.get("release_date")
  developer = data.get("developer")
  publisher = data.get("publisher")


  if not title:
    return jsonify({"error": "Game title is required"}), 400

  connection = get_db_connection()

  cursor = connection.execute(

    """
    INSERT INTO Games (title, description, release_date, developer, publisher)
    VALUES (?, ?, ?, ?, ?)
    """,

    (title, description, release_date, developer, publisher)


  )


  connection.commit()
  game_id = cursor.lastrowid
  connection.close()

  return jsonify({"message": "Game added successfully", "game_id": game_id}), 201



@games_bp.route("/api/games/<int:game_id>", methods=["PATCH"])
def edit_game(game_id):

  data = request.get_json()


  if not data or not data.get("title"):
    return jsonify({"error": "Game title is required"}), 400


  connection = get_db_connection()

  cursor = connection.execute(

    """

    UPDATE Games
    SET title = ?, description = ?, release_date = ?, developer = ?, publisher = ?
    WHERE game_id = ? AND archived = 0
    """,

    (

        data.get("title"),
        data.get("description"),
        data.get("release_date"),
        data.get("developer"),
        data.get("publisher"),
        game_id
    )
  )


  connection.commit()


  if cursor.rowcount == 0:
    connection.close()
    return jsonify({"error": "Game not found"}), 404


  connection.close()


  return jsonify({"message": "Game updated successfuly"}), 200




@games_bp.route("/api/games/<int:game_id>", methods=["DELETE"])
def archive_game(game_id):


  connection = get_db_connection()

  cursor = connection.execute(
    """

    UPDATE Games
    SET archived = 1
    WHERE game_id = ? AND archived = 0
    """,
    (game_id,)

  )


  connection.commit()



  if cursor.rowcount == 0:
    connection.close()
    return jsonify({"error": "Game not found"}), 404

  connection.close()


  return jsonify({"message": "Game archived successfully"}), 200











  


  
                       




