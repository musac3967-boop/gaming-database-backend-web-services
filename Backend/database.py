from flask import Flask, jsonify, request
from Backend.db_connection import get_db_connection

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({"message": "Gaming Database API"})


if __name__ == "__main__":
    app.run(debug=True)
