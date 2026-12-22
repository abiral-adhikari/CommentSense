import unittest
from unittest.mock import patch

from backend import app as service
from sentiment import encode, tokens, vocabulary


class TestPipeline(unittest.TestCase):
    def setUp(self):
        self.client = service.app.test_client()

    def test_sequences(self):
        self.assertEqual(tokens("<b>Can't</b> wait! @mention"), ["can", "not", "wait"])
        self.assertEqual(encode(["good new"], vocabulary(["good"]), 3).tolist(), [[2, 1, 0]])

    def test_validation(self):
        for body in (None, [], {"text": "😄"}, {"text": "a" * 2001}):
            response = self.client.post("/single-comment-analysis", json=body or {"text": ""})
            self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.get("/get_comments_analysis?youtubeLink=https://example.com").status_code, 400)
        with patch.object(service, "available", return_value=[]):
            self.assertEqual(self.client.get("/health").status_code, 503)
            self.assertEqual(self.client.get("/single-comment-analysis?text=test").status_code, 503)

    def test_saved_models(self):
        names = service.available()
        self.assertTrue(names, "Train at least one model before running the integration tests")
        text = "I really enjoyed this video"
        response = self.client.post("/single-comment-analysis", json={"text": text})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["comment"], text)
        for name in names:
            row = response.json[name]
            self.assertIn(row["type"], [0, 2, 4])
            self.assertAlmostEqual(sum(v for k, v in row.items() if k.endswith("_score")), 100, places=1)

    @patch.object(service, "fetch_comments", return_value=[f"comment {i}" for i in range(15)])
    def test_pages(self, fetch):
        params = dict(youtubeLink="https://youtu.be/abcdefghijk", model=service.available()[0],
                      comment="15 comments", page_number="2")
        response = self.client.get("/get_comments_analysis_pagination", query_string=params)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json["comments"]), 3)
        self.assertEqual(response.json["comments"][0]["comment"], "comment 12")
        response = self.client.get("/get_comments_analysis", query_string={**params, "all": "1"})
        self.assertEqual(len(response.json["comments"]), 15)
        fetch.assert_called_with("abcdefghijk", 15)


if __name__ == "__main__":
    unittest.main()
