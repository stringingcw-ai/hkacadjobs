"""Hong Kong Polytechnic University: job scraper."""

import json

import requests
from bs4 import BeautifulSoup

from core import (
    clean, detect_rank, detect_type, HEADERS, is_active, is_within_retention, make_id,
    parse_date_text, _existing_descriptions, _has_good_desc, _previous_rows,
)

# PolyU's job site became a JavaScript app on 21/22 Dec 2026: the old listing pages
# (academic.php, ...) now return an empty app shell, and the app reads JSON from here.
SITE = "https://jobs.polyu.edu.hk"
API = f"{SITE}/api/external-advertisements"
# The categories scraped before the change; management and general posts were never
# included.
CATEGORIES = ("central_senior", "deans_heads", "academic", "rap", "research")


def get_json(path, params=None):
    """The `data` of an API response; raises if the request or the API fails."""
    resp = requests.get(f"{API}/{path}", params=params, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    body = resp.json()
    if not body.get("success"):
        raise RuntimeError(f"{path}: {body.get('message') or 'not successful'}")
    return body["data"]


BREAK = "\ue000"  # marks where a line ends; newlines in the HTML are just spaces


def html_text(html):
    """Plain text of a description's HTML, a line per paragraph, list item or heading;
    bold text and links stay inside their sentence."""
    soup = BeautifulSoup(html or "", "html.parser")
    for br in soup.find_all("br"):
        br.replace_with(BREAK)
    for block in soup.find_all(["p", "li", "div", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "ul", "ol", "table"]):
        block.insert_before(BREAK)
        block.append(BREAK)
    return "\n".join(line for line in (clean(t) for t in soup.get_text().split(BREAK)) if line)


def scrape_polyu_detail(ref, debug=False):
    """A job's description and posting date from its detail feed (the data behind
    jobs.polyu.edu.hk/job_detail?job=<ref>). Returns (description, date_posted),
    either "" when it can't be read."""
    try:
        data = get_json("job", {"job": ref, "page": "detail"})
    except Exception as e:
        print(f"  ⚠️  PolyU job {ref}: {e}")
        return "", ""
    job = data.get("job") or {}
    if debug:
        print(f"\n  🔍 DEBUG PolyU job {ref}: available={data.get('available')}")
        print(json.dumps({k: v if not isinstance(v, str) else v[:200] for k, v in job.items()},
                         ensure_ascii=False, indent=1))
    if not data.get("available") or not job:
        return "", ""
    parts = [html_text(job.get(k)) for k in ("description", "remuneration", "extraDescription")]
    description = "\n\n".join(p for p in parts if p)[:8000]
    return description, parse_date_text(clean(job.get("postingDate", "")))


def listings():
    """Every job in the scraped categories, deduplicated by reference number. A
    category that doesn't load is skipped (and said so); the others still count."""
    raw, seen = [], set()
    for slug in CATEGORIES:
        try:
            jobs = get_json(f"listings/{slug}").get("jobs") or []
        except Exception as e:
            print(f"  ⚠️  PolyU {slug} listing failed: {e}")
            continue
        for j in jobs:
            ref = clean(j.get("refno", ""))
            title = clean(j.get("position", ""))
            if not ref or not title or ref in seen:
                continue
            seen.add(ref)
            raw.append({
                "ref":      ref,
                "title":    title,
                "dept":     clean(j.get("department", "")),
                "project":  clean(j.get("projectTitle", "")),
                "deadline": parse_date_text(clean(j.get("closeDateDescription", ""))),
            })
    return raw


def scrape_polyu():
    """PolyU: the listing feed of each category, then each new job's detail feed for
    its description (jobs with a summary already keep it)."""
    print("📋 Scraping PolyU...")
    raw = listings()
    print(f"  ↳ Found {len(raw)} listings across all categories")

    active = [j for j in raw if is_within_retention(j["deadline"])]
    print(f"  ↳ {len(active)} open or recently closed (skipped {len(raw) - len(active)} closed earlier)")
    jobs, fetched = [], 0
    for j in active:
        ref, title, dept, deadline = j["ref"], j["title"], j["dept"], j["deadline"]
        job_id = make_id("POLYU", ref)
        apply_url = f"{SITE}/job_detail?job={ref}"
        if _has_good_desc(job_id):
            description = _existing_descriptions[job_id]
            date_posted = (_previous_rows.get(job_id) or {}).get("date_posted", "")
        else:
            description, date_posted = scrape_polyu_detail(ref)
            fetched += 1
        if not description:
            description = (f"{title}{' — Project: ' + j['project'] if j['project'] else ''} ({dept}). "
                           f"See application link for full details.")
        jobs.append({
            "id":               job_id,
            "title":            title,
            "rank":             detect_rank(title),
            "university":       "PolyU",
            "university_full":  "Hong Kong Polytechnic University",
            "department":       dept,
            "deadline":         deadline,
            "is_new":           "TRUE" if is_active(deadline) else "FALSE",
            "date_posted":      date_posted,
            "reference":        ref,
            "position_type":    detect_type(title),
            "salary":           "",
            "start_date":       "",
            "apply_url":        apply_url,
            "description":      description,
        })
    print(f"  ↳ Read {fetched} job pages for descriptions")
    print(f"  ✅ PolyU: {len(jobs)} jobs found")
    return jobs
