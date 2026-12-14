#Test social features like following users, viewing suggestions and checking the activity feed
#A brief snippet of tests are shown ensure the rest of the test are similar
import unittest
from Backend import database

class SocialTests(unittest.TestCase):
    def setUp(self):
        self.client = database.app.test_client()

    def test_get_followers(self):
        response = self.client.get("/api/social/followers?user_id=1")
        self.assertEqual(response.status_code, 200)

    def test_get_followers_without_user_id(self):
        response = self.client.get("/api/social/followers")
        self.assertEqual(response.status_code, 400)

if __name__ == "__main__":
    unittest.main()