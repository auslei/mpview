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
| `wikipedia_url` | | Filled by the career text gatherer |

Written by `scripts/fetch_vic.py`. Don't edit it by hand; re-run the script.

## `jobs.csv`

One row per job. Edited by hand (after AI drafting) and reviewed.

| Column | Example | Notes |
|---|---|---|
| `mp_id` | `martin-cameron` | Links to `mps.csv` |
| `title` | `Plumber and gasfitter` | In our own words |
| `employer` | | Empty if not known |
| `start_year` | `2005` | Empty if not known |
| `end_year` | `2022` | Empty means the job is current |
| `type` | `outside` | One of `parliament`, `staffer`, `party`, `union`, `outside` |
| `source_url` | | Where the fact comes from |
| `source_quote` | | Short quote that supports it |
