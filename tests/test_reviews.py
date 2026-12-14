#Tests game reviews, like submitting, editing and deleteing reviews as well as validating ratings
#A brief snippet of tests are shown ensure the rest of the test are similar
import unittest
from Backend import database

class ReviewsTests(unittest.TestCase):
    def setUp(self):
        self.client = database.app.test_client()

    def test_add_reviews(self):
        response = self.client.post("/api/reviews", json={"user_id": 1, "game_id": 1, "rating": 7, "review_text": "Great game"})
        self.assertEqual(response.status_code, 201)

    def test_add_review_missing_details(self):
        response = self.client.post("/api/reviews", json={})
        self.assertEqual(response.status_code, 400)

if __name__ == "__main__":
    unittest.main()