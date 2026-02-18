import unittest
import requests

API_URL = "http://127.0.0.1:4000"

class TestApiValidation(unittest.TestCase):

    def test_missing_body(self):
        r = requests.post(f"{API_URL}/documents")
        self.assertIn(r.status_code, [400, 415])

    def test_invalid_source_type(self):
        payload = {"source_type": "pdf", "content": "hello"}
        r = requests.post(f"{API_URL}/documents", json=payload)
        self.assertEqual(r.status_code, 400)

    def test_invalid_url_format(self):
        payload = {"source_type": "url", "url": "htp:/wrong"}
        r = requests.post(f"{API_URL}/documents", json=payload)
        self.assertEqual(r.status_code, 400)

    def test_short_text_rejected(self):
        payload = {"source_type": "text", "content": "hi"}
        r = requests.post(f"{API_URL}/documents", json=payload)
        self.assertEqual(r.status_code, 400)

    def test_large_text_rejected(self):
        payload = {"source_type": "text", "content": "A" * 25000}
        r = requests.post(f"{API_URL}/documents", json=payload)
        self.assertEqual(r.status_code, 400)

if __name__ == "__main__":
    unittest.main()
