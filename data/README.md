# Data

One folder per state. The site reads these CSV files at build time.

## `districts.csv`

| Column | Example | Notes |
|---|---|---|
| `district_id` | `ringwood` | Slug of the name |
| `name` | `Ringwood` | |
| `state` | `vic` | |
| `house` | `assembly` | Lower house only for now |

## `mps.csv`

| Column | Example | Notes |
|---|---|---|
| `mp_id` | `nicholas-mcgowan` | Parliament profile slug |
| `name` | `Nick McGowan` | |
| `district_id` | `ringwood` | Links to `districts.csv` |
| `party` | `Liberal` | As named by the electoral commission |
| `status` | `current` | |
| `photo_url` | | Parliament photo. Empty for new MPs until Parliament adds one. |
| `profile_url` | | Parliament profile page |

Written by `scripts/fetch_vic.py`. Don't edit it by hand; re-run the script.

## `raw/<mp_id>/` (not committed)

Written by `scripts/gather_vic.py`: `bio.txt`, `speech.txt` (inaugural speech), `wikipedia.txt`, and `sources.json` with the URL of each.

Extra pages are saved with `gather_vic.py add <mp_id> <party|news|other> <url>`. They appear as `party.txt`, `news.txt`, `news-2.txt` and so on. Use `--text-file` for pages that only render in a browser.

Used to draft the hand-made files below. `scripts/check_data.py` checks that every `source_quote` appears word for word in the saved page for its `source_url`.

## `jobs.csv`

One row per job. Edited by hand (after AI drafting) and reviewed.

| Column | Example | Notes |
|---|---|---|
| `mp_id` | `martin-cameron` | Links to `mps.csv` |
| `title` | `Plumber and gasfitter` | In our own words |
| `employer` | | Empty if not known |
| `start_year` | `2005` | Empty if not known |
| `end_year` | `2022` | `present` if the job is current. Empty means unknown. |
| `type` | `outside` | One of `parliament`, `staffer`, `party`, `union`, `outside` |
| `senior` | `yes` | `yes` for manager, director, owner, partner or similar. Otherwise empty. |
| `source_url` | | Where the fact comes from |
| `source_quote` | | Short quote that supports it |

The three files below are also hand-drafted and reviewed. Each has `source_url` and `source_quote` columns, the same as `jobs.csv`.

## `education.csv`

| Column | Example | Notes |
|---|---|---|
| `mp_id` | `jess-wilson` | |
| `qualification` | `Bachelor of Laws` | As named by the source |
| `field` | `Law` | Empty if not known |
| `institution` | `Monash University` | Empty if not known |
| `end_year` | `2010` | Year finished. Empty if not known. |

## `track_record.csv`

| Column | Example | Notes |
|---|---|---|
| `mp_id` | | |
| `year` | `2015` | Empty if not known |
| `summary` | `Led a $40m bridge upgrade` | In our own words |
| `kind` | `independent` | `independent` = backed by news, company or government records. `own_words` = from party or campaign material, shown with that label. |

## `parliament_roles.csv`

| Column | Example | Notes |
|---|---|---|
| `mp_id` | | |
| `role` | `Shadow Treasurer` | Minister, shadow, committee or presiding officer |
| `start_year` | `2024` | |
| `end_year` | `present` | `present` if current. Empty means unknown. |
