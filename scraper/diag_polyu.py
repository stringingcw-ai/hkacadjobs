"""One-off: compare PolyU's new listing feed with the PolyU jobs in jobs.csv (do the
refs carry over? how many feed jobs are still open?) and show a job's detail fields.
Read-only; removed after use."""

import collections
import csv
import json
from datetime import date
from pathlib import Path

import requests

from core import HEADERS, parse_date_text

API = "https://jobs.polyu.edu.hk/api/external-advertisements"
stored = {r["reference"]: r for r in csv.DictReader(open(Path(__file__).parent.parent / "jobs.csv", encoding="utf-8"))
          if r["university"] == "PolyU"}
today = date.today().isoformat()
print(f"stored PolyU rows: {len(stored)}")
feed = {}
for slug in ("central_senior", "deans_heads", "academic", "rap", "research"):
    jobs = requests.get(f"{API}/listings/{slug}", headers=HEADERS, timeout=30).json()["data"]["jobs"]
    dates = collections.Counter()
    for j in jobs:
        d = parse_date_text(j.get("closeDateDescription", "").strip())
        dates["open" if (d[:4].isdigit() and d >= today) else "closed" if d[:4].isdigit() else f"other:{j.get('closeDateDescription', '')[:30]}"] += 1
        feed[j["refno"]] = (slug, d, j)
    print(f"{slug}: {len(jobs)} jobs; closing dates {dict(dates.most_common(6))}")
both = set(feed) & set(stored)
print(f"\nfeed refnos: {len(feed)}; stored refs in feed: {len(both)} of {len(stored)}; "
      f"feed jobs open and not stored: {sum(1 for k, (s, d, j) in feed.items() if k not in stored and (not d[:4].isdigit() or d >= today))}")
missing = [r for k, r in stored.items() if k not in feed]
print("stored but not in feed:", len(missing), [(r['reference'], r['deadline']) for r in missing[:8]])
open_research = sorted((d for k, (s, d, j) in feed.items() if s == "research"), reverse=True)
print("research closing dates, newest 5 / oldest 5:", open_research[:5], open_research[-5:])

job = requests.get(f"{API}/job", params={"job": "260127005", "page": "detail"}, headers=HEADERS, timeout=30).json()["data"]
print("\ndetail data keys:", list(job), "| job keys:", list(job.get("job", {})))
print(json.dumps({k: (v if not isinstance(v, str) or len(v) < 120 else v[:120] + "…") for k, v in job["job"].items()},
                 ensure_ascii=False, indent=1)[:2500])
