import unittest
import requests

API_URL = "http://127.0.0.1:4000"

class TestHealth(unittest.TestCase):
    def test_health_endpoint(self):
        r = requests.get(f"{API_URL}/health")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["status"], "ok")

if __name__ == "__main__":
    unittest.main()
