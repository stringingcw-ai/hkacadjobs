"""One-off: the 22 Dec 2026 run found 0 PolyU listings (usually ~187) with no fetch
errors. What do PolyU's five listing pages return to a GitHub runner now? Read-only;
removed after use."""

import re

import requests
from bs4 import BeautifulSoup

from core import HEADERS, bot_check
from sites.polyu import scrape_polyu_page

BASE = "https://jobs.polyu.edu.hk"
for path in ("central_senior.php", "deans_heads.php", "academic.php", "rap.php", "research.php"):
    url = f"{BASE}/{path}"
    try:
        r = requests.get(url, headers=HEADERS, timeout=30)
    except requests.RequestException as e:
        print(f"{path}: {e}")
        continue
    soup = BeautifulSoup(r.text, "html.parser")
    title = soup.title.get_text(strip=True)[:80] if soup.title else "(none)"
    tables = soup.find_all("table")
    rows = sum(len(t.find_all("tr")) for t in tables)
    print(f"\n{path}: HTTP {r.status_code}, final URL {r.url}, {len(r.text)} chars, title {title!r}, "
          f"bot check {bot_check(r) or 'no'}, tables {len(tables)}, rows {rows}, parsed {len(scrape_polyu_page(url))}")
    print("  text starts:", " ".join(soup.get_text(" ").split())[:300])
    if tables:
        print("  first table rows:", [" | ".join(c.get_text(' ', strip=True)[:40] for c in tr.find_all(['td', 'th']))
                                     for tr in tables[0].find_all("tr")[:3]])
    links = sorted({a["href"] for a in soup.select("a[href]") if re.search(r"job|vacanc|career", a["href"], re.I)})[:10]
    print("  job-like links:", links)
