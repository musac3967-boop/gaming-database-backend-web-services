from flask import Flask, jsonify, request
from Backend.db_connection import get_db_connection

from Backend.Features.collections import collections_bp
from Backend.Features.favourites import favourites_bp
from Backend.Features.recommendations import recommendations_bp
from Backend.Features.games import games_bp


app = Flask(__name__)

app.register_blueprint(collections_bp)
app.register_blueprint(favourites_bp)
app.register_blueprint(recommendations_bp)
app.register_blueprint(games_bp)


@app.route("/")
def home():
    return jsonify({"message": "Gaming Database API"})


if __name__ == "__main__":
    app.run(debug=True)
