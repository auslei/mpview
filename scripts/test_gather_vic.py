import urllib.error
from unittest import mock

import gather_vic
from gather_vic import candidate_titles, is_this_mp, parse_bio, parse_speech, parse_speech_url

PROFILE = """
<h2 class="font-serif text-true-blue font-h3">Meet Martin</h2>
<p>
<div class="wysiwyg" name="wysiwyg" id="wysiwyg">
<p>Prior to entering Parliament, Martin was a plumber and gasfitter.  &nbsp; </p><p>Second para&rsquo;s text.</p>
</div>
<a class="block" href="https://new.parliament.vic.gov.au/parliamentary-activity/hansard/hansard-details/HANSARD-1-2#wrapper5 " target="_blank"><div>
<h3 class="order-3 text-xl mb-5">
    Inaugural speech
</h3></div></a>
"""

PROFILE_NEW_MEMBER = """
<h2>Contact</h2><p>elected at the 2026 election. Their details will be added soon.</p>
<a href="/other">Committees</a>
"""

HANSARD = """
<span class="HpsBy"><a href="/members/1" data-js-hook="speaker-name" data-speaker-name="Jo SMITH">Jo SMITH (Bass):</a></span> Earlier speech.
<span class="HpsBy"><a href="/members/1792" data-js-hook="speaker-name" data-speaker-name="Martin CAMERON">Martin CAMERON (Morwell) (18:51):</a></span>
<p>As a plumber and small business owner I am used to working long and hard.</p>
<p>Thank you.</p>
<span class="HpsBy"><a href="/members/96" data-js-hook="speaker-name" data-speaker-name="Anthony CARBINES">Anthony CARBINES:</a></span> Next.
"""


def test_parse_bio():
    assert parse_bio(PROFILE) == "Prior to entering Parliament, Martin was a plumber and gasfitter.\nSecond para’s text."


def test_parse_bio_missing_returns_empty():
    assert parse_bio(PROFILE_NEW_MEMBER) == ""


def test_parse_speech_url_strips_fragment_and_new_subdomain():
    assert parse_speech_url(PROFILE) == (
        "https://www.parliament.vic.gov.au/parliamentary-activity/hansard/hansard-details/HANSARD-1-2")


def test_parse_speech_url_missing_returns_empty():
    assert parse_speech_url(PROFILE_NEW_MEMBER) == ""


def test_parse_speech_cuts_one_speaker():
    text = parse_speech(HANSARD, "Martin Cameron")
    assert text.startswith("Martin CAMERON (Morwell)")
    assert "small business owner" in text and text.endswith("Thank you.")
    assert "Next." not in text and "Earlier speech" not in text


def test_parse_speech_multi_word_surname_and_no_match():
    page = '<a data-speaker-name="Gabrielle DE VIETRI">x</a> Words. <a data-speaker-name="Other ONE">y</a>'
    assert "Words." in parse_speech(page, "Gabrielle de Vietri")
    assert parse_speech(HANSARD, "Nobody Here") == ""


def test_parse_speech_ambiguous_surname_returns_empty():
    page = '<a data-speaker-name="Jo SMITH">a</a> A. <a data-speaker-name="Sam SMITH">b</a> B.'
    assert parse_speech(page, "Jo Smith") == ""


def test_parse_speech_url_skips_legacy_hansard_search():
    page = '<a href="http://hansard.parliament.vic.gov.au/search/?LDMS=Y&amp;x=1"><h3>Inaugural speech</h3></a>'
    assert parse_speech_url(page) == ""


def test_candidate_titles_filters_by_surname_and_skips_list_pages():
    results = [{"title": "Nick McGowan"}, {"title": "Electoral district of Ringwood (Victoria)"},
               {"title": "Members of the Victorian Legislative Assembly, 2026\u20132030"}, {"title": "Ringwood"}]
    assert candidate_titles(results, "Nick McGowan") == ["Nick McGowan"]


def test_is_this_mp_accepts_victorian_context_and_rejects_others():
    assert is_this_mp("Nick McGowan is an Australian politician, member of the Victorian Legislative Council.", "Ringwood")
    assert is_this_mp("Martin Cameron ... elected member for Morwell in 2022.", "Morwell")
    assert not is_this_mp("Martin Cameron is a Scottish footballer.", "Morwell")


def _resp(body):
    r = mock.MagicMock()
    r.__enter__.return_value.read.return_value = body.encode()
    return r


def _http_error(code):
    return urllib.error.HTTPError("u", code, "x", {"Retry-After": "0"}, None)


def test_fetch_retries_on_429_then_succeeds():
    with mock.patch("urllib.request.urlopen", side_effect=[_http_error(429), _resp("ok")]), \
         mock.patch("time.sleep"):
        assert gather_vic.fetch("http://x") == "ok"


def test_fetch_raises_other_errors_and_gives_up_after_retries():
    with mock.patch("urllib.request.urlopen", side_effect=_http_error(404)), mock.patch("time.sleep"):
        try:
            gather_vic.fetch("http://x")
            assert False, "expected HTTPError"
        except urllib.error.HTTPError as e:
            assert e.code == 404
    with mock.patch("urllib.request.urlopen", side_effect=[_http_error(429)] * 3), mock.patch("time.sleep"):
        try:
            gather_vic.fetch("http://x", retries=2)
            assert False, "expected HTTPError"
        except urllib.error.HTTPError as e:
            assert e.code == 429
