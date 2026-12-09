from pathlib import Path

from flask import Flask, abort, render_template, request, send_from_directory

#from Backend.Features.accounts import accounts_bp
from Backend.Features.collections import collections_bp
from Backend.Features.favourites import favourites_bp
from Backend.Features.games import games_bp
from Backend.Features.recommendations import recommendations_bp
#from Backend.Features.reviews import reviews_bp
from Backend.Features.social import social_bp

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app = Flask(__name__, template_folder=str(FRONTEND_DIR))

#app.register_blueprint(accounts_bp)
app.register_blueprint(collections_bp)
app.register_blueprint(favourites_bp)
app.register_blueprint(games_bp)
app.register_blueprint(recommendations_bp)
#app.register_blueprint(reviews_bp)
app.register_blueprint(social_bp)

@app.route("/")
def home():
    return render_template("index.html", active_page="discover", search_query=request.args.get("q", ""))


@app.route("/<page>.html")
def frontend_page(page):
    pages = {
        "index": "discover",
        "library": "library",
        "community": "community",
        "reviews": "reviews",
    }
    if page not in pages:
        abort(404)
    return render_template(
        f"{page}.html",
        active_page=pages[page],
        search_query=request.args.get("q", ""),
    )


@app.route("/Additionals/<path:filename>")
def frontend_assets(filename):
    return send_from_directory(FRONTEND_DIR / "Additionals", filename)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=False)
