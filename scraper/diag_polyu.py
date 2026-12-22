"""One-off: dry run of the rewritten PolyU scraper against its new JSON feed, compared
with jobs.csv (nothing is written). Removed after use."""

import csv
import time
from pathlib import Path

import core
from sites.polyu import scrape_polyu

rows = {r["id"]: r for r in csv.DictReader(open(Path(__file__).parent.parent / "jobs.csv", encoding="utf-8"))}
core._existing_descriptions.update({k: v.get("description", "") for k, v in rows.items()})
core._previous_rows.update(rows)
old = {k: v for k, v in rows.items() if v["university"] == "PolyU"}

start = time.time()
jobs = scrape_polyu()
ids = {j["id"] for j in jobs}
print(f"\ntook {time.time() - start:.0f}s; scraped {len(jobs)}; stored PolyU {len(old)}; carried over {len(ids & old.keys())}; "
      f"new {len(ids - old.keys())}")
gone = [r for k, r in old.items() if k not in ids]
print("stored not found:", [(r["id"], r["deadline"], r["title"][:40]) for r in gone])
diff = [(j["id"], old[j["id"]]["deadline"], j["deadline"]) for j in jobs if j["id"] in old and old[j["id"]]["deadline"] != j["deadline"]]
print(f"deadline differs: {len(diff)}", diff[:6])
tdiff = [(old[j["id"]]["title"][:40], j["title"][:40]) for j in jobs if j["id"] in old and old[j["id"]]["title"] != j["title"]]
print(f"title differs: {len(tdiff)}", tdiff[:4])
ddiff = [(old[j["id"]]["department"][:35], j["department"][:35]) for j in jobs if j["id"] in old and old[j["id"]]["department"] != j["department"]]
print(f"department differs: {len(ddiff)}", ddiff[:4])
for j in [j for j in jobs if j["id"] not in old][:3]:
    print(f"\n--- {j['id']} {j['date_posted']} {j['deadline']} {j['title'][:60]} | {j['apply_url']}\n{j['description'][:900]}")
