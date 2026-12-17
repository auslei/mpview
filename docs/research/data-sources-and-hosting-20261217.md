From: docs/plans/mpview-plan-20261217.md (tech stack and data questions)

# Data sources, hosting and ads: discovery

Checked live on 2026-12-17. "Unverified" means the check could not confirm it.

## Verdict

- **Structured data is easy.** Includes who won, district, party, candidates, results and divisions (votes).
- **Career history before politics is the hard part.** No source gives job, employer and years in a structured way.
- **Legal flag:** Parliament of Victoria content is licensed for non-commercial use only. A site with ads needs written permission, or should use only facts and links.

## Victoria

| Source | What | Format | Difficulty |
|---|---|---|---|
| VEC 2026 results | Elected member and party per district | Server-rendered HTML | Easy |
| VEC downloads | Candidate list (name, party) | Legacy `.xls` (needs `xlrd`) | Easy |
| VEC results by voting centre | Primary votes, preferences | Report-style `.xls`, no clean header | Medium |
| Parliament member list | Name, slug, electorate, house, party, role, photo | Undocumented JSON: `/api/search/members?member-house=10&member-status=current&page=1&pageSize=100` (house 20 = Council) | Easy |
| Parliament member pages | Positions, committees, short bio, inaugural speech link | Server-rendered HTML `/members/<slug>/` | Easy to fetch, sparse |
| Hansard divisions | Ayes/Noes **with names** | HTML text, parse per division | Medium |
| Bills | List of bills | HTML at legislation.vic.gov.au (robots blocks its pdf/xls/csv files) | Easy to medium |
| Register of interests | Shares, property, directorships | Large mixed-layout PDFs | Hard |

Notes:
- VEC robots.txt allows results and downloads. No CSV, JSON or API.
- Parliament robots.txt has no limits. No official API (`api.parliament.vic.gov.au` returns a 404).
- **Copyright:** https://www.parliament.vic.gov.au/copyright allows personal, non-commercial, research or study use. Anything else needs permission from the Presiding Officers (info@parliament.vic.gov.au).
- The Assembly query returned 94 members, not 88. The Council query returned only 21; the 2026 Council is not listed yet. Unverified why.

### Career history coverage (the core metric)

| Source | Structure | Coverage |
|---|---|---|
| Parliament bio | One sentence, rarely has years | 21 of 94 current Assembly pages. New 2026 members have stub pages. |
| Wikipedia (MediaWiki API, plain text) | Prose, sometimes employers + years (e.g. Pesutto, Sandell) | Mostly long-serving or prominent MPs |
| Inaugural speech (Hansard HTML) | MPs often describe their background | Likely best extra source for new MPs. Untested. |
| Party candidate pages | Vague prose | Patchy |
| LinkedIn | Structured | **Off-limits**: its terms ban scraping |

## New South Wales

- **Election day: 13 March 2027**, moved from 27 March to avoid Easter.
- Nominations open on 15 Feb 2027 and close on 24 Feb 2027. **The candidate list is published on 25 Feb 2027, 10am.**
- NSWEC main site: server-rendered and easy. Its robots.txt allows generic agents and blocks AI-training bots.
- NSWEC candidate register: a JS-heavy Salesforce app, rated hard (needs a headless browser).
- **NSW Parliament site is behind a Cloudflare bot challenge**: every page returned 403, even to curl with a browser user-agent. It needs a real browser (Playwright or Claude in Chrome).
- NSW bios: free text, depth varies (seen only via search snippets).
- Candidates: there's no structured source. Info is scattered across party pages, press releases and news.

## Hosting, domain, ads

| Topic | Finding |
|---|---|
| Vercel Hobby | "personal or non-commercial use" only. Ads are most likely commercial. Pro costs US$20/month. |
| Cloudflare static assets | Free and unlimited requests to static assets. Free-plan commercial-use wording unverified. |
| GitHub Pages | "not intended … to run your online business". Ads are a grey area. |
| AdSense | Needs a domain you control. `*.vercel.app` was reportedly rejected (secondhand). Content must be original, and you must be 18 or older. Political sites are allowed; false election claims are banned. Needs an `ads.txt` file. |
| `.au` domain | Needs Australian presence (citizen or permanent resident is enough). About A$11–25 a year. Cloudflare Registrar doesn't sell `.au`. |
| `.com.au` | Must be a commercial entity. ABN rule unverified. |
| Election law (Vic) | "Electoral matter" = likely to influence votes; websites count. Authorisation is required for paid ads and for party or candidate material. A neutral site probably doesn't need it, but an "Authorised by" line is cheap insurance. NSW text unverified. Not legal advice. |

## Could not verify

- VEC terms of use.
- NSW Parliament pages, API and divisions (blocked).
- NSWEC register fields.
- Cloudflare commercial-use wording.
- The `.com.au` ABN rule.
- NSW authorisation rules.
