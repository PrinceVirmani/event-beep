# NOTES
- Broken: 3 tests failed and freshers were missing from the feed.
- `min_years` took the last number ("0-2 yrs" -> 2); it now takes the smallest, so 0-2 / 1-3 posts count as fresher.
- `normalize_city` matched aliases case-sensitively ("Bangalore" missed); it now lowercases/trims first and handles None.
- `dedupe` was case-sensitive and keyed only on company+title+city, which also merged distinct posts (J005 Fresher vs J024 3-5 yrs). Key is now lowercased company+title, normalized city, URL minus query/fragment: 325 -> 300 posts, 206 fresher.
- Added `search(jobs, city, role_contains, fresher_only=True)`: dedupes, normalizes city (aliases work), case-insensitive title match, newest first, tolerates missing fields.
- Added `GET /jobs?city=&q=&fresher=` in `jobfeed/api.py` as a stdlib WSGI app returning a JSON list; 400/404/405 errors also JSON.
- Run: `python3 -m jobfeed.api` (port 8000) or `gunicorn jobfeed.api:app` (Procfile). New tests in tests/test_search_api.py; existing tests untouched.
- Discarded: Flask/FastAPI (extra dependency for one route) and the frontend track. Not deployed: no hosting account reachable from here.
- Limits: data reloaded per request; search matches title only; odd source rows (e.g. "Senior" titles marked Fresher) left as-is.
