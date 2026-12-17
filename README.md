# MPView

See who you actually elected.

MPView shows how much real-world experience state MPs and candidates bring before parliament. Public facts only, and every fact has a source.

- **Phase 1:** Victoria
- **Phase 2:** New South Wales

## What it shows

Each MP gets a page you can read in ten seconds:

- A strip of ballot squares, one per job before parliament. Filled squares are jobs outside politics; hatched squares are jobs in politics (political staff, party and union jobs).
- How long they've been in parliament.
- Every job, with its years when known and the exact words from the source it's based on.

We count jobs, not years, because most public sources say what someone did but not when. An MP is labelled a career politician when 70% or more of their jobs were in politics.

## Data sources

Public sources only:

- Victorian Electoral Commission: who won each district
- Parliament of Victoria: member profiles and inaugural speeches
- Wikipedia: only when the article clearly matches the MP
- NSW Electoral Commission and NSW Parliament (phase 2)

LinkedIn is not used: its terms ban scraping.

Where nothing public exists, the site says "not found". It never shows a blank.

## Stack

| Part | Choice |
|---|---|
| Web | Next.js static export, hosted on Vercel |
| Data | CSV files in `data/`, read at build time |
| Data collection | Python scripts (standard library only), run by hand around each election |
| Career drafting | Drafted by Claude from the collected text, checked by a person |

## Running it

Needs Node 22+ and Python 3.12+.

```sh
npm install
npm run dev          # site at http://localhost:3000
npm run build        # static site in out/
npm test             # site logic tests
```

Refresh the data:

```sh
python3 scripts/fetch_vic.py    # MPs and districts -> data/vic/mps.csv, districts.csv
python3 scripts/gather_vic.py   # bios, speeches, Wikipedia -> data/vic/raw/ (not committed)
python3 scripts/gather_vic.py add <mp_id> party <url>   # save one extra source page
python3 scripts/check_data.py   # validate the hand-drafted CSVs against the raw text
uv run --no-project --with pytest pytest scripts   # script tests
```

Column definitions are in [data/README.md](data/README.md).

## Status

Victoria: all 88 lower house MPs listed; careers collected for 11 so far. NSW comes next, before its election on 13 March 2027.

Plans and research are in [docs/](docs/).
