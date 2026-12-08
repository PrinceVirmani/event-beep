import json
from jobfeed.feed import search, load
from jobfeed.api import app, DATA_PATH

JOBS = [
    {"company": "A", "title": "Data Analyst", "city": "pune", "experience": "0-2 yrs", "posted_on": "2026-11-01"},
    {"company": "B", "title": "Senior Analyst", "city": "Pune", "experience": "5+ years", "posted_on": "2026-11-05"},
    {"company": "C", "title": "Business ANALYST", "city": "PUNE", "experience": "Fresher", "posted_on": "2026-11-09"},
    {"company": "D", "title": "Backend Engineer", "city": "bangalore", "experience": "Internship"},
    {"company": "E", "city": "Gurgaon"},  # missing title/experience/date
]

def test_search_filters_city_role_and_sorts_newest_first():
    out = search(JOBS, city="pune", role_contains="analyst")
    assert [j["company"] for j in out] == ["C", "A"]
    assert all(j["city"] == "Pune" for j in out)

def test_search_city_alias_and_fresher_toggle():
    assert [j["company"] for j in search(JOBS, city="Bengaluru")] == ["D"]
    assert {j["company"] for j in search(JOBS, city="Pune", fresher_only=False)} == {"A", "B", "C"}

def test_search_handles_missing_fields_and_no_filters():
    assert len(search(JOBS, fresher_only=False)) == 5
    assert search(JOBS, role_contains="zzz") == []

def _call(qs="", path="/jobs", method="GET"):
    res = {}
    body = b"".join(app({"PATH_INFO": path, "QUERY_STRING": qs, "REQUEST_METHOD": method},
                        lambda s, h: res.update(status=s)))
    return res["status"], json.loads(body)

def test_endpoint_returns_filtered_json():
    status, body = _call("city=Pune&q=analyst")
    assert status.startswith("200")
    assert body and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in body)
    assert body == search(load(DATA_PATH), city="Pune", role_contains="analyst")

def test_endpoint_errors():
    assert _call(path="/nope")[0].startswith("404")
    assert _call(method="POST")[0].startswith("405")
    assert _call("fresher=maybe")[0].startswith("400")

def test_dedupe_keeps_distinct_posts_with_same_company_title_city():
    from jobfeed.feed import dedupe
    a = {"company": "X", "title": "Dev", "city": "Delhi", "experience": "3-5 years", "url": "https://j/1"}
    b = {"company": "X", "title": "Dev", "city": "New Delhi", "experience": "Fresher", "url": "https://j/2"}
    assert len(dedupe([a, b])) == 2
    assert len(dedupe(load(DATA_PATH))) == 300
