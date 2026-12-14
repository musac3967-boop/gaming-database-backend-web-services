#Tests game recommendatins based on users' existing favourites and collections
#A brief snippet of tests are shown ensure the rest of the test are similar
import unittest
from Backend import database

class RecommendationsTests(unittest.TestCase):
    def setUp(self):
        self.client = database.app.test_client()

    def test_get_recommendations(self):
        response = self.client.get("/api/recommendations?user_id=1")
        self.assertEqual(response.status_code, 200)

    def test_get_recommendations_without_user_id(self):
        response = self.client.get("/api/recommendations")
        self.assertEqual(response.status_code, 400)

if __name__ == "__main__":
    unittest.main()