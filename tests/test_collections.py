#Tests users personal game collections like adding, viewing, updating and removing games
#A brief snippet of tests are shown ensure the rest of the test are similar
import unittest
from Backend import database

class CollectionsTests(unittest.TestCase):
    def setUp(self):
        self.client = database.app.test_client()

    def test_get_collections(self):
        response = self.client.get("/api/collections?user_id=1")
        self.assertEqual(response.status_code, 200)

    def test_get_collections_without_user_id(self):
        response = self.client.get("/api/collections")
        self.assertEqual(response.status_code, 400)

if __name__ == "__main__":
    unittest.main()