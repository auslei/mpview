"""Gather career source text for each Victorian MP into data/vic/raw/<mp_id>/.

For each MP in data/vic/mps.csv, saves (when found):
- bio.txt      the "Meet <name>" section of the Parliament profile
- speech.txt   the MP's inaugural speech, cut from the Hansard day page
- wikipedia.txt plain-text Wikipedia article
- sources.json the URL of each of the above

Raw text is not committed (see .gitignore). Skips MPs that already have sources.json;
pass --force to refetch (sources saved with `add` are kept).

Run: python3 scripts/gather_vic.py [--force] [mp_id ...]

Save one extra source (party page, news article) for an MP:
     python3 scripts/gather_vic.py add <mp_id> <party|news|other> <url> [--text-file FILE]
--text-file uses text you saved yourself (e.g. from a page that only renders in a browser)
instead of fetching the URL. The saved file's name is the kind, numbered if needed
(news.txt, news-2.txt, news-3.txt ...), and its URL is added to sources.json.
"""

import csv
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

PARL_BASE = "https://www.parliament.vic.gov.au"
WIKI_API = "https://en.wikipedia.org/w/api.php"
USER_AGENT = "Mozilla/5.0 (compatible; MPView data fetch)"
DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "vic"
DELAY_SECONDS = 1.0


def html_to_text(fragment):
    text = re.sub(r"<(script|style)\b.*?</\1>", " ", fragment, flags=re.S)
    text = re.sub(r"</p>|<br\s*/?>", "\n", text)
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    lines = (re.sub(r"[ \t ]+", " ", line).strip() for line in text.split("\n"))
    return "\n".join(line for line in lines if line)


def parse_bio(page):
    """Return the "Meet <name>" text from a Parliament profile page, or ""."""
    m = re.search(r'<h2[^>]*>\s*Meet [^<]*</h2>.*?<div class="wysiwyg"[^>]*>(.*?)</div>', page, re.S)
    return html_to_text(m.group(1)) if m else ""


def parse_speech_url(page):
    """Return the Hansard URL linked from the profile's inaugural speech card, or ""."""
    m = re.search(r'<a [^>]*href="([^"]+)"[^>]*>(?:(?!</a>).)*?Inaugural speech', page, re.S)
    if not m:
        return ""
    url = m.group(1).strip().split("#")[0]
    # Older MPs link to the legacy Hansard search system, which we don't parse.
    if "/hansard/hansard-details/" not in url:
        return ""
    return url.replace("https://new.parliament.vic.gov.au", PARL_BASE)


def parse_speech(page, name):
    """Cut one MP's speech out of a Hansard day page, matched on surname. Returns "" if not
    found or if more than one speaker matches."""
    surname = name.split()[-1].lower()
    speakers = list(re.finditer(r'data-speaker-name="([^"]+)"', page))
    hits = [i for i, s in enumerate(speakers) if html.unescape(s.group(1)).lower().endswith(surname)]
    if len({speakers[i].group(1) for i in hits}) != 1:
        return ""
    start = speakers[hits[0]].start()
    nxt = next((page.rfind("<", 0, s.start()) for s in speakers[hits[0] + 1:]
                if s.group(1) != speakers[hits[0]].group(1)), len(page))
    # Drop the leading part of the speaker's own tag so the text starts at their name.
    return html_to_text(page[page.find(">", start) + 1:nxt])


def candidate_titles(results, name):
    """Search results whose title has the MP's surname, skipping district and list pages."""
    surname = name.split()[-1].lower()
    return [r["title"] for r in results
            if surname in r["title"].lower() and not r["title"].startswith(("Electoral district", "Members of"))]


def is_this_mp(article, district):
    """True if the article's opening places the person in Victoria's parliament or their district."""
    intro = article[:2000].lower()
    return "victorian legislative" in intro or "parliament of victoria" in intro or district.lower() in intro


