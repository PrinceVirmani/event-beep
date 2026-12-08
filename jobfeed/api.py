"""GET /jobs?city=Pune&q=analyst[&fresher=false] as a stdlib WSGI app (no extra deps).

Local:  python3 -m jobfeed.api            (serves on $PORT or 8000)
Prod:   gunicorn jobfeed.api:app
"""
import json, os
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from jobfeed.feed import load, search

DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "jobs.json")
_TRUE, _FALSE = {"", "1", "true", "yes"}, {"0", "false", "no"}

def _json(start_response, status, body):
    data = json.dumps(body).encode()
    start_response(status, [("Content-Type", "application/json"), ("Content-Length", str(len(data))),
                            ("Access-Control-Allow-Origin", "*")])
    return [data]

def app(environ, start_response):
    path = environ.get("PATH_INFO", "/").rstrip("/") or "/"
    if path != "/jobs":
        return _json(start_response, "404 Not Found", {"error": "not found"})
    if environ.get("REQUEST_METHOD", "GET") not in ("GET", "HEAD"):
        return _json(start_response, "405 Method Not Allowed", {"error": "use GET"})
    qs = parse_qs(environ.get("QUERY_STRING", ""))
    get = lambda k: (qs.get(k) or [None])[0]
    fresher = (get("fresher") or "").strip().lower()
    if fresher not in _TRUE | _FALSE:
        return _json(start_response, "400 Bad Request", {"error": "fresher must be true or false"})
    try:
        jobs = load(DATA_PATH)
    except (OSError, ValueError):
        return _json(start_response, "500 Internal Server Error", {"error": "could not read job data"})
    return _json(start_response, "200 OK",
                 search(jobs, city=get("city"), role_contains=get("q"), fresher_only=fresher in _TRUE))

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Serving on http://127.0.0.1:{port}/jobs")
    make_server("", port, app).serve_forever()
