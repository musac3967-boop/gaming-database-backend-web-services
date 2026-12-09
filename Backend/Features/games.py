#This file handles browsing, searching, adding, editing and erchiving games


import sqlite3
from flask import Blueprint, jsonify, request
from Backend.db_connection import get_db_connection

games_bp = Blueprint("games", __name__)


@games_bp.route("/api/games", methods=["GET"])
def get_games():
  query = request.args.get("q", "").strip()
  genre = request.args.get("genre", "").strip()
  connection = get_db_connection()
  try:
    games = connection.execute(
      """
      SELECT g.game_id, g.title, g.description, g.release_date,
             g.developer, g.publisher,
             COALESCE((
                 SELECT GROUP_CONCAT(genre_name, ', ')
                 FROM (
                     SELECT DISTINCT ge.genre_name
                     FROM Game_Genres gg
                     JOIN Genres ge ON ge.genre_id = gg.genre_id
                     WHERE gg.game_id = g.game_id
                     ORDER BY ge.genre_name
                 )
             ), '') AS genres,
             ROUND(AVG(r.rating), 1) AS average_rating,
             COUNT(DISTINCT r.review_id) AS review_count
      FROM Games g
      LEFT JOIN Reviews r ON r.game_id = g.game_id
      WHERE g.archived = 0
        AND (? = '' OR g.title LIKE ? OR COALESCE(g.description, '') LIKE ?
             OR COALESCE(g.developer, '') LIKE ? OR COALESCE(g.publisher, '') LIKE ?)
        AND (? = '' OR EXISTS (
            SELECT 1 FROM Game_Genres gg
            JOIN Genres ge ON ge.genre_id = gg.genre_id
            WHERE gg.game_id = g.game_id AND ge.genre_name = ?
        ))
      GROUP BY g.game_id
      ORDER BY g.title COLLATE NOCASE
      """,
      (
        query, f"%{query}%", f"%{query}%", f"%{query}%", f"%{query}%",
        genre, genre,
      ),
    ).fetchall()
    return jsonify([dict(game) for game in games]), 200
  finally:
    connection.close()


@games_bp.route("/api/genres", methods=["GET"])
def get_genres():
  connection = get_db_connection()
  try:
    genres = connection.execute(
      """
      SELECT genre_id, genre_name
      FROM Genres
      ORDER BY genre_name COLLATE NOCASE
      """
    ).fetchall()
    return jsonify([dict(genre) for genre in genres]), 200
  finally:
    connection.close()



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

  data = request.get_json(silent=True)
  if not isinstance(data, dict):
    return jsonify({"error": "JSON body is required"}), 400


  title = data.get("title")
  description = data.get("description")
  release_date = data.get("release_date")
  developer = data.get("developer")
  publisher = data.get("publisher")
  genres = data.get("genres" , [])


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


  game_id = cursor.lastrowid

  for genre_id in genres:
    connection.execute(
      "INSERT INTO Game_Genres (game_id, genre_id) VALUES (?, ?)",
      (game_id, genre_id)
    )

  connection.commit()
  connection.close()

  return jsonify({"message": "Game added successfully", "game_id": game_id}), 201



@games_bp.route("/api/games/<int:game_id>", methods=["PATCH"])
def edit_game(game_id):

  data = request.get_json(silent=True)
  if not isinstance(data, dict):
    return jsonify({"error": "JSON body is required"}), 400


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

  if "genres" in data:
    connection.execute(
      "DELETE FROM Game_Genres WHERE game_id = ?",
      (game_id,)
    )

    for genre_id in data.get("genres", []):
      connection.execute(
        "INSERT INTO Game_Genres (game_id, genre_id) VALUES (?, ?)",
        (game_id, genre_id)
      )

  connection.commit()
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











  


  
                       