def fetch(url, retries=3):
    """GET a URL as text. On HTTP 429 (rate limited), waits and retries."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(retries + 1):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == retries:
                raise
            wait = e.headers.get("Retry-After", "")
            time.sleep(int(wait) if wait.isdigit() else 10 * (attempt + 1))


def wiki(params):
    time.sleep(DELAY_SECONDS)
    return json.loads(fetch(WIKI_API + "?" + urllib.parse.urlencode({**params, "format": "json"})))


def gather_wikipedia(name, district):
    found = wiki({"action": "query", "list": "search", "srlimit": 5,
                  "srsearch": f'"{name}" Victorian Legislative Assembly'})
    for title in candidate_titles(found["query"]["search"], name):
        pages = wiki({"action": "query", "prop": "extracts", "explaintext": 1, "titles": title})["query"]["pages"]
        text = next(iter(pages.values())).get("extract", "")
        if is_this_mp(text, district):
            return text, "https://en.wikipedia.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"))
    return "", ""


AUTO_KINDS = ("bio", "speech", "wikipedia")
ADD_KINDS = ("party", "news", "other")


def _read_sources(folder):
    path = folder / "sources.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def add_source(raw_dir, mp_id, kind, url, text):
    """Save one extra source page's text for an MP and record its URL. Returns the saved kind.

    Raises ValueError for an unknown kind, a non-web URL, empty text, or a URL already saved.
    """
    if kind not in ADD_KINDS:
        raise ValueError(f"kind must be one of {', '.join(ADD_KINDS)}")
    if not re.match(r"https?://", url):
        raise ValueError("url must start with http:// or https://")
    if not text.strip():
        raise ValueError("no text found on the page")
    folder = raw_dir / mp_id
    folder.mkdir(parents=True, exist_ok=True)
    sources = _read_sources(folder)
    if url in sources.values():
        raise ValueError(f"already saved as {next(k for k, u in sources.items() if u == url)}")
    name, n = kind, 1
    while name in sources or (folder / f"{name}.txt").exists():
        n += 1
        name = f"{kind}-{n}"
    (folder / f"{name}.txt").write_text(text, encoding="utf-8")
    sources[name] = url
    (folder / "sources.json").write_text(json.dumps(sources, indent=2), encoding="utf-8")
    return name


def gather_one(mp, district, speech_cache):
    out = DATA_DIR / "raw" / mp["mp_id"]
    out.mkdir(parents=True, exist_ok=True)
    # Keep sources saved by hand with `add`; the automatic ones are refetched below.
    sources = {k: u for k, u in _read_sources(out).items() if k not in AUTO_KINDS}
    if mp["profile_url"]:
        profile = fetch(mp["profile_url"])
        time.sleep(DELAY_SECONDS)
        if bio := parse_bio(profile):
            (out / "bio.txt").write_text(bio, encoding="utf-8")
            sources["bio"] = mp["profile_url"]
        if speech_url := parse_speech_url(profile):
            if speech_url not in speech_cache:
                speech_cache[speech_url] = fetch(speech_url)
                time.sleep(DELAY_SECONDS)
            if speech := parse_speech(speech_cache[speech_url], mp["name"]):
                (out / "speech.txt").write_text(speech, encoding="utf-8")
                sources["speech"] = speech_url
    text, url = gather_wikipedia(mp["name"], district)
    if text:
        (out / "wikipedia.txt").write_text(text, encoding="utf-8")
        sources["wikipedia"] = url
    (out / "sources.json").write_text(json.dumps(sources, indent=2), encoding="utf-8")
    return sources


def main_add(argv):
    args = [a for a in argv if a != "--text-file"]
    text_file = argv[argv.index("--text-file") + 1] if "--text-file" in argv else None
    if text_file:
        args.remove(text_file)
    if len(args) != 3:
        sys.exit("usage: gather_vic.py add <mp_id> <party|news|other> <url> [--text-file FILE]")
    mp_id, kind, url = args
    with open(DATA_DIR / "mps.csv", encoding="utf-8") as f:
        if mp_id not in {r["mp_id"] for r in csv.DictReader(f)}:
            sys.exit(f"unknown mp_id {mp_id!r}")
    text = Path(text_file).read_text(encoding="utf-8") if text_file else html_to_text(fetch(url))
    try:
        name = add_source(DATA_DIR / "raw", mp_id, kind, url, text)
    except ValueError as e:
        sys.exit(f"not saved: {e}")
    print(f"Saved {mp_id}/{name}.txt ({len(text.split())} words) from {url}")


def main(argv):
    if argv[:1] == ["add"]:
        return main_add(argv[1:])
    force = "--force" in argv
    only = {a for a in argv if not a.startswith("--")}
    with open(DATA_DIR / "districts.csv", encoding="utf-8") as f:
        districts = {r["district_id"]: r["name"] for r in csv.DictReader(f)}
    with open(DATA_DIR / "mps.csv", encoding="utf-8") as f:
        mps = [r for r in csv.DictReader(f) if not only or r["mp_id"] in only]
    speech_cache, counts = {}, {"bio": 0, "speech": 0, "wikipedia": 0}
    for i, mp in enumerate(mps, 1):
        done = DATA_DIR / "raw" / mp["mp_id"] / "sources.json"
        if done.exists() and not force:
            sources = json.loads(done.read_text(encoding="utf-8"))
        else:
            try:
                sources = gather_one(mp, districts[mp["district_id"]], speech_cache)
            except Exception as e:  # keep going; one bad page shouldn't stop the run
                print(f"  {mp['mp_id']}: failed ({e})")
                continue
        for k in sources:
            if k in counts:
                counts[k] += 1
        print(f"[{i}/{len(mps)}] {mp['mp_id']}: {', '.join(sources) or 'nothing found'}")
    print(f"Done. Found bio {counts['bio']}, speech {counts['speech']}, wikipedia {counts['wikipedia']} "
          f"of {len(mps)} MPs.")


if __name__ == "__main__":
    main(sys.argv[1:])
