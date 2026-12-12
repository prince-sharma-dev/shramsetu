"""Core SQLite service for ShramSetu worker profiles, job postings, and matching."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ShramSetuService:
    """Manages workers, employers, verified jobs, and direct hiring applications."""

    def __init__(self, db_path: str | Path = "shramsetu.db") -> None:
        self._conn = sqlite3.connect(str(db_path), check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        schema_path = Path(__file__).resolve().parents[2] / "sql" / "schema.sql"
        self._conn.executescript(schema_path.read_text(encoding="utf-8"))
        self._conn.commit()

    def register_worker(
        self,
        full_name: str,
        phone: str,
        primary_skill: str,
        city: str,
        experience_years: int = 0,
        is_verified: bool = True,
    ) -> int:
        """Create a digital worker profile and return its ID."""
        if not full_name.strip() or not primary_skill.strip() or not city.strip():
            raise ValueError("Worker name, primary skill, and city are required.")
        cur = self._conn.execute(
            """
            INSERT INTO workers (full_name, phone, primary_skill, city, experience_years, is_verified, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                full_name.strip(),
                phone.strip(),
                primary_skill.strip().lower(),
                city.strip().lower(),
                max(0, experience_years),
                1 if is_verified else 0,
                _utc_now(),
            ),
        )
        self._conn.commit()
        assert cur.lastrowid is not None
        return int(cur.lastrowid)

    def register_employer(
        self,
        organization_name: str,
        contact_email: str,
        city: str,
        is_verified: bool = True,
    ) -> int:
        """Register an employer account and return its ID."""
        if not organization_name.strip() or "@" not in contact_email:
            raise ValueError("Valid organization name and contact email are required.")
        cur = self._conn.execute(
            """
            INSERT INTO employers (organization_name, contact_email, city, is_verified, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                organization_name.strip(),
                contact_email.strip().lower(),
                city.strip().lower(),
                1 if is_verified else 0,
                _utc_now(),
            ),
        )
        self._conn.commit()
        assert cur.lastrowid is not None
        return int(cur.lastrowid)

    def post_job(
        self,
        employer_id: int,
        title: str,
        required_skill: str,
        city: str,
        wage_per_day_inr: int,
    ) -> int:
        """Publish a direct job opportunity for workers."""
        if wage_per_day_inr <= 0:
            raise ValueError("Daily wage must be positive.")
        cur = self._conn.execute(
            """
            INSERT INTO jobs (employer_id, title, required_skill, city, wage_per_day_inr, status, created_at)
            VALUES (?, ?, ?, ?, ?, 'OPEN', ?)
            """,
            (
                employer_id,
                title.strip(),
                required_skill.strip().lower(),
                city.strip().lower(),
                wage_per_day_inr,
                _utc_now(),
            ),
        )
        self._conn.commit()
        assert cur.lastrowid is not None
        return int(cur.lastrowid)

    def search_jobs(
        self,
        skill: str | None = None,
        city: str | None = None,
        verified_only: bool = True,
    ) -> list[dict[str, Any]]:
        """Discover open jobs filtered by skill, city, and employer verification."""
        clauses = ["j.status = 'OPEN'"]
        params: list[Any] = []
        if verified_only:
            clauses.append("e.is_verified = 1")
        if skill:
            clauses.append("j.required_skill = ?")
            params.append(skill.strip().lower())
        if city:
            clauses.append("j.city = ?")
            params.append(city.strip().lower())

        query = f"""
            SELECT j.id, j.title, j.required_skill, j.city, j.wage_per_day_inr,
                   e.organization_name, e.is_verified AS employer_verified
            FROM jobs j
            JOIN employers e ON e.id = j.employer_id
            WHERE {' AND '.join(clauses)}
            ORDER BY j.id DESC
        """
        rows = self._conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]

    def search_workers(
        self,
        skill: str | None = None,
        city: str | None = None,
    ) -> list[dict[str, Any]]:
        """Search verified worker profiles by skill and location."""
        clauses = ["is_verified = 1"]
        params: list[Any] = []
        if skill:
            clauses.append("primary_skill = ?")
            params.append(skill.strip().lower())
        if city:
            clauses.append("city = ?")
            params.append(city.strip().lower())

        rows = self._conn.execute(
            f"""
            SELECT id, full_name, primary_skill, city, experience_years, is_verified
            FROM workers
            WHERE {' AND '.join(clauses)}
            ORDER BY experience_years DESC, id DESC
            """,
            params,
        ).fetchall()
        return [dict(row) for row in rows]

    def apply_for_job(self, job_id: int, worker_id: int) -> int:
        """Create a direct worker application for a job opening."""
        cur = self._conn.execute(
            """
            INSERT INTO applications (job_id, worker_id, status, applied_at)
            VALUES (?, ?, 'APPLIED', ?)
            """,
            (job_id, worker_id, _utc_now()),
        )
        self._conn.commit()
        assert cur.lastrowid is not None
        return int(cur.lastrowid)

    def close(self) -> None:
        """Close SQLite connection."""
        self._conn.close()
