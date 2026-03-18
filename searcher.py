"""
searcher.py — Job search engine for JobHunt
Sources: RemoteOK API, Adzuna API, DuckDuckGo fallback
"""
import requests
import json
import os
import time
import re
from datetime import datetime
from duckduckgo_search import DDGS

# ── Your Skills Profile ────────────────────────────────────────────────────────
YOUR_SKILLS = [
    "python", "unity", "c#", "game design", "game developer",
    "renpy", "visual novel", "pygame", "godot", "game dev"
]

SEARCH_PROFILES = [
    {"title": "Game Developer",  "keywords": "game developer unity",      "remote": True, "cairo": True},
    {"title": "Python Developer","keywords": "python developer junior",    "remote": True, "cairo": True},
    {"title": "Unity Developer", "keywords": "unity developer c# junior",  "remote": True, "cairo": False},
    {"title": "Game Designer",   "keywords": "game designer entry level",  "remote": True, "cairo": True},
    {"title": "Junior Dev",      "keywords": "junior developer entry level","remote": True, "cairo": True},
]

# ── Match Score ────────────────────────────────────────────────────────────────
SCORE_KEYWORDS = {
    "python":       20, "unity":        20, "game":         15,
    "c#":           15, "junior":       15, "entry":        12,
    "remote":       10, "cairo":        10, "developer":     8,
    "designer":      8, "pygame":       10, "godot":        10,
    "visual novel":  8, "renpy":        10, "internship":   12,
}

def score_job(title, description, location=""):
    text = f"{title} {description} {location}".lower()
    score = 0
    matched = []
    for keyword, points in SCORE_KEYWORDS.items():
        if keyword in text:
            score += points
            matched.append(keyword)
    return min(score, 100), matched

# ── RemoteOK ───────────────────────────────────────────────────────────────────
def search_remoteok(keywords):
    try:
        headers = {"User-Agent": "JobHunt/1.0"}
        resp = requests.get("https://remoteok.com/api", headers=headers, timeout=10)
        jobs = resp.json()
        results = []
        kw_list = keywords.lower().split()
        for job in jobs[1:]:  # First item is metadata
            title = job.get("position", "")
            desc  = job.get("description", "")
            tags  = " ".join(job.get("tags", []))
            text  = f"{title} {desc} {tags}".lower()
            if any(kw in text for kw in kw_list):
                score, matched = score_job(title, desc, "remote")
                results.append({
                    "id":          f"rok_{job.get('id','')}",
                    "title":       title,
                    "company":     job.get("company", "Unknown"),
                    "location":    "Remote",
                    "url":         job.get("url", ""),
                    "description": re.sub(r'<[^>]+>', '', desc)[:300],
                    "salary":      job.get("salary", ""),
                    "posted":      job.get("date", ""),
                    "source":      "RemoteOK",
                    "score":       score,
                    "matched":     matched,
                    "saved":       False,
                    "status":      "new",
                })
        return results
    except Exception as e:
        print(f"RemoteOK error: {e}")
        return []

# ── Adzuna ─────────────────────────────────────────────────────────────────────
ADZUNA_APP_ID  = "guest"   # Free tier - limited but works
ADZUNA_APP_KEY = "guest"

def search_adzuna(keywords, location="cairo", country="eg"):
    try:
        url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"
        params = {
            "app_id":        ADZUNA_APP_ID,
            "app_key":       ADZUNA_APP_KEY,
            "what":          keywords,
            "where":         location,
            "results_per_page": 10,
            "content-type":  "application/json",
        }
        resp = requests.get(url, params=params, timeout=10)
        data = resp.json()
        results = []
        for job in data.get("results", []):
            title = job.get("title", "")
            desc  = job.get("description", "")
            loc   = job.get("location", {}).get("display_name", "")
            score, matched = score_job(title, desc, loc)
            results.append({
                "id":          f"adz_{job.get('id','')}",
                "title":       title,
                "company":     job.get("company", {}).get("display_name", "Unknown"),
                "location":    loc,
                "url":         job.get("redirect_url", ""),
                "description": desc[:300],
                "salary":      f"{job.get('salary_min','')} - {job.get('salary_max','')}",
                "posted":      job.get("created", ""),
                "source":      "Adzuna",
                "score":       score,
                "matched":     matched,
                "saved":       False,
                "status":      "new",
            })
        return results
    except Exception as e:
        print(f"Adzuna error: {e}")
        return []

# ── DuckDuckGo Fallback ────────────────────────────────────────────────────────
def search_duckduckgo(keywords, location=""):
    try:
        query = f"{keywords} {location} job site:linkedin.com OR site:indeed.com OR site:glassdoor.com"
        results = []
        with DDGS() as ddgs:
            hits = list(ddgs.text(query, max_results=10))
        for hit in hits:
            title = hit.get("title", "")
            desc  = hit.get("body", "")
            url   = hit.get("href", "")
            score, matched = score_job(title, desc, location)
            results.append({
                "id":          f"ddg_{hash(url)}",
                "title":       title,
                "company":     _extract_company(url),
                "location":    location or "Unknown",
                "url":         url,
                "description": desc[:300],
                "salary":      "",
                "posted":      datetime.now().strftime("%Y-%m-%d"),
                "source":      "Web Search",
                "score":       score,
                "matched":     matched,
                "saved":       False,
                "status":      "new",
            })
        return results
    except Exception as e:
        print(f"DuckDuckGo error: {e}")
        return []

def _extract_company(url):
    try:
        domain = url.split("/")[2].replace("www.", "")
        if "linkedin" in domain: return "via LinkedIn"
        if "indeed"   in domain: return "via Indeed"
        if "glassdoor"in domain: return "via Glassdoor"
        return domain
    except:
        return "Unknown"

# ── Main Search ────────────────────────────────────────────────────────────────
def run_search(keywords, location="remote", on_progress=None):
    """Run full search across all sources. Returns list of job dicts."""
    all_results = []
    seen_ids    = set()

    def add_results(new_jobs):
        for job in new_jobs:
            if job["id"] not in seen_ids:
                seen_ids.add(job["id"])
                all_results.append(job)

    if on_progress: on_progress("Searching RemoteOK...")
    add_results(search_remoteok(keywords))

    if "cairo" in location.lower() or "egypt" in location.lower():
        if on_progress: on_progress("Searching Adzuna Egypt...")
        add_results(search_adzuna(keywords, "cairo", "eg"))

    if on_progress: on_progress("Searching RemoteOK globally...")
    add_results(search_adzuna(keywords, "", "gb"))  # UK as proxy for remote

    if on_progress: on_progress("Web search fallback...")
    add_results(search_duckduckgo(keywords, location))

    # Sort by score descending
    all_results.sort(key=lambda x: x["score"], reverse=True)
    return all_results

def run_all_profiles(on_progress=None):
    """Run searches for all default profiles."""
    all_jobs = []
    seen     = set()
    for profile in SEARCH_PROFILES:
        loc = "remote cairo" if profile["cairo"] else "remote"
        if on_progress: on_progress(f"Searching: {profile['title']}...")
        jobs = run_search(profile["keywords"], loc)
        for job in jobs:
            if job["id"] not in seen:
                seen.add(job["id"])
                all_jobs.append(job)
    all_jobs.sort(key=lambda x: x["score"], reverse=True)
    return all_jobs

if __name__ == "__main__":
    print("Testing search...")
    jobs = run_search("game developer unity junior", "remote")
    for j in jobs[:5]:
        print(f"{j['score']}% — {j['title']} @ {j['company']} ({j['source']})")