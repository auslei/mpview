# MPView

See who you actually elected.

MPView shows how much real-world experience state MPs and candidates bring before parliament. Public facts only, and every fact has a source.

- **Phase 1:** Victoria
- **Phase 2:** New South Wales

## What it shows

Each MP gets one card you can read in ten seconds:

- A photo.
- One bar: years in politics vs years outside.
- Three plain facts, each with a source.

The headline number is **politics share**: years in politics ÷ total working years. "Politics" means parliament, staffer, adviser or party job. MPs are compared with the parliament median. They are never scored.

Other measures include years outside politics, senior roles held outside, track record, education, roles in parliament, attendance, register of interests, and their own campaign words.

## Data sources

Public sources only:

- Victorian Electoral Commission
- Parliament of Victoria
- MP and party sites, LinkedIn (cross-checked)
- News and company reports
- NSW Electoral Commission and NSW Parliament (phase 2)

Where nothing public exists, the site says "not found". It never shows a blank.

## Planned stack

| Part | Choice |
|------|--------|
| Web | Next.js, mobile first |
| Database | SQLite (small, mostly read-only) |
| Data work | Python scripts; AI helps sort bills and summarise promises, a person checks |
| Hosting | To decide |

## Status

Planning. No code yet.

The full plan, including pages, measures, first steps and open questions, is in [docs/plans/mpview-plan-20261217.md](docs/plans/mpview-plan-20261217.md).
