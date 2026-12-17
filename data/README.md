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

Written by `scripts/gather_vic.py`: `bio.txt`, `speech.txt` (inaugural speech), `wikipedia.txt`, and `sources.json` with the URL of each. Used to draft `jobs.csv`.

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
| `source_url` | | Where the fact comes from |
| `source_quote` | | Short quote that supports it |
