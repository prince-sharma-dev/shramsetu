"""Lightweight HTTP API and discovery view for ShramSetu."""

from __future__ import annotations

import json
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from .platform import ShramSetuService

INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>ShramSetu — Verified Jobs & Workers</title>
  <style>
    body { margin:0; padding:24px; background:#0B0F17; color:#F8FAFC; font-family:'Segoe UI', sans-serif; }
    .wrap { max-width:960px; margin:0 auto; }
    .card { background:#131B29; border:2px solid #2D3B4E; border-radius:16px; padding:18px; margin-bottom:16px; }
    h1 { margin:0 0 6px; }
    .muted { color:#94A3B8; font-size:14px; }
    input, button { padding:10px; border-radius:8px; border:1.5px solid #2D3B4E; background:#0B111C; color:#F8FAFC; margin-right:8px; }
    button { background:#22C55E; color:#0B0F17; font-weight:700; border:none; cursor:pointer; }
  </style>
</head>
<body>
  <div class="wrap">
    <div class="card">
      <h1>ShramSetu — Direct Employment Bridge</h1>
      <div class="muted">Discover verified job opportunities across cities without contractor friction.</div>
    </div>
    <div class="card">
      <input id="skill" placeholder="Skill (e.g. electrician)" />
      <input id="city" placeholder="City (e.g. noida)" />
      <button onclick="loadJobs()">Search Verified Jobs</button>
    </div>
    <div id="results"></div>
  </div>
  <script>
    async function loadJobs() {
      const s = encodeURIComponent(document.getElementById('skill').value);
      const c = encodeURIComponent(document.getElementById('city').value);
      const res = await fetch(`/api/jobs?skill=${s}&city=${c}`);
      const data = await res.json();
      document.getElementById('results').innerHTML = data.jobs.map(j =>
        `<div class="card"><strong>${j.title}</strong> · ₹${j.wage_per_day_inr}/day<div class="muted">${j.organization_name} · ${j.city} · Skill: ${j.required_skill}</div></div>`
      ).join('') || '<div class="card muted">No matching open jobs found.</div>';
    }
    loadJobs();
  </script>
</body>
</html>
"""


def run_server(host: str = "127.0.0.1", port: int = 8010) -> None:
    service = ShramSetuService()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self) -> None:  # noqa: N802
            parsed = urlparse(self.path)
            if parsed.path == "/":
                raw = INDEX_HTML.encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
            if parsed.path == "/api/jobs":
                qs = parse_qs(parsed.query)
                jobs = service.search_jobs(
                    skill=(qs.get("skill") or [None])[0],
                    city=(qs.get("city") or [None])[0],
                )
                raw = json.dumps({"jobs": jobs}).encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(raw)))
                self.end_headers()
                self.wfile.write(raw)
                return
            self.send_error(HTTPStatus.NOT_FOUND)

    server = ThreadingHTTPServer((host, port), Handler)
    print(f"ShramSetu running at http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        service.close()
        server.server_close()


if __name__ == "__main__":
    run_server()
