#Tests adding, viewing and removing games from users' favourites
#A brief snippet of tests are shown ensure the rest of the test are similar
import unittest
from Backend import database

class FavouritesTests(unittest.TestCase):
    def setUp(self):
        self.client = database.app.test_client()

    def test_get_favourites(self):
        response = self.client.get("/api/favourites?user_id=1")
        self.assertEqual(response.status_code, 200)

    def test_get_favourites_without_user_id(self):
        response = self.client.get("/api/favourites")
        self.assertEqual(response.status_code, 400)

if __name__ == "__main__":
    unittest.main()