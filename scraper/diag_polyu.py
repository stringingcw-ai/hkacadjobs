"""One-off: PolyU's job site became a JavaScript app (every listing page is a 632-char
shell). Load it in a headless browser and record the data requests it makes, the
rendered page, and what a job's own page looks like now. Read-only; removed after use."""

from playwright.sync_api import sync_playwright

BASE = "https://jobs.polyu.edu.hk"
seen = []

def log(resp):
    try:
        rtype = resp.request.resource_type
        if rtype in ("xhr", "fetch") or "json" in resp.headers.get("content-type", ""):
            body = ""
            try:
                body = resp.text()[:600]
            except Exception:
                pass
            seen.append((resp.request.method, resp.status, resp.url[:160], resp.headers.get("content-type", "")[:40], body))
    except Exception:
        pass


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    page.on("response", log)
    for path in ("", "academic.php"):
        url = f"{BASE}/{path}"
        resp = page.goto(url, timeout=60000, wait_until="networkidle")
        page.wait_for_timeout(4000)
        text = " ".join(page.inner_text("body").split())
        print(f"\n=== {url}: HTTP {resp.status if resp else '?'}, now at {page.url}, title {page.title()!r}")
        print("  text:", text[:700])
        links = sorted({a for a in page.eval_on_selector_all("a[href]", "els => els.map(e => e.href)")
                        if "polyu" in a})[:25]
        print("  links:", links)
        print("  rows/cards:", page.locator("tr").count(), "tr,", page.locator("[class*=job], [class*=Job]").count(), "job-class elements")
    print("\n=== data requests:")
    for m, s, u, ct, body in seen:
        print(f"  {m} {s} {u} [{ct}]")
        if body:
            print("     ", body.replace("\n", " ")[:600])
    # A job's own page, from the first link that looks like one
    browser.close()
