# ShramSetu — Direct Worker-to-Employer Employment Platform

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQL-Relational%20Schema-4479A1?style=for-the-badge&logo=sqlite&logoColor=white)
![Architecture](https://img.shields.io/badge/Modular-Backend%20%2B%20UI-22C55E?style=for-the-badge)

**ShramSetu** is a centralized digital employment platform built to connect skilled workers directly with employers—reducing reliance on middlemen/contractors, establishing verified digital worker profiles, and simplifying multi-location job discovery.

---

## Key Capabilities

- **Digital Worker Profiles:** Store skills, experience years, preferred city/location, and verification status.
- **Employer Job Postings:** Publish structured roles with location, daily/monthly wage transparency, and verification badges.
- **Direct Discovery & Matching:** Filter verified opportunities and match suitable candidates by skill and location without intermediary friction.
- **Hiring Workflow:** Track direct worker-to-employer job applications end-to-end.

---

## Database & Module Architecture

```text
shramsetu/
├── sql/
│   └── schema.sql            # Normalized relational schema (workers, employers, jobs, applications)
├── src/shramsetu/
│   ├── __init__.py
│   ├── platform.py           # SQLite repository & candidate-job matching service
│   └── server.py             # Lightweight HTTP server + job discovery web view
└── tests/
    └── test_shramsetu.py     # Automated functional tests
```

---

## Quickstart

### Run Automated Tests
```bash
py -m unittest discover -s tests -v
```

### Start Local Web View (`http://127.0.0.1:8010`)
```bash
py -m src.shramsetu.server
```
