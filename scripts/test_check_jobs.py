import json

from check_jobs import check_row

URL = "https://example.org/bio"


def row(**kw):
    base = {"mp_id": "jo-smith", "title": "Plumber", "employer": "", "start_year": "2005", "end_year": "2018",
            "type": "outside", "source_url": URL, "source_quote": "Jo was a plumber"}
    return {**base, **kw}


def raw(tmp_path, text="Before Parliament,  Jo was a\nplumber for years."):
    d = tmp_path / "jo-smith"
    d.mkdir()
    (d / "sources.json").write_text(json.dumps({"bio": URL}))
    (d / "bio.txt").write_text(text)
    return tmp_path


def test_valid_row_passes_and_quote_matches_across_whitespace(tmp_path):
    assert check_row(row(), {"jo-smith"}, raw(tmp_path)) == []


def test_quote_not_in_source_fails(tmp_path):
    assert check_row(row(source_quote="Jo was a surgeon"), {"jo-smith"}, raw(tmp_path)) == [
        "quote not found in bio.txt"]


def test_source_url_not_in_sources_fails(tmp_path):
    assert check_row(row(source_url="https://other"), {"jo-smith"}, raw(tmp_path)) == [
        "source_url not in sources.json"]


def test_no_raw_text_skips_quote_check(tmp_path):
    assert check_row(row(source_quote="anything"), {"jo-smith"}, tmp_path) == []


def test_field_rules(tmp_path):
    problems = check_row(row(mp_id="nobody", type="hobby", title=" ", start_year="2019", end_year="2010",
                             source_url="", source_quote=""), {"jo-smith"}, tmp_path)
    assert problems == ["unknown mp_id 'nobody'", "bad type 'hobby'", "empty title",
                        "start_year after end_year", "no source_url", "no source_quote"]


def test_bad_year_format_and_empty_years_ok(tmp_path):
    assert check_row(row(start_year="c.2005"), {"jo-smith"}, tmp_path) == ["bad start_year 'c.2005'"]
    assert check_row(row(start_year="", end_year=""), {"jo-smith"}, tmp_path) == []


def test_end_year_present_allowed_only_for_end_year(tmp_path):
    assert check_row(row(end_year="present"), {"jo-smith"}, tmp_path) == []
    assert check_row(row(start_year="present"), {"jo-smith"}, tmp_path) == ["bad start_year 'present'"]
