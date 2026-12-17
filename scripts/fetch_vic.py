"""Fetch Victorian Legislative Assembly MPs and write data/vic/districts.csv and mps.csv.

Sources:
- VEC 2026 district results: who won each district (source of truth).
- Parliament of Victoria member search JSON: profile link and photo.

Run: python3 scripts/fetch_vic.py
"""

import csv
import html
import json
import re
import sys
import urllib.request
from pathlib import Path

VEC_URL = "https://www.vec.vic.gov.au/results/2026-results/district-election-page"
PARL_BASE = "https://www.parliament.vic.gov.au"
PARL_MEMBERS_URL = PARL_BASE + "/api/search/members?member-house=10&member-status=current&page=1&pageSize=200"
USER_AGENT = "Mozilla/5.0 (compatible; MPView data fetch)"
OUT_DIR = Path(__file__).resolve().parent.parent / "data" / "vic"

MPS_FIELDS = ["mp_id", "name", "district_id", "party", "status", "photo_url", "profile_url", "wikipedia_url"]
DISTRICT_FIELDS = ["district_id", "name", "state", "house"]

_VEC_WINNER = re.compile(
    r'<span class="htvc-area-title">\s*(.*?)\s*</span>\s*'
    r'<span class="results-area__elected">.*?'
    r'<span class="results-area__elected-name">\s*(.*?)\s*</span>',
    re.S,
)


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def parse_vec_winners(page):
    """Return {district name: {"surname", "given", "party"}} from the VEC district results page."""
    winners = {}
    for district, name in _VEC_WINNER.findall(page):
        district = html.unescape(district).removesuffix(" District").strip()
        surname, given, party = [p.strip() for p in html.unescape(name).split(",", 2)]
        winners[district] = {"surname": surname, "given": given, "party": party}
    return winners


def parse_parliament_members(data):
    """Return Legislative Assembly members from the Parliament member search JSON."""
    members = []
    for hit in data["result"]["hits"]:
        info = {m["title"]: m["details"] for m in hit.get("memberships", [])}
        if info.get("House") != ["Legislative Assembly"]:
            continue
        photo = (hit.get("image") or {}).get("src") or ""
        members.append({
            "slug": hit["url"].strip("/").split("/")[-1],
            "name": hit["title"],
            "district": (info.get("Member for") or [""])[0],
            "photo_url": PARL_BASE + photo.split("?")[0] if photo else "",
            "profile_url": PARL_BASE + hit["url"],
        })
    return members


def _has_surname(name, surname):
    return name.lower().endswith(" " + surname.lower())


def join(winners, members):
    """Match each VEC winner to a Parliament member by district, then by surname.

    Returns (mps rows, list of districts with no Parliament match).
    """
    by_district = {m["district"]: m for m in members}
    rows, unmatched = [], []
    for district, w in sorted(winners.items()):
        m = by_district.get(district)
        if not m or not _has_surname(m["name"], w["surname"]):
            same_surname = [x for x in members if _has_surname(x["name"], w["surname"])]
            m = same_surname[0] if len(same_surname) == 1 else None
        if m is None:
            unmatched.append(district)
            m = {"slug": slugify(f"{w['given']} {w['surname']}"),
                 "name": f"{w['given']} {w['surname'].title()}", "photo_url": "", "profile_url": ""}
        rows.append({
            "mp_id": m["slug"],
            "name": m["name"],
            "district_id": slugify(district),
            "party": w["party"],
            "status": "current",
            "photo_url": m["photo_url"],
            "profile_url": m["profile_url"],
            "wikipedia_url": "",
        })
    return rows, unmatched


def district_rows(winners):
    return [{"district_id": slugify(d), "name": d, "state": "vic", "house": "assembly"} for d in sorted(winners)]


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read().decode("utf-8")


def main():
    winners = parse_vec_winners(fetch(VEC_URL))
    members = parse_parliament_members(json.loads(fetch(PARL_MEMBERS_URL)))
    if len(winners) != 88:
        sys.exit(f"Expected 88 districts from VEC, got {len(winners)}. Page layout may have changed.")
    rows, unmatched = join(winners, members)
    write_csv(OUT_DIR / "districts.csv", DISTRICT_FIELDS, district_rows(winners))
    write_csv(OUT_DIR / "mps.csv", MPS_FIELDS, rows)
    print(f"Wrote {len(rows)} MPs and {len(winners)} districts to {OUT_DIR}")
    if unmatched:
        print(f"No Parliament profile found for: {', '.join(unmatched)}")


if __name__ == "__main__":
    main()
