"""One-off: PolyU's new job site reads JSON from /api/external-advertisements/. Print the
shape of a listing (its jobs' fields) as a plain request, and the data requests a job's
own page makes in a browser. Read-only; removed after use."""

import json
import re

import requests
from playwright.sync_api import sync_playwright

from core import HEADERS

API = "https://jobs.polyu.edu.hk/api/external-advertisements"
r = requests.get(f"{API}/listings/academic", headers=HEADERS, timeout=30)
print("listing academic: HTTP", r.status_code, r.headers.get("content-type"))
data = r.json()["data"]
print("data keys:", list(data))
for k, v in data.items():
    if isinstance(v, list) and v and k != "departments":
        print(f"\n'{k}': {len(v)} items; first two:")
        print(json.dumps(v[:2], ensure_ascii=False, indent=1)[:2500])
ref = None
for k, v in data.items():
    if isinstance(v, list) and v and isinstance(v[0], dict) and k != "departments":
        first = v[0]
        ref = next((str(first[f]) for f in first if re.search(r"ref|job|id|no", f, re.I)) if False else None, None)

for slug in ("central_senior", "deans_heads", "rap", "research"):
    rr = requests.get(f"{API}/listings/{slug}", headers=HEADERS, timeout=30).json()["data"]
    print(f"{slug}: " + ", ".join(f"{k}={len(v)}" for k, v in rr.items() if isinstance(v, list)))

seen = []
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.on("response", lambda resp: seen.append((resp.status, resp.url[:160], resp.text()[:1500]))
            if "/api/" in resp.url else None)
    page.goto("https://jobs.polyu.edu.hk/job_detail?job=260127005", timeout=60000, wait_until="networkidle")
    page.wait_for_timeout(3000)
    print("\n=== job page:", page.title(), "|", " ".join(page.inner_text("body").split())[:600])
    browser.close()
print("\njob page data requests:")
for s, u, body in seen:
    print(f"  {s} {u}\n     {body[:1500]}")
