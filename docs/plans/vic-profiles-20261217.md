From: docs/plans/vic-skeleton-20261217.md (this plan replaces its website design and widens its data)

# Victoria MP profiles: a sourced CV for every MP

## Preamble

**Motivation.** The skeleton answers one question: "career politician or not?" Voters want to know who the person is. That means what they studied, what they did, what they achieved, and what they do in parliament. The skeleton's ballot strip shows a count of boxes. It doesn't help anyone form a view.

**Goal.**
- All 88 Victorian MPs have a profile page that reads like a one-page CV.
- Every line on it links to a source.
- No MP page is empty. If we know little, the page says what we checked and when.

**Usability.**
- A voter finds their MP by name, district or suburb, then scans the CV in under a minute.
- They tap a source to check any line.

## Decisions (agreed 2026-12-17)

- **Measures:** education, career with senior roles, track record, roles in parliament. The career politician flag stays, but as one line of the CV, not the headline.
- **Layout:** the "CV sheet". It has a key facts block up top (education, years outside politics, senior role yes/no, career politician yes/no). Below that come the sections Career, Track record and In parliament.
- **Track record rule:** a claim is shown as fact only if a source outside the party backs it (news, company or government records). Claims from party or campaign material are shown and labelled "In their own words".
- **More sources:**
  - Party candidate pages.
  - News articles.
  - Inaugural speeches, once given in early 2027.
  - LinkedIn stays out.
- **The quote check stays:** every row's `source_quote` must appear word for word in a saved copy of its source page.
- **The ballot strip is removed** from every page.
- **Front page map (decided 2026-12-17):**
  - It's a hex tile map of the 88 electoral districts: one equal hexagon per district, placed roughly where the district sits.
  - Equal tiles mean the 55 or so Melbourne districts stay readable and tappable on a phone.
  - Buttons switch what colours the tiles:
    - years outside politics;
    - highest education;
    - career politician, yes or no.
  - Tapping a tile opens the district page.
  - The searchable list stays below the map, for screen readers and for finding a name.
  - No party colours.
  - This replaces the skeleton's "list instead of map" decision.

## Look and feel (for ordinary voters)

The skeleton looks like a government form: grey, monospace, a strip of boxes. Most visitors are not political junkies. They arrive from a search or a shared link, on a phone, wanting to know "who is this person?" The design should feel like meeting someone, not reading a register.

**Principles**
- **Faces first.** Photos are big and sit at the top of every card and page. People connect with faces before facts. An MP with no photo gets a warm illustrated initial tile, not a grey box.
- **Ask the questions people ask.** Section headings are plain questions:
  - "What did they study?"
  - "What did they do before politics?"
  - "What have they achieved?"
  - "What do they do in parliament?"
- **One fact per line, in everyday words.** Write "Lawyer for 12 years", not "Solicitor (2008–2020)". Years and sources sit in smaller type beside the fact.
- **Find your MP without knowing your district.**
  - The front page opens with one big box: "Type your suburb or postcode".
  - Most people don't know their district's name.
  - The map's districts are a match for VEC's list of suburbs per district.
