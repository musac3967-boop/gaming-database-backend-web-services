import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from werkzeug.security import check_password_hash

from Backend import database


ROOT = Path(__file__).resolve().parents[1]
SOURCE_DB = ROOT / "Db" / "game_db.db"
DB_MODULES = (
    "Backend.Features.accounts",
    "Backend.Features.collections",
    "Backend.Features.favourites",
    "Backend.Features.games",
    "Backend.Features.recommendations",
    "Backend.Features.reviews",
    "Backend.Features.social",
)


class FrontendIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "game_db.db"
        shutil.copy2(SOURCE_DB, self.db_path)
        connection = sqlite3.connect(self.db_path)
        connection.execute("DELETE FROM Activities")
        connection.commit()
        connection.close()
        self.patches = [
            patch(f"{module}.get_db_connection", self.get_db_connection)
            for module in DB_MODULES
        ]
        for active_patch in self.patches:
            active_patch.start()
        self.client = database.app.test_client()

    def tearDown(self):
        for active_patch in reversed(self.patches):
            active_patch.stop()
        self.temp_dir.cleanup()

    def get_db_connection(self):
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def test_frontend_and_assets_are_served_by_flask(self):
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn(b"Discover games", page.data)
        self.assertIn(b'href="/Additionals/style.css"', page.data)
        self.assertIn(b'src="/Additionals/script.js"', page.data)
        page.close()

        pages = {
            "/index.html": (b"<h1>Discover games</h1>", b"id=\"game-grid\"", b"id=\"library-grid\""),
            "/library.html": (b"<h1>My library</h1>", b"id=\"library-grid\"", b"id=\"game-grid\""),
            "/community.html": (b"<h1>Friends activity</h1>", b"id=\"activity-list\"", b"id=\"reviews-list\""),
            "/reviews.html": (b"<h1>Community reviews</h1>", b"id=\"reviews-list\"", b"id=\"activity-list\""),
        }
        for path, (heading, page_content, excluded_content) in pages.items():
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertIn(heading, response.data)
                self.assertIn(page_content, response.data)
                self.assertNotIn(excluded_content, response.data)
                response.close()

        self.assertEqual(self.client.get("/not-a-page.html").status_code, 404)
        for asset in ("style.css", "script.js"):
            response = self.client.get(f"/Additionals/{asset}")
            self.assertEqual(response.status_code, 200)
            self.assertTrue(response.data)
            response.close()

    def test_game_catalog_search_and_genres(self):
        result = self.client.get("/api/games?q=rocket")
        self.assertEqual(result.status_code, 200)
        self.assertEqual([game["title"] for game in result.get_json()], ["Rocket League"])
        self.assertIn("genre_name", self.client.get("/api/genres").get_json()[0])
        self.assertEqual(self.client.get("/api/recommendations?user_id=1").status_code, 200)

    def test_legacy_account_login_upgrades_password_hash(self):
        response = self.client.post(
            "/api/accounts/login",
            json={"identity": "user1@example.com", "password": "password1"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["user_id"], 1)

        connection = self.get_db_connection()
        password = connection.execute(
            "SELECT password FROM Users WHERE user_id = 1"
        ).fetchone()["password"]
        connection.close()
        self.assertTrue(check_password_hash(password, "password1"))

    def test_registration_hashes_password_and_returns_public_profile(self):
        response = self.client.post(
            "/api/accounts/register",
            json={
                "username": "new_player",
                "email": "new@example.com",
                "password": "secure-pass-123",
            },
        )
        self.assertEqual(response.status_code, 201)
        self.assertNotIn("password", response.get_json())

        connection = self.get_db_connection()
        password = connection.execute(
            "SELECT password FROM Users WHERE username = 'new_player'"
        ).fetchone()["password"]
        connection.close()
        self.assertTrue(check_password_hash(password, "secure-pass-123"))

    def test_follow_feed_reviews_and_unfollow(self):
        follow = self.client.post(
            "/api/social/follows",
            json={"follower_id": 1, "followed_id": 2},
        )
        self.assertEqual(follow.status_code, 201)
        feed = self.client.get("/api/social/activity?user_id=1").get_json()
        self.assertTrue(any(item["username"] == "user2" for item in feed))

        review = self.client.post(
            "/api/reviews",
            json={
                "user_id": 2,
                "game_id": 3,
                "rating": 9,
                "review_text": "A great open-world adventure.",
            },
        )
        self.assertEqual(review.status_code, 201)
        feed = self.client.get("/api/social/activity?user_id=1").get_json()
        self.assertTrue(any(item["title"] == "Cyberpunk 2077" for item in feed))

        updated = self.client.patch(
            f"/api/reviews/{review.get_json()['review_id']}",
            json={"user_id": 2, "rating": 8, "review_text": "Still a great game."},
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(
            self.client.delete("/api/social/follows/2?user_id=1").status_code,
            200,
        )
        self.assertEqual(self.client.get("/api/social/activity?user_id=1").get_json(), [])

    def test_collection_and_favourite_actions_create_feed_activity(self):
        collection = self.client.post(
            "/api/collections",
            json={"user_id": 1, "game_id": 3, "status": "OWNED"},
        )
        self.assertEqual(collection.status_code, 201)
        changed = self.client.patch(
            f"/api/collections/{collection.get_json()['collection_id']}",
            json={"status": "PLAYED"},
        )
        self.assertEqual(changed.status_code, 200)

        favourite = self.client.post(
            "/api/favourites",
            json={"user_id": 1, "game_id": 3},
        )
        self.assertEqual(favourite.status_code, 201)

        connection = self.get_db_connection()
        activities = connection.execute(
            "SELECT activity_type FROM Activities WHERE user_id = 1 ORDER BY activity_id"
        ).fetchall()
        connection.close()
        self.assertEqual(
            [row["activity_type"] for row in activities],
            ["Game Added", "Status Changed", "Favourited a Game"],
        )


if __name__ == "__main__":
    unittest.main()
