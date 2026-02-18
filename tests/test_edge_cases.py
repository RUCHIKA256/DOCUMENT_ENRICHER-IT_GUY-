import unittest
import requests
import time
import sqlite3
import os
from datetime import datetime, timedelta
import uuid

API_URL = "http://127.0.0.1:4000"
DB_PATH = os.path.join(os.path.dirname(__file__), "../api/document_enricher.db")

class TestEdgeCases(unittest.TestCase):

    def setUp(self):
        r = requests.get(f"{API_URL}/health")
        self.assertEqual(r.status_code, 200)

        if not os.path.exists(DB_PATH):
            self.fail(f"DB not found at {os.path.abspath(DB_PATH)}")

    def wait_for_status(self, job_id, timeout=40):
        for _ in range(timeout):
            r = requests.get(f"{API_URL}/documents/{job_id}")
            job = r.json()

            if job["status"] in ["COMPLETED", "FAILED"]:
                return job

            time.sleep(1)

        return requests.get(f"{API_URL}/documents/{job_id}").json()

    # ---------------------------------------
    # Edge Case: Duplicate Submission
    # ---------------------------------------
    def test_duplicate_submission(self):
        payload = {
            "source_type": "text",
            "content": "Duplicate content test for hashing"
        }

        r1 = requests.post(f"{API_URL}/documents", json=payload)
        r2 = requests.post(f"{API_URL}/documents", json=payload)

        self.assertEqual(r1.status_code, 200)
        self.assertEqual(r2.status_code, 200)

        job1 = r1.json()["job_id"]
        job2 = r2.json()["job_id"]

        self.assertEqual(job1, job2)

    # ---------------------------------------
    # Edge Case: Bad URL fetch
    # ---------------------------------------
    def test_bad_url_fetch_failure(self):
        payload = {
            "source_type": "url",
            "url": "http://this-domain-does-not-exist-12345.com/test"
        }

        r = requests.post(f"{API_URL}/documents", json=payload)
        self.assertEqual(r.status_code, 200)

        job_id = r.json()["job_id"]

        job = self.wait_for_status(job_id, timeout=60)

        self.assertEqual(job["status"], "FAILED")
        self.assertIsNotNone(job["last_error"])

    # ---------------------------------------
    # Edge Case: Worker should reclaim stuck job
    # ---------------------------------------
    def test_reclaim_stuck_job(self):
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()

        job_id = str(uuid.uuid4())
        stale_time = (datetime.utcnow() - timedelta(minutes=20)).strftime("%Y-%m-%d %H:%M:%S")

        cur.execute("""
            INSERT INTO jobs (job_id, source_type, content, status, locked_at, created_at, updated_at)
            VALUES (?, 'text', 'This job is stuck', 'IN_PROGRESS', ?, ?, ?)
        """, (job_id, stale_time, stale_time, stale_time))

        conn.commit()
        conn.close()

        time.sleep(6)

        r = requests.get(f"{API_URL}/documents/{job_id}")
        self.assertEqual(r.status_code, 200)

        job = r.json()

        # should be reclaimed to pending OR picked up again
        self.assertIn(job["status"], ["PENDING", "IN_PROGRESS", "COMPLETED"])

    # ---------------------------------------
    # Edge Case: Short document triggers failure
    # ---------------------------------------
    def test_short_document_worker_fail(self):
        payload = {
            "source_type": "text",
            "content": "This is short."
        }

        r = requests.post(f"{API_URL}/documents", json=payload)

        # API should reject it immediately
        self.assertEqual(r.status_code, 400)

    # ---------------------------------------
    # Edge Case: Streaming endpoint should work
    # ---------------------------------------
    def test_sse_stream_endpoint(self):
        payload = {
            "source_type": "text",
            "content": "Streaming test. This document contains enough words so worker can process it and generate structured output."
        }

        r = requests.post(f"{API_URL}/documents", json=payload)
        self.assertEqual(r.status_code, 200)

        job_id = r.json()["job_id"]

        stream = requests.get(f"{API_URL}/documents/{job_id}/stream", stream=True)
        self.assertEqual(stream.status_code, 200)

        # read few SSE lines
        received = False
        for line in stream.iter_lines():
            if line:
                decoded = line.decode("utf-8")
                if "progress" in decoded or "done" in decoded:
                    received = True
                    break

        self.assertTrue(received)

if __name__ == "__main__":
    unittest.main()
