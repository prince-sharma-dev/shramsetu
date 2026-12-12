"""Automated unit tests for ShramSetu platform."""

from __future__ import annotations

import unittest

from src.shramsetu import ShramSetuService


class TestShramSetu(unittest.TestCase):
    def test_worker_employer_matching_and_application(self) -> None:
        svc = ShramSetuService(":memory:")
        emp_id = svc.register_employer("Apex Builders", "hr@apexbuilders.example", "Noida", True)
        unverified_emp = svc.register_employer("Unverified Co", "x@unverified.example", "Noida", False)

        job_id = svc.post_job(emp_id, "Site Electrician", "Electrician", "Noida", 950)
        svc.post_job(unverified_emp, "Temp Helper", "Electrician", "Noida", 600)

        verified_jobs = svc.search_jobs(skill="electrician", city="noida", verified_only=True)
        self.assertEqual(len(verified_jobs), 1)
        self.assertEqual(verified_jobs[0]["id"], job_id)

        worker_id = svc.register_worker("Ramesh Kumar", "+919999900001", "Electrician", "Noida", 4)
        workers = svc.search_workers(skill="electrician", city="noida")
        self.assertEqual(len(workers), 1)
        self.assertEqual(workers[0]["full_name"], "Ramesh Kumar")

        app_id = svc.apply_for_job(job_id, worker_id)
        self.assertGreater(app_id, 0)
        svc.close()


if __name__ == "__main__":
    unittest.main()
