import json

from check_data import SPECS, check_file, check_row

URL = "https://example.org/bio"
JOBS, EDU, TRACK, ROLES = (SPECS[n] for n in ("jobs.csv", "education.csv", "track_record.csv", "parliament_roles.csv"))
IDS = {"jo-smith"}


def job(**kw):
    base = {"mp_id": "jo-smith", "title": "Plumber", "employer": "", "start_year": "2005", "end_year": "2018",
            "type": "outside", "senior": "", "source_url": URL, "source_quote": "Jo was a plumber"}
    return {**base, **kw}


def raw(tmp_path, text="Before Parliament,  Jo was a\nplumber for years."):
    d = tmp_path / "jo-smith"
    d.mkdir()
    (d / "sources.json").write_text(json.dumps({"bio": URL}))
    (d / "bio.txt").write_text(text)
    return tmp_path


def test_valid_row_passes_and_quote_matches_across_whitespace(tmp_path):
    assert check_row(job(), JOBS, IDS, raw(tmp_path)) == []


def test_quote_not_in_source_fails(tmp_path):
    assert check_row(job(source_quote="Jo was a surgeon"), JOBS, IDS, raw(tmp_path)) == ["quote not found in bio.txt"]


def test_source_url_not_in_sources_fails(tmp_path):
    assert check_row(job(source_url="https://other"), JOBS, IDS, raw(tmp_path)) == ["source_url not in sources.json"]


def test_no_raw_text_skips_quote_check(tmp_path):
    assert check_row(job(source_quote="anything"), JOBS, IDS, tmp_path) == []


def test_job_field_rules(tmp_path):
    problems = check_row(job(mp_id="nobody", type="hobby", senior="maybe", title=" ", start_year="2019",
                             end_year="2010", source_url="", source_quote=""), JOBS, IDS, tmp_path)
    assert problems == ["unknown mp_id 'nobody'", "bad type 'hobby'", "bad senior 'maybe'", "empty title",
                        "start_year after end_year", "no source_url", "no source_quote"]


def test_senior_yes_or_empty_ok(tmp_path):
    assert check_row(job(senior="yes"), JOBS, IDS, tmp_path) == []
    assert check_row(job(senior=""), JOBS, IDS, tmp_path) == []


def test_bad_year_format_and_empty_years_ok(tmp_path):
    assert check_row(job(start_year="c.2005"), JOBS, IDS, tmp_path) == ["bad start_year 'c.2005'"]
    assert check_row(job(start_year="", end_year=""), JOBS, IDS, tmp_path) == []


def test_present_allowed_only_in_end_columns(tmp_path):
    assert check_row(job(end_year="present"), JOBS, IDS, tmp_path) == []
    assert check_row(job(start_year="present"), JOBS, IDS, tmp_path) == ["bad start_year 'present'"]
    track = {"mp_id": "jo-smith", "year": "present", "summary": "x", "kind": "independent",
             "source_url": URL, "source_quote": "q"}
    assert check_row(track, TRACK, IDS, tmp_path) == ["bad year 'present'"]


def test_education_rules(tmp_path):
    ok = {"mp_id": "jo-smith", "qualification": "Bachelor of Laws", "field": "Law", "institution": "Monash",
          "end_year": "", "source_url": URL, "source_quote": "q"}
    assert check_row(ok, EDU, IDS, tmp_path) == []
    assert check_row({**ok, "qualification": "", "end_year": "1890"}, EDU, IDS, tmp_path) == [
        "empty qualification", "bad end_year '1890'"]


def test_track_record_kind(tmp_path):
    row = {"mp_id": "jo-smith", "year": "2015", "summary": "Led a bridge upgrade", "kind": "own_words",
           "source_url": URL, "source_quote": "q"}
    assert check_row(row, TRACK, IDS, tmp_path) == []
    assert check_row({**row, "kind": "claim"}, TRACK, IDS, tmp_path) == ["bad kind 'claim'"]


def test_parliament_role_rules(tmp_path):
    row = {"mp_id": "jo-smith", "role": "Shadow Treasurer", "start_year": "2024", "end_year": "present",
           "source_url": URL, "source_quote": "q"}
    assert check_row(row, ROLES, IDS, tmp_path) == []
    assert check_row({**row, "role": ""}, ROLES, IDS, tmp_path) == ["empty role"]


def test_check_file_reports_line_numbers(tmp_path):
    path = tmp_path / "education.csv"
    path.write_text("mp_id,qualification,field,institution,end_year,source_url,source_quote\n"
                    f"jo-smith,BA,Arts,Monash,2001,{URL},q\n"
                    f"nobody,BA,Arts,Monash,2001,{URL},q\n")
    assert check_file(path, EDU, IDS, tmp_path) == ["education.csv line 3 (nobody): unknown mp_id 'nobody'"]


def test_check_file_missing_file_or_columns(tmp_path):
    assert check_file(tmp_path / "education.csv", EDU, IDS, tmp_path) == ["education.csv: file missing"]
    path = tmp_path / "education.csv"
    path.write_text("mp_id,qualification\n")
    assert check_file(path, EDU, IDS, tmp_path) == [
        "education.csv: missing columns ['end_year', 'source_quote', 'source_url']"]
