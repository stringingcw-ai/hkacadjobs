"""One-off: SFU's four careers pages answered the 1 Dec 2026 run with HTTP 403. What
does SFU's server send to a GitHub runner now (status, server and firewall headers,
page title), and does an ordinary headless browser get the page? Read-only; removed
after use."""

import re
import time

import requests
from playwright.sync_api import sync_playwright

from core import HEADERS

URLS = [f"https://www.sfu.edu.hk/en/career/{p}/index.html" for p in
        ("senior-management-positions", "deanship-headship-positions",
         "academic-teaching-positions", "research-project-positions")]


def title(html):
    m = re.search(r"<title[^>]*>(.*?)</title>", html or "", re.S | re.I)
    return m.group(1).strip()[:80] if m else "(none)"


for url in URLS:
    time.sleep(3)
    try:
        r = requests.get(url, headers=HEADERS, timeout=30)
        keep = {k: v[:80] for k, v in r.headers.items()
                if k.lower() in ("server", "cf-ray", "cf-mitigated", "x-amzn-waf-action", "x-cache",
                                 "x-iinfo", "x-cdn", "via", "x-akamai-transformed", "x-sucuri-id", "retry-after")}
        print(f"plain {url.split('/')[-2]}: HTTP {r.status_code}, title {title(r.text)!r}, "
              f"{r.text.count('accordion-wrap')} jobs, headers {keep}")
        if r.status_code != 200:
            print("   body starts:", " ".join(re.sub(r"<[^>]+>", " ", r.text).split())[:200])
    except requests.RequestException as e:
        print(f"plain {url}: {e}")

with sync_playwright() as p:
    browser = p.chromium.launch(channel="chromium", headless=True)
    page = browser.new_page()
    for url in URLS[2:3]:
        resp = page.goto(url, timeout=60000, wait_until="domcontentloaded")
        page.wait_for_timeout(5000)
        html = page.content()
        print(f"browser {url.split('/')[-2]}: first response HTTP {resp.status if resp else '?'}, "
              f"title {title(html)!r}, {html.count('accordion-wrap')} jobs")
        if "accordion-wrap" not in html:
            print("   text starts:", " ".join(page.inner_text("body").split())[:200])
    browser.close()
