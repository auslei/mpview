"""Check the hand-drafted data files in data/vic/ before review or commit.

Checks jobs.csv, education.csv, track_record.csv and parliament_roles.csv.
Every row: mp_id exists, required text is there, allowed values are used, years make
sense, a source URL and quote are given, and (when the raw text is on disk) the quote
appears word for word in the saved source page.

Run: python3 scripts/check_data.py     (exit code 1 if any problem)
"""

import csv
import json
import re
import sys
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "vic"

# Per file: required text columns, columns with a fixed set of values, year columns.
# A start/end pair must be in order; only end columns may say "present".
SPECS = {
    "jobs.csv": {
        "required": ["title"],
        "allowed": {"type": {"parliament", "staffer", "party", "union", "outside"}, "senior": {"yes", ""}},
        "years": ["start_year", "end_year"],
    },
    "education.csv": {
        "required": ["qualification"],
        "allowed": {},
        "years": ["end_year"],
    },
    "track_record.csv": {
        "required": ["summary"],
        "allowed": {"kind": {"independent", "own_words"}},
        "years": ["year"],
    },
    "parliament_roles.csv": {
        "required": ["role"],
        "allowed": {},
        "years": ["start_year", "end_year"],
    },
}


def _norm(text):
    return re.sub(r"\s+", " ", text).strip()


def _check_years(row, cols):
    problems, years = [], {}
    for col in cols:
        value = row[col].strip()
        if value == "present" and col.startswith("end"):
            continue
        if value and not re.fullmatch(r"(19|20)\d\d", value):
            problems.append(f"bad {col} {value!r}")
        elif value:
            years[col] = int(value)
    if "start_year" in years and "end_year" in years and years["start_year"] > years["end_year"]:
        problems.append("start_year after end_year")
    return problems


def _check_quote(row, raw_dir):
    sources_file = raw_dir / row["mp_id"] / "sources.json"
    if not sources_file.exists() or not row["source_quote"].strip():
        return []
    sources = json.loads(sources_file.read_text(encoding="utf-8"))
    kind = next((k for k, url in sources.items() if url == row["source_url"]), None)
    if kind is None:
        return ["source_url not in sources.json"]
    text = (raw_dir / row["mp_id"] / f"{kind}.txt").read_text(encoding="utf-8")
    if _norm(row["source_quote"]) not in _norm(text):
        return [f"quote not found in {kind}.txt"]
    return []


def check_row(row, spec, mp_ids, raw_dir):
    """Return a list of problems with one row (empty if fine)."""
    problems = []
    if row["mp_id"] not in mp_ids:
        problems.append(f"unknown mp_id {row['mp_id']!r}")
    for col, allowed in spec["allowed"].items():
        if row[col].strip() not in allowed:
            problems.append(f"bad {col} {row[col]!r}")
    for col in spec["required"]:
        if not row[col].strip():
            problems.append(f"empty {col}")
    problems += _check_years(row, spec["years"])
    if not row["source_url"].strip():
        problems.append("no source_url")
    if not row["source_quote"].strip():
        problems.append("no source_quote")
    return problems + _check_quote(row, raw_dir)


def check_file(path, spec, mp_ids, raw_dir):
    """Return 'file line N (mp_id): problem' strings for one CSV. A missing file is a problem."""
    if not path.exists():
        return [f"{path.name}: file missing"]
    with open(path, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        needed = {"mp_id", "source_url", "source_quote", *spec["required"], *spec["allowed"], *spec["years"]}
        if missing := needed - set(reader.fieldnames or []):
            return [f"{path.name}: missing columns {sorted(missing)}"]
        return [f"{path.name} line {line} ({row['mp_id']}): {p}"
                for line, row in enumerate(reader, start=2)
                for p in check_row(row, spec, mp_ids, raw_dir)]


def main():
    with open(DATA_DIR / "mps.csv", encoding="utf-8") as f:
        mp_ids = {r["mp_id"] for r in csv.DictReader(f)}
    problems = [p for name, spec in SPECS.items()
                for p in check_file(DATA_DIR / name, spec, mp_ids, DATA_DIR / "raw")]
    for p in problems:
        print(p)
    print(f"Checked {len(SPECS)} files: {len(problems)} problem(s).")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
