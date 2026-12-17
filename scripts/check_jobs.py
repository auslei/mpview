"""Check data/vic/jobs.csv before review or commit.

Checks every row: mp_id exists, type is valid, years make sense, a source URL is given,
and (when the raw text is on disk) the quote appears word for word in the source file.

Run: python3 scripts/check_jobs.py     (exit code 1 if any problem)
"""

import csv
import json
import re
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "vic"
TYPES = {"parliament", "staffer", "party", "union", "outside"}


def _norm(text):
    return re.sub(r"\s+", " ", text).strip()


def check_row(row, mp_ids, raw_dir):
    """Return a list of problems with one jobs.csv row (empty if fine)."""
    problems = []
    if row["mp_id"] not in mp_ids:
        problems.append(f"unknown mp_id {row['mp_id']!r}")
    if row["type"] not in TYPES:
        problems.append(f"bad type {row['type']!r}")
    if not row["title"].strip():
        problems.append("empty title")
    years = {}
    for col in ("start_year", "end_year"):
        value = row[col].strip()
        if col == "end_year" and value == "present":
            continue
        if value and not re.fullmatch(r"(19|20)\d\d", value):
            problems.append(f"bad {col} {value!r}")
        elif value:
            years[col] = int(value)
    if len(years) == 2 and years["start_year"] > years["end_year"]:
        problems.append("start_year after end_year")
    if not row["source_url"].strip():
        problems.append("no source_url")
    if not row["source_quote"].strip():
        problems.append("no source_quote")

    sources_file = raw_dir / row["mp_id"] / "sources.json"
    if sources_file.exists() and row["source_quote"].strip():
        sources = json.loads(sources_file.read_text(encoding="utf-8"))
        kind = next((k for k, url in sources.items() if url == row["source_url"]), None)
        if kind is None:
            problems.append("source_url not in sources.json")
        elif _norm(row["source_quote"]) not in _norm((raw_dir / row["mp_id"] / f"{kind}.txt").read_text(encoding="utf-8")):
            problems.append(f"quote not found in {kind}.txt")
    return problems


def main():
    with open(DATA_DIR / "mps.csv", encoding="utf-8") as f:
        mp_ids = {r["mp_id"] for r in csv.DictReader(f)}
    with open(DATA_DIR / "jobs.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    bad = 0
    for line, row in enumerate(rows, start=2):
        for problem in check_row(row, mp_ids, DATA_DIR / "raw"):
            print(f"jobs.csv line {line} ({row['mp_id']}): {problem}")
            bad += 1
    print(f"Checked {len(rows)} rows: {bad} problem(s).")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
