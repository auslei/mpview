From: docs/plans/mpview-plan-20261217.md, docs/research/data-sources-and-hosting-20261217.md

# Victorian skeleton

## Preamble

- **Motivation:** show voters how much real-world work experience their state MPs had before politics, with every fact sourced.
- **Goal:** a live site with real Victorian data before 25 Feb 2027 (the NSW candidate list goes out that day). NSW is added after that, and polling day is 13 March 2027.
- **Usability:** a voter lands on the front page, finds their MP or district (list or search), and reads the MP card in about ten seconds. They can tap through to the detail page with sources.

## Decisions

- **No ads.** The site is non-commercial, which fits the Parliament of Victoria copyright terms (non-commercial use) and the Vercel Hobby terms. We write facts in our own words and link sources. We don't copy bios word for word.
- **Hosting:** Vercel free plan, Next.js static export. A custom domain is optional and can be added later.
- **Data store:** CSV files in the repo, read when the site is built. No database.
- **Data collection:** Python scripts, run by hand at key points in an election (candidates announced, results in, by-elections). No server or cron.
- **Career extraction:** done in a Claude Code session from the gathered text, not via the API. The Human reviews the CSV.
- **Lower house (Legislative Assembly) only** for v1.
- **Headline measure is a role count, not years** (decided 2026-12-17). Only 12 of 53 sampled pre-parliament jobs had both years, so a years-based politics share can't be computed for most MPs. The card shows "N roles outside · M in politics" with a bar. Years are shown on each job when known.
  - Counted: jobs before parliament. `outside` counts as outside. `staffer`, `party` and `union` count as politics; union sits in one constant, so it can be flipped.
  - Parliament rows are not counted; they give "In parliament since YYYY".
- **Career politician flag:** politics roles make up 70% or more of counted roles. One constant.
- **Job type tags:** `parliament`, `staffer`, `party`, `union`, `outside`. Whether union counts as politics is decided later; the data does not change.
- **Front page uses a list instead of a map.** The map needs boundary files, so it comes later.
- **Card design** as in the product plan: a bar for politics vs outside years, plus three facts.

## Rejected

- Mac Mini self-hosting: uptime, power and security burden for a static site.
- SQLite: no gain over CSV at this size.
- Claude in Chrome as the main scraper: too slow and manual. Kept for sites that block scripts (NSW Parliament).
- LinkedIn: its terms ban scraping.
- Register of interests: large PDFs, deferred.

## Sections

1. [x] **Data files.** `data/vic/districts.csv`, `data/vic/mps.csv`, `data/vic/jobs.csv`, plus a schema note in `data/README.md`.
2. [x] **Fetch scripts.** `scripts/fetch_vic.py` pulls the 88 Assembly MPs, districts, parties, photo URLs and profile links from the Parliament member JSON and VEC 2026 results. It writes `districts.csv` and `mps.csv`.
   - Done: VEC is the source of truth for winners. The Parliament site is mid-update: it had Nick McGowan (Ringwood) under his old upper house region. The script matches by district, then by surname.
   - 13 new MPs have no Parliament photo yet. Re-run the script later to pick them up.
3. [x] **Career text gatherer.** For each MP, saves the parliament bio, Wikipedia plain text and first speech to `data/vic/raw/<mp_id>/`. Raw text is not committed.
   - Done: `scripts/gather_vic.py`. Of 88 MPs, it found a bio for 87 (many are "details coming soon" stubs), Wikipedia for 85 and a first speech for 9.
   - The speeches are few because new MPs haven't spoken yet, and older MPs' speeches sit on the legacy Hansard search system, which is skipped. Re-run after the new parliament sits.
   - Wikipedia is matched only if the article's opening mentions Victoria's parliament or the district. Rate limits (429) are retried.
   - Added `scripts/check_jobs.py`: validates `jobs.csv` and checks that every quote appears word for word in the raw source.
4. [~] **Career extraction.** Claude Code drafts `jobs.csv` rows for about 10 MPs, with a source URL and quote on each. The Human reviews them.
   - Drafted: 66 rows for 11 MPs (4 Liberal, 2 Labor, 2 Greens, 2 Nationals, 1 One Nation). All quotes pass `check_jobs.py`. Awaiting Human review.
   - **Finding:** only 12 of 53 pre-parliament jobs have both a start and an end year. A years-based "politics share" can't be computed for most MPs. The headline measure needs a decision before section 5.
5. [x] **Website.** Next.js static export with these pages: front (headline numbers + MP list), MP detail, district, method, and a client-side search.
   - Done: 182 static pages. Next.js lives at the repo root, so Vercel reads `data/` with no extra settings. Logic is in `lib/careers.ts` (node:test).
   - Design: ballot-paper role strip (filled square = outside politics, hatched = in politics). No party colours anywhere.
   - Code review fixes: "In parliament since" uses the current unbroken stint. Jobs started while an MP aren't counted. The build fails on a bad `jobs.csv` row.
   - Not checked visually: the mobile layout (the browser window wouldn't resize). Check on a phone after deploy.
6. [ ] **Deploy.** Vercel, rebuilt when data changes.

## Data schema (contract)

`districts.csv`: `district_id, name, state, house`

`mps.csv`: `mp_id, name, district_id, party, status, photo_url, profile_url`

`jobs.csv`: `mp_id, title, employer, start_year, end_year, type, source_url, source_quote`

- `mp_id` is the parliament slug, e.g. `martin-cameron`.
- `type` is one of `parliament | staffer | party | union | outside`.
- `end_year` is `present` for a current job. Empty means unknown, because sources often give no dates.
- `wikipedia_url` dropped from `mps.csv`: source URLs live in `raw/<mp_id>/sources.json` and in each `jobs.csv` row.
- `first_elected` dropped from `mps.csv`: the `parliament` row in `jobs.csv` carries it.

## Open follow-ups

- Upper house in a later phase.
- Front page map (needs VEC boundary files).
- Party view and votes (Hansard divisions, rated medium).
