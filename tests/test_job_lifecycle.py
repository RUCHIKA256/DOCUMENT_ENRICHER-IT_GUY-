import unittest
import requests
import time

API_URL = "http://127.0.0.1:4000"


class TestJobLifecycle(unittest.TestCase):

    def wait_for_completion(self, job_id, timeout=60):
        """
        Poll job status until COMPLETED or FAILED or timeout.
        """
        start = time.time()

        while time.time() - start < timeout:
            r = requests.get(f"{API_URL}/documents/{job_id}")
            self.assertEqual(r.status_code, 200)

            job = r.json()
            status = job.get("status")

            print(f"[{job_id}] status={status}")

            if status in ["COMPLETED", "FAILED"]:
                return job

            time.sleep(2)

        return job

    def test_full_lifecycle_text(self):
        """
        Submit a job and ensure it reaches COMPLETED.
        Works for both MOCK_LLM=True and MOCK_LLM=False.
        """
        payload = {
            "source_type": "text",
            "content": (
                "Apollo 11 was the spaceflight that first landed humans on the Moon. "
                "Neil Armstrong and Buzz Aldrin walked on the lunar surface on July 20, 1969. "
                "Michael Collins remained in lunar orbit in the command module. "
                "The mission was launched by NASA and remains one of the most significant events "
                "in human space exploration history."
            )
        }

        r = requests.post(f"{API_URL}/documents", json=payload)
        self.assertEqual(r.status_code, 200)

        data = r.json()
        self.assertIn("job_id", data)

        job_id = data["job_id"]
        print(f"Created Job: {job_id}")

        job = self.wait_for_completion(job_id, timeout=240)

        # Ensure job completed
        if job["status"] == "FAILED":
            self.fail(f"Job failed unexpectedly: {job.get('last_error')}")

        self.assertEqual(job["status"], "COMPLETED")

        # Validate result exists
        self.assertIn("result", job)
        self.assertIsNotNone(job["result"])

        result = job["result"]

        # Basic schema checks
        self.assertIn("title", result)
        self.assertIn("summary", result)
        self.assertIn("keywords", result)
        self.assertIn("entities", result)
        self.assertIn("category", result)
        self.assertIn("confidence", result)

        # Validate confidence range
        confidence = result["confidence"]
        self.assertTrue(0.0 <= confidence <= 1.0)

        print("PASS: Full lifecycle test completed successfully.")


if __name__ == "__main__":
    unittest.main()
