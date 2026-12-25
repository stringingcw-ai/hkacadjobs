# Changelog

All notable changes to HKAcadJobs are recorded here, grouped by date.

---

## 2026-12-22

### Scraping and data
- PolyU jobs are found again. PolyU rebuilt its job site as a JavaScript app on 21/22 Dec, so the 22 Dec run found no PolyU jobs (the site kept showing the previous day's). The scraper now reads the data the new site itself loads. PolyU jobs keep their ids, so jobs already listed aren't announced as new again, and their links now go to the new job pages

---

## 2026-12-07

### Scraping and data
- A university website that turns automated visitors away no longer turns the whole nightly check red. Saint Francis University (SFU) has answered every run since 1 Dec with Cloudflare's "Just a moment..." bot check, so no SFU jobs could be read. Such a site is now marked as blocked: its jobs from before stay listed (for up to 14 days, as for any failing site) and the check shows a warning; once they are gone it is an error again

---

## 2026-11-22

### Scraping and data
- HKUST jobs link to their own ad. Every HKUST job with an Interfolio link (56 today) linked to the job listed after it on HKUST's careers page, and its summary was made from that job's ad: "CHEM - Faculty Positions" read like a finance post. Each job now gets the link in its own card, and the summaries of jobs whose link changes are made again on the next run

---

## 2026-11-21

### Scraping and data
- EdUHK's academic jobs are read more reliably. On 21 Nov the scraper found no Academic / Teaching posts at EdUHK (usually about 20) and showed the previous day's instead. It now waits until each category page shows its jobs or EdUHK's "No results found.", tries a page again if it shows neither, and looks a second time before taking a category as empty

---

## 2026-11-20

### Scraping and data
- HKU jobs are found again. HKU moved its careers site on 19/20 Nov, and the 20 Nov run found no HKU jobs (the site kept showing the previous day's). The scraper now reads the new site's search, all 16 pages, in a browser: the site turns plain requests away after about five. HKU jobs keep their ids, so jobs already listed aren't announced as new again, and their links now go to the new job pages. Some jobs also show their real department (e.g. University Libraries) instead of "University of Hong Kong"

---

## 2026-10-13

### Scraping and data
- HKUST stops dropping out of the daily scrape. Its careers page sometimes took over 30 seconds to finish loading, so HKUST returned no jobs and failed the 6, 9 and 13 Oct runs. The scraper now waits only for the job cards (up to a minute) and retries each listing page up to three times

---

## 2026-10-03

### CV matching
- Match alert emails work. The first two daily runs after launch sent none: the matching service turned the run's requests away, because Supabase gives the service and the run two different forms of the service key. A key that claims the service role is now accepted once Supabase confirms it

---

## 2026-09-30

CV matching ("Find jobs that fit your CV"), live for everyone as a trial (see `CV_MATCH_LAUNCH.md`).

### CV matching
- Violet buttons mark the new feature: "✨ Find jobs that fit your CV" at the top of the page, and "For you" in the nav once someone has matches
- No hint text under the "✨ Find jobs that fit your CV" button
- Signed-in users add a CV: a PDF, Word or text file, pasted text, or a link to a web page about their work. Claude Sonnet 5.5 builds a profile they can check and change, then picks the open positions that fit them best, with a reason and anything worth checking for each
- Files are read in the browser, and email addresses, phone numbers, ID numbers and details such as date of birth are removed before any text is sent. The CV is never stored
- A "Jobs that fit you" view with the reasons, fit labels next to matching jobs in the listing, and "Why this may suit you" in the job panel
- Signed-out visitors see a short intro and a free sign-up. After the magic link, the flow picks up at "Add your CV"
- Users can choose to save their profile and get a daily email when new jobs fit it. "My CV profile" in the account menu switches the emails off, re-runs the match or deletes the profile
- The matching runs in a Supabase Edge Function (`supabase/functions/match-jobs`), with daily limits per account, a site-wide daily budget and a kill switch

### Site
- A Privacy section in About, linked from the footer
- GA4 `sign_up` and `login` events for magic-link sign-ins
- Phones: the sort buttons wrap instead of making the page wider than the screen, which had pushed pop-ups off-centre
- Pressing Escape with no job open no longer adds a browser-history entry
- The "New: filter and sort jobs by when they were posted" banner above the header is gone

---

## 2026-09-27

Fixes from the September health check (`HEALTH_CHECK_2026-09.md`).

### Alerts
- Alerts reach subscribers again (`alert_enabled` is saved when alerts are turned on); the unsubscribe link works and emails carry a `List-Unsubscribe` header
- Matching mirrors the site's filters (area, department groups, phrase search); a sent log means no job is emailed twice; emails link to the job's page (with UTM tags) and go out only once the page is live

### Scraping and data
- Scrape health gate: an institution that crashes, returns nothing or far fewer jobs than usual keeps its previous jobs and fails the run, so the owner is emailed
- Job registry: jobs that briefly drop off a portal keep their original date and aren't flagged NEW again
- HKU loads every job in one request; THEi, HKBU and Lingnan use each careers site's own paging or API; CUHK retries and reuses known deadlines; HKUST no longer re-summarises jobs daily, and its ~100 PeopleSoft-only jobs get real descriptions instead of a placeholder; SFU and Chu Hai deep-link to each job with text fragments; CPCE's screening date is no longer treated as a deadline
- `deadline` holds dates only; wording such as "Open until filled" moves to a new `deadline_note` column
- AI summaries use structured output (and the Batches API at half price); each job is summarised once; salary and start date are filled from the summary
- The scraper is split into `core.py`, `summaries.py` and one module per institution in `sites/`, with a pytest suite

### Site and SEO
- Job data and URL parameters are escaped before rendering; only http(s) apply links are used
- The table paints from `jobs-lite.csv`, then loads descriptions; closed `?job=` links explain that the job has closed
- Job pages are stable (rewritten only when the job changes), have valid JobPosting data, breadcrumbs, related jobs and a tracked Apply button; closed jobs keep a `noindex` page for 60 days
- The newest 50 jobs are written into `index.html` for crawlers; static canonical URL and favicon added; expired welcome modal removed

### Operations
- Pinned dependencies, pip and browser caching, a run timeout, no overlapping runs, an off-peak schedule; the dead one-off workflow is removed
- New weekly Apply-link check and a lint + tests workflow

---

## 2026-04-11

### SEO — Static job pages overhaul
- **Removed JS redirect** from generated `/jobs/<slug>-<id>/` pages — the previous `window.location.replace` was being treated as a soft 404 by Googlebot and prevented the static content from being indexed
- **Full job description rendered in visible HTML** — each static page now includes the structured description (duties, requirements, appointment, key dates) parsed from the markdown-ish format used in `jobs.csv`, so Googlebot sees real content instead of a stub
- **Twitter Card tags** added per job (`twitter:card`, `twitter:title`, `twitter:description`, `twitter:image`) for rich previews on Twitter/X
- **Open Graph image** (`og:image` pointing to `/og-image.png`) added per job so WhatsApp / LinkedIn / Slack previews show a proper card instead of a text-only preview
- **JobPosting JSON-LD enriched** — added `identifier`, `industry`, `applicantLocationRequirements`, and a 90-day `validThrough` fallback for jobs without an explicit deadline (Google for Jobs requires `validThrough`)
- **Standalone page layout** — generated pages now have a proper HKAcadJobs nav bar, breadcrumb, info grid, description sections, apply button, and "Browse more positions" link back to the SPA. No longer a bare redirect stub
- **Canonical URL stays in sync with SPA** — when the main site is loaded with `?job=ID`, the SPA now dynamically updates `<link rel="canonical">` to point at the static page at `/jobs/<slug>-<id>/`, signalling to Google that the query-parameter URL is a duplicate of the canonical static page
- Added `jobSlug()` / `jobStaticUrl()` helpers in `index.html` that mirror `scraper/generate_job_pages.py::slugify` exactly so the canonical URL is always correct
- Removed stray duplicate `<link rel="canonical">` tag from homepage `<head>`

---

## 2026-03-15

### New Institutions
- Added **HKU SPACE** (HKU School of Professional and Continuing Education) — scrapes career listings page with Playwright
- Added **CPCE / HKCC / SPEED** (College of Professional and Continuing Education, PolyU) — scrapes listing page; deadline format `DD-Mon-YYYY` normalised to `YYYY-MM-DD`; uses PolyU logo
- Added **HKCHC** (Hong Kong Chu Hai College) — renamed from previous `CHUHAI` code throughout scraper, CSV, and frontend
- Added **THEi** (Technological and Higher Education Institute of Hong Kong) — Playwright scraper handles two Elementor Loop Grid sections (infinite scroll + click-to-load); fetches detail pages for reference numbers

### UI — Filters
- **Multi-select for Institutions and Ranks** — replaced single-select dropdowns with custom checkbox panels; button label updates to show selected count ("3 selected") or single name; each panel has a sticky Reset button
- **Rank / Role type sync** — selecting Academic hides Non-Academic from the rank panel; selecting Non-Academic locks rank to Non-Academic and disables the dropdown; switching back to All Types restores full panel and clears auto-selected rank
- **Academic / Non-Academic filter** — dropdown (All Types / Academic / Non-Academic) with active chip and `?role=` URL param
- **Removed department filter** — department dropdown removed from filter bar
- **Save filter CTA** — filled yellow star icon ★ button appears inline after the last active chip; clicking opens a named-save popover (pre-filled auto-label, Enter to save); "Clear all" link removed in favour of inline positioning
- Multi-select state reflected in shareable URL: `?uni=PolyU,CityU&rank=Professor,Lecturer`

### UI — Saved tab
- **Save filter** — star icon save button replaces "Copy filter" in the active chips bar; popover uses `position: fixed` so it renders correctly on mobile
- **Saved filters section** — saved filter cards appear at the top of the Saved tab showing name, criteria tags, Search, Share, and Delete actions
- **Share saved filter** — Share button on each saved filter card; uses Web Share API on mobile, clipboard fallback on desktop; constructs a shareable URL from the saved filter state
- **Delete icon** — bin SVG icon on saved filter delete button for compact layout
- **Search button** — "Apply filter" renamed to "Search" on saved filter cards
- **Saved tab layout** — search and filter bar hidden on saved page; "Saved Filters" and "Saved Positions" section titles added; empty state shows correct message
- **Header count** — Saved nav button count now reflects saved positions + saved filters combined

### UI — Feedback & CTA polish
- **Action toasts** — toast notification shown when saving a filter, saving a position, removing a saved filter, or removing a saved position
- **Filters applied toast** — clicking Search on a saved filter card shows a "Filters applied" toast on the results screen
- **Accent button colour** — Apply and Search button backgrounds updated to brand accent orange
- **Reset all filters in banner** — "Reset all filters" text link appears right-aligned inside the positions-found banner whenever any filter is active; also added below the empty-state no-results message
- **New institutions banner** — banner text appends "now including VTC, HKU SPACE, SPEED, THEi & HKCHC" when no filters are active
- **New institutions toast** — dismissible toast announces new institutions on first visit (self-gates until institution data is present; one-time per user via localStorage)

### Bug fixes
- Fixed expired jobs incorrectly showing NEW badge — scraper now checks `is_active()` before setting `is_new = TRUE` on newly scraped jobs
- Fixed "New today" header count diverging from NEW badge count — removed localStorage caching; both now derive from `date_added === latestScrapeDate`
- Fixed CPCE dates stored as `DD-Mon-YYYY` bypassing `is_active()` — added `%d-%b-%Y` / `%d-%B-%Y` to `parse_date_text()` formats and normalised 31 affected rows in CSV
- Fixed institution dropdown still showing "Chu Hai" after HKCHC rename — removed stale `UNI_DISPLAY` override so it falls back to the code

---

## 2026-03-10

### UI
- Results list now sorted by academic area after new jobs (Medicine & Health → Engineering → Computer Science & AI → Science & Mathematics → Business → Arts & Humanities → Social Sciences → Education → Law → Architecture & Design → Administration → Other), then by institution, then by date added

### Scraper — AI Summary
- Improved Key Dates extraction: model now identifies and labels all dates found on the detail page (closing date, review date, start date, interview date etc.) with format `Label: Date` per bullet, instead of a single unlabelled deadline
- Increased summarisation max_tokens to 600 to accommodate multiple date bullets
- Added `--force-resummary` flag to scraper to re-run AI summaries for all jobs ignoring cached summaries; used for one-time re-summarisation on 2026-03-11
- Scheduled one-time GitHub Actions workflow to remove `--force-resummary` flag on 2026-03-12

### Scraper — Description coverage fixes
- **CityU**: switched detail page fetching from `requests` to Playwright to bypass Incapsula bot protection — coverage improved from 13% to 100%
- **HKBU**: strip HTML tags from Oracle HCM API description field; extend Playwright detail visit to extract descriptions (not just closing dates); add caching — coverage improved from 0% to 99.5%
- **HKSYU**: extract text from PDF job ads using `pypdf` for AI summarisation — coverage improved from 0% to 100%
- **HKU**: use fresh browser context every 20 requests with randomised 2.5–4.5s delay to reduce session-based rate limiting
- **HKUST**: revert detail fetch to Interfolio-only — PeopleSoft URLs are HKUST-internal and always timeout, wasting ~44min per scrape run
- **HKU/HKBU/HKSYU**: restore cached descriptions on bot detection instead of silently leaving placeholder
- Added `pypdf` to workflow pip install

### Infrastructure
- Fixed daily scraper push rejection when `deploy-lecturer-rename` workflow commits concurrently: added `git pull --rebase` before push

---

## 2026-03-09 (updated)

### Scraper
- Added VTC (Vocational Training Council) as 13th institution — covers full-time (tab1) and part-time (tab2) listings from vtc.edu.hk; parses title, division, department, deadline, reference, and detail page description

### UI — Terminology
- Renamed "University" to "Institution" throughout: filter dropdown, table header, and active filter chip label

### UI — Filter bar polish
- Removed "Groups:" and "Filtered by:" prefix labels; show pill values only
- Removed border separators between filter bar, group chips, and filtered-by rows
- Added persistent bottom border to sticky controls as separator when no filters are applied
- Filtered-by row now stays visible on mobile when filter bar is collapsed
- Aligned group chip and filter chip font size to match dropdowns (0.84rem)
- Tightened padding between filter bar sections; reduced gap between search bar and filtered-by row in collapsed state

### UI — Mobile fixes
- Fixed filter dropdowns being clipped: increased `filter-expandable` max-height to 220px
- Fixed filter dropdowns overflowing screen width on mobile: selects now flex to 50% width with `min-width: 0`

### UI — Announcement toast
- Added dismissible toast notification (bottom-right on desktop, full-width on mobile) announcing VTC as a new institution
- Toast self-gates: only appears once VTC jobs are present in loaded data; silently inactive until scraper adds VTC
- One-time per user via localStorage; auto-dismisses after 7s; styled in brand accent colour

### Infrastructure
- Scheduled one-time GitHub Actions workflow to rename "Lecturer" → "Senior Lecturer/Lecturer" in filter dropdown at 09:58 HKT (2 minutes before daily scrape)

---

## 2026-03-08

### UI — Mobile
- Added collapsing filter bar for mobile: scrolling down from any position collapses the filter dropdowns to a single search bar + "Filters ▼" pill; scrolling back to the top auto-expands
- Active filter count badge on pill turns orange when filters are applied
- Tapping the pill manually expands filters; stays expanded until next downward scroll
- Filter collapse uses GPU-accelerated `max-height` + `translateY` + `opacity` animation (cubic-bezier easing) for smooth performance on iOS Safari
- Fixed filter dropdown reflow: removed `flex-wrap: nowrap` on collapse to prevent selects shifting sideways before animating
- Fixed white gap when "Filtered by" row collapses: padding now animates to zero alongside height
- Removed top border on job table wrap on mobile (was showing a thin line above the first result card)

### UI — Hero stats
- Open Positions and New Today counters now animate on page load with a fade + slide-up entrance
- Count-up animation uses 2s ease-out cubic deceleration (exponent 3) — rushes through early numbers then dramatically slows to the final value
- Stats staggered: Open Positions starts at 100ms, New Today at 300ms

### Scraper
- `detect_rank()`: Teaching Consultant and academic-context consultant titles (language, academic, education, learning) now classified as Lecturer instead of Non-Academic

---

## 2026-03-07

### UI
- Replaced bookmark icons (🔖/🔲) with filled/unfilled SVG star icons throughout (list rows, detail panel, nav button, empty saved state)
- Star icons styled in brand yellow (`--bookmark`); unfilled star has thicker stroke (2.2) and 0.6 opacity
- Saved nav button now toggles between saved and all results view; shows yellow outline highlight when in saved view
- Results banner: repurposed from "N new positions added today" to "N positions found" — updates dynamically on every filter change
- Results banner hidden when in saved view or when no results match the active filters
- Department tag contrast improved: `#3d3a34` text on `#e8e4dc` background across both list and detail panel
- Header title updated: "Every university opening in Hong Kong, in one place."

### Scraper
- Added `infer_dept_from_title()` utility: extracts department from job title via three regex patterns ("Role in Dept", "Head of Dept", "Role (Dept)")
- Applied to HKBU API path, HKBU Playwright fallback, and EdUHK scraper — fixes ~59 of 74 blank-department jobs
- HKBU Playwright fallback now falls back to university name instead of leaving department blank

---

## 2026-03-06

### UI
- New badge extended to show for jobs added in the last 2 days (today and yesterday); `statNew` counter in header still reflects today-only count
- Removed "All Positions / Saved" tab switcher from filter bar; saved positions now accessible via nav button only
- Fixed loading text: removed stale "from Google Sheets" reference
- Added 15-second fetch timeout with user-facing error message on abort
- Removed result count from filter bar; count now shown exclusively in the green banner below filters

### SEO & Infrastructure
- Custom domain configured: www.hkacadjobs.org (CNAME added, GitHub Pages verified)
- Canonical URL and Open Graph URLs updated from GitHub Pages URL to www.hkacadjobs.org
- Google Analytics (GA4) and Google Search Console verification already present in index.html

---

## 2026-03-05

### Scraper — Rank classification
- Moved Tenure-Track check to top of `detect_rank()` to prevent slippage into Professor/Assistant Professor ranks
- Added new ranks: `Tenure-Track`, `Postdoctoral` (merged Doctoral/PhD Fellow), `Research Assistant/Associate`, `Teaching Assistant`, `Senior Management`
- Removed `Deans/Heads` and `General` ranks
- Added optional `description` parameter to `detect_rank()` for richer classification
- Added re-ranking pass in `main()` after all jobs and descriptions are collected
- Removed "scientist" from `NON_ACADEMIC_KEYWORDS` (was incorrectly catching Research Engineer/Scientist)

### Scraper — Description fixes
- HKU: added bot-check detection guard (skips pages containing Cloudflare/security-check markers)
- HKUST: fixed Interfolio URL mapping — JS TreeWalker now stops before containers with more than one Job ID, preventing wrong apply_url assignment
- HKUST: added cache invalidation when `apply_url` changes so stale descriptions are re-fetched
- Cleared 129 stale HKUST descriptions from jobs.csv

### Scraper — Area classification
- Expanded `AREA_GROUPS` keyword lists across all 11 areas to reduce "Other" from ~15% to ~9.5%
- Added keywords covering: aviation, logistics, maritime, geo-informatics, IoT, cybersecurity, wellness, ageing, suicide studies, machine creativity, and more

### UI — Bug fixes
- Fixed endless loading: `updateBkUI()` was calling `getElementById('tabBkCount')` on a removed element, throwing TypeError before `loadData()` ran
- Fixed `switchTab()` crash caused by references to removed `tabAll`/`tabSaved` elements

---

## 2026-03-04

### Initial features (baseline)

- Daily scraper covering 12 HK universities via GitHub Actions
- Static GitHub Pages site with CSV-based data loading
- Search and filter by keyword, university, department, area, and rank
- Cascading area → department group chip filters
- Sortable deadline column
- Detail side panel with AI summary (Claude Haiku), apply link, and save button
- New badge and highlighted rows for jobs added today
- Colour-coded deadline tracker (urgent / soon / ok)
- University logos in list and panel
- Mobile-responsive card layout
- Bookmark/save positions with localStorage persistence
- Google Analytics (GA4) and Google Search Console integration