- **Friendly, not party-coloured.**
  - No red, blue, green or orange as brand colours, because those read as Labor, Liberal, Greens and One Nation.
  - Base: white and a soft warm grey.
  - Brand accent: deep plum (#3d1e4f).
  - Highlight: sunny yellow (#ffc23d).
  - The map's colour scale runs light yellow to deep plum. It's colour-blind safe and labelled in words, not just colour.
- **Readable type.**
  - Headings in Bricolage Grotesque, which is warm and has character.
  - Body in Atkinson Hyperlegible, a font designed for low vision. That fits a site for everyone.
  - Base size 18px.
  - The monospace font is dropped, except for tiny source tags.
- **MP cards feel like a footy card.**
  - Photo on top, name and district, then two plain facts underneath.
  - Victorians know the format.
  - No scores or rankings: we show facts and never rate people.
- **Light motion only.**
  - Map tiles fade in once.
  - Cards lift slightly on hover.
  - Everything respects reduced motion.
- **Trust cues stay visible.**
  - Every fact has a small "source" link.
  - The footer says "Facts only. Every line sourced. Not linked to any party."

**Check before building:**
- Build one static mockup (front page and one MP page) with real data for two MPs.
- Look at it together in the browser on desktop and phone.
- Build the rest of the pages only once the Human likes it.

## Why the data was thin

| Source | Coverage today |
|---|---|
| Parliament profile | Median 20 words. New MPs: "details will be added soon". |
| Wikipedia | 85 of 88 have a page. Median 166 words, 24 detailed, 28 mention education. |
| Inaugural speech | 9 MPs (the rest haven't spoken yet). |

Most MPs are new as of 28 Nov 2026. Party pages and news fill the gap now. Speeches fill it from early 2027.

## Data contract

New and changed files in `data/vic/`:

| File | Columns |
|---|---|
| `jobs.csv` (changed) | add `senior` (`yes` or empty): manager, director, owner, partner or similar |
| `education.csv` (new) | `mp_id, qualification, field, institution, end_year, source_url, source_quote` |
| `track_record.csv` (new) | `mp_id, year, summary, kind, source_url, source_quote`. `kind` is `independent` or `own_words`. `summary` is in our words. |
| `tiles.csv` (new) | `district_id, col, row`: the hex grid position of each district |
| `parliament_roles.csv` (new) | `mp_id, role, start_year, end_year, source_url, source_quote` (minister, shadow, committee, presiding officer) |

Raw sources: `raw/<mp_id>/` gains one file per extra page (`party.txt`, `news-1.txt`, ...), listed in `sources.json` with its URL.

## Sections

1. [x] **Schema and checker.** Done. 13 tests. The new files start with headers only, and `senior` is empty on all existing jobs rows until section 3 fills it.
   - `check_jobs.py` becomes `check_data.py`.
   - It checks all four files with the same rules: known `mp_id`, valid years, a source URL, and a word-for-word quote.
   - It also checks the new `senior`, `kind` and `role` values.
   - Tests cover each rule both ways.
2. [x] **Saving extra sources.** Done. Also fixed: `--force` used to wipe hand-added sources from `sources.json`. It now keeps them. `--text-file` is for pages that only render in a browser.
   - `gather_vic.py add <mp_id> <url>` fetches one page, saves its text to `raw/<mp_id>/` and records the URL.
   - This keeps every quote checkable.
   - Tests use mocked fetches.
3. [ ] **Extraction for all 88 MPs.**
   - Claude Code finds each MP's party page and news, saves them with `add`, and drafts rows for all four files.
   - The work runs in batches by party.
   - `check_data.py` must pass.
   - Human reviews a sample from each batch.
4. [ ] **Website.**
   - First, a mockup of the front page and one MP page, approved by the Human (see Look and feel).
   - MP page becomes the CV sheet, with question headings.
   - Front page opens with the suburb or postcode search, backed by a new `suburbs.csv` (`suburb, postcode, district_id`) from VEC's locality list.
   - List cards show name, party, district, and two key facts (e.g. "Law, Monash · 11 yrs outside politics").
   - Front page: a plain-number summary replaces the strip.
   - The district page uses the same card.
   - The method page explains the track record rule.
5. [ ] **Tile map.**
   - A one-off script takes the centre point of each district from VEC's published boundary data. It snaps each centre to the nearest free hexagon and writes `tiles.csv`.
   - We then tidy the result by hand so neighbours stay next to each other.
   - The front page draws the hexagons as plain SVG at build time. No map library is needed.
   - A small client script switches the measure.
   - Each tile is a link with the district name as its label.
   - Tests check:
     - all 88 districts are placed exactly once;
     - no two districts share a cell;
     - the colour bands are correct.
6. [ ] **Deploy.** Same as the skeleton's section 6: Vercel, imported by the Human.

## Open items

- Parliament roles: the new ministry and shadow ministry are being announced in December 2026. Fill these in after they're published.
- Party sites vary. The Liberal site renders in the browser, so some pages may need Claude in Chrome to read.
