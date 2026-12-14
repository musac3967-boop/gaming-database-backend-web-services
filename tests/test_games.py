#Tests the game catalogue like viewing, adding, updating and archiving games
#A brief snippet of tests are shown ensure the rest of the test are similar
import unittest 
from Backend import database

class TestGames(unittest.TestCase):
    def setUp(self):
        self.client = database.app.test_client()

    def test_get_games(self):
        response = self.client.get("/api/games")
        self.assertEqual(response.status_code, 200)

    def test_get_unknown_game(self):
        response = self.client.get("/api/games/9999999")
        self.assertEqual(response.status_code, 404)

if __name__ == "__main__":
    unittest.main()