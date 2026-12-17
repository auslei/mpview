from fetch_vic import district_rows, join, parse_parliament_members, parse_vec_winners, slugify

VEC_HTML = """
<span class="htvc-area-title">

        Albert Park District

    </span>
    <span class="results-area__elected">
        <strong class="results-area__elected-order">
            Elected member:
        </strong>
        <span class="results-area__elected-name">
            COOK, Andrew, Liberal
        </span>
    </span>
<span class="htvc-area-title"> Ringwood District </span>
    <span class="results-area__elected">
        <strong class="results-area__elected-order"> Elected member: </strong>
        <span class="results-area__elected-name"> McGOWAN, Nick, Liberal </span>
    </span>
<span class="htvc-area-title"> Footscray District </span>
    <span class="results-area__elected">
        <strong class="results-area__elected-order"> Elected member: </strong>
        <span class="results-area__elected-name"> NEW, Person, Australian Labor Party </span>
    </span>
"""


def hit(slug, name, memberships, photo="/x/1.jpg?width=120"):
    return {"title": name, "url": f"/members/{slug}/", "image": {"src": photo},
            "memberships": [{"title": k, "details": v} for k, v in memberships.items()]}


PARL_JSON = {"result": {"hits": [
    hit("andrew-cook", "Andrew Cook", {"Member for": ["Albert Park"], "House": ["Legislative Assembly"]}),
    # Mislabelled on the Parliament site: shows his old upper house region.
    hit("nicholas-mcgowan", "Nick McGowan",
        {"Member for": ["North-Eastern Metropolitan"], "House": ["Legislative Assembly"]}),
    # Upper house member with no memberships: must be skipped.
    hit("rachel-payne", "Rachel Payne", {}),
    hit("someone-mlc", "Some One", {"Member for": ["Western Victoria"], "House": ["Legislative Council"]}),
]}}


def test_parse_vec_winners():
    w = parse_vec_winners(VEC_HTML)
    assert w["Albert Park"] == {"surname": "COOK", "given": "Andrew", "party": "Liberal"}
    assert w["Ringwood"]["surname"] == "McGOWAN"
    assert w["Footscray"]["party"] == "Australian Labor Party"
    assert len(w) == 3


def test_parse_parliament_members_keeps_assembly_only():
    members = parse_parliament_members(PARL_JSON)
    assert [m["slug"] for m in members] == ["andrew-cook", "nicholas-mcgowan"]
    assert members[0]["photo_url"] == "https://www.parliament.vic.gov.au/x/1.jpg"
    assert members[0]["profile_url"] == "https://www.parliament.vic.gov.au/members/andrew-cook/"


def test_parse_parliament_members_handles_missing_photo():
    data = {"result": {"hits": [{"title": "New Member", "url": "/members/new-member/", "image": None,
                                 "memberships": [{"title": "House", "details": ["Legislative Assembly"]}]}]}}
    assert parse_parliament_members(data)[0]["photo_url"] == ""


def test_join_matches_by_district_then_surname_and_reports_unmatched():
    rows, unmatched = join(parse_vec_winners(VEC_HTML), parse_parliament_members(PARL_JSON))
    by_district = {r["district_id"]: r for r in rows}
    # Matched by district.
    assert by_district["albert-park"]["mp_id"] == "andrew-cook"
    # Matched by surname despite the wrong district on the Parliament site.
    assert by_district["ringwood"]["mp_id"] == "nicholas-mcgowan"
    assert by_district["ringwood"]["name"] == "Nick McGowan"
    # No Parliament profile: falls back to the VEC name, flagged as unmatched.
    assert unmatched == ["Footscray"]
    assert by_district["footscray"]["mp_id"] == "person-new"
    assert by_district["footscray"]["profile_url"] == ""


def test_join_rejects_district_match_with_wrong_surname():
    winners = {"Albert Park": {"surname": "SMITH", "given": "Jo", "party": "Liberal"}}
    rows, unmatched = join(winners, parse_parliament_members(PARL_JSON))
    assert unmatched == ["Albert Park"]
    assert rows[0]["mp_id"] == "jo-smith"


def test_district_rows_and_slugify():
    assert slugify("Narre Warren North") == "narre-warren-north"
    assert district_rows({"Ringwood": {}}) == [
        {"district_id": "ringwood", "name": "Ringwood", "state": "vic", "house": "assembly"}]


def test_join_handles_multi_word_surnames():
    winners = {"Richmond": {"surname": "DE VIETRI", "given": "Gabrielle", "party": "The Greens"}}
    members = parse_parliament_members({"result": {"hits": [
        hit("gabrielle-de-vietri", "Gabrielle de Vietri",
            {"Member for": ["Richmond"], "House": ["Legislative Assembly"]})]}})
    rows, unmatched = join(winners, members)
    assert unmatched == []
    assert rows[0]["mp_id"] == "gabrielle-de-vietri"
