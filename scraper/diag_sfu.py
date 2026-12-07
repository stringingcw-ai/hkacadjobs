"""One-off: run the SFU scraper with the new bot-check detection against the live
site (nothing is written): does SFU still answer with Cloudflare's challenge, and
is it recorded as a bot check? Removed after use."""

import core
from sites.sfu import scrape_sfu

jobs = scrape_sfu()
print(f"\nSFU jobs: {len(jobs)}; hosts that answered with a bot check: {core.BLOCKED_HOSTS or 'none'}")
