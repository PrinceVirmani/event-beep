"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    """Canonical city name. Alias lookup ignores case and surrounding spaces."""
    if not city:
        return ""
    c = " ".join(str(city).split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not experience:
        return None
    e = str(experience).lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def canonical_url(url):
    """URL without query string (utm_* etc.), fragment or trailing slash; host lowercased."""
    if not url:
        return ""
    u = urlsplit(str(url).strip())
    return u._replace(netloc=u.netloc.lower(), path=u.path.rstrip("/"), query="", fragment="").geturl()

def _key(job):
    norm = lambda s: " ".join(str(s or "").split()).lower()
    return (norm(job.get("company")), norm(job.get("title")), normalize_city(job.get("city")).lower(),
            canonical_url(job.get("url")))

def dedupe(jobs):
    """Remove the same post listed twice: same company + title + city + URL, ignoring case,
    city aliases and tracking params. URL is part of the key because distinct posts can share
    company/title/city (e.g. J005 vs J024)."""
    seen, out = set(), []
    for j in jobs:
        k = _key(j)
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Cleaned, deduped jobs filtered by city / title substring, newest first."""
    if fresher_only:
        pool = fresher_feed(jobs)
    else:
        pool = [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs)]
    if city and str(city).strip():
        want = normalize_city(city).lower()
        pool = [j for j in pool if j["city"].lower() == want]
    if role_contains and str(role_contains).strip():
        q = str(role_contains).strip().lower()
        pool = [j for j in pool if q in str(j.get("title") or "").lower()]
    # ISO dates sort lexically; missing dates go last.
    return sorted(pool, key=lambda j: str(j.get("posted_on") or ""), reverse=True)
