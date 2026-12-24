"""Update a static portfolio from its public Scholar profile; keep dated data on failure."""
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from shutil import copyfile
from urllib.parse import unquote
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import Request, urlopen

from portfolio import build, read, track

ROOT = Path(__file__).resolve().parent / "docs"
AUTHOR = "-_ul5WEAAAAJ"
BASE = "https://scholar.google.com/citations"
CURATED = {"qjMakFHDy7sC", "u5HHmVD_uO8C", "Y0pCki6q_DkC", "YsMSGLbcyi4C",
           "9yKSN-GCB0IC", "d1gkVwhDpl0C"}
CORRECTION = "zYLM7Y9cAGgC"


def read_page(offset):
    params = {"user": AUTHOR, "hl": "en", "pagesize": 100}
    if offset:
        params["cstart"] = offset
    req = Request(BASE + "?" + urlencode(params), headers={"User-Agent": "Shi30 academic portfolio (shi30.github.io)"})
    with urlopen(req, timeout=30) as response:
        return response.read()


def fetch_profile(fetch=read_page):
    from bs4 import BeautifulSoup
    works = {}
    while True:
        soup = BeautifulSoup(fetch(len(works)), "html.parser")
        name = soup.select_one("#gsc_prf_in")
        if not name or name.get_text(strip=True) != "Shivam Pandit":
            raise ValueError("Scholar did not return the expected public author profile.")
        if not works:
            metrics = {}
            for row in soup.select("#gsc_rsb_st tbody tr"):
                cells = row.find_all("td")
                if len(cells) >= 3:
                    metrics[cells[0].get_text(strip=True)] = int(cells[1].get_text(strip=True).replace(",", ""))
            citations, h_index = metrics["Citations"], metrics["h-index"]
        previous = len(works)
        for row in soup.select("tr.gsc_a_tr"):
            anchor = row.select_one("a.gsc_a_at")
            item = parse_qs(urlparse(anchor["href"]).query)["citation_for_view"][0]
            owner, uid = item.split(":", 1)
            if owner != AUTHOR or not re.fullmatch(r"[\w-]+", uid):
                raise ValueError("Unexpected article identifier")
            works[uid] = {"id": uid, "title": anchor.get_text(" ",strip=True),
                          "year": row.select_one(".gsc_a_y").get_text(strip=True)}
        more = soup.select_one("#gsc_bpf_more")
        if len(works) == previous or more is None:
            raise ValueError("Incomplete Scholar publication list")
        if more.has_attr("disabled"):
            break
    return {"author": AUTHOR, "date": datetime.now(timezone.utc).date().isoformat(),
            "citations": citations, "h_index": h_index, "works": list(works.values())}


def read_provider(offset):
    params = {"engine": "google_scholar_author", "author_id": AUTHOR, "hl": "en",
              "num": 100, "start": offset, "api_key": os.environ["SERPAPI_KEY"]}
    try:
        with urlopen("https://serpapi.com/search.json?" + urlencode(params), timeout=60) as response:
            return json.load(response)
    except OSError:
        raise RuntimeError("Scholar provider request failed; check the secret and account quota.") from None


def fetch_provider(fetch=read_provider):
    works = {}
    offset = 0
    while True:
        if offset >= 300:
            raise ValueError("Stopping after three pages to limit API use.")
        data = fetch(offset)
        if data.get("error") or data["search_parameters"]["author_id"] != AUTHOR:
            raise ValueError("Unexpected Scholar provider response")
        if offset == 0:
            if data["author"]["name"] != "Shivam Pandit":
                raise ValueError("Unexpected author")
            metrics = {key: int(value["all"]) for row in data["cited_by"]["table"] for key,value in row.items()}
        articles = data["articles"]
        for article in articles:
            owner, uid = article["citation_id"].split(":", 1)
            if owner != AUTHOR or not re.fullmatch(r"[\w-]+", uid):
                raise ValueError("Unexpected Scholar article identifier")
            works[uid] = {"id": uid, "title": article["title"],
                          "publication": article.get("publication") or "", "year": str(article.get("year") or "")}
        if not data.get("serpapi_pagination", {}).get("next"):
            break
        if not articles or len(works) <= offset:
            raise ValueError("Incomplete Scholar provider pagination")
        offset += len(articles)
    if not works:
        raise ValueError("Empty Scholar provider response")
    return {"author": AUTHOR, "date": datetime.now(timezone.utc).date().isoformat(),
            "citations": metrics["citations"], "h_index": metrics["h_index"], "works": list(works.values())}


def render(page, data):
    if data["author"] != AUTHOR or not data["works"]:
        raise ValueError("Invalid snapshot")
    works = data["works"]
    updated = datetime.strptime(data["date"], "%Y-%m-%d").strftime("%b %d, %Y")
    values = {"records": len(works), "citations": int(data["citations"]), "index": int(data["h_index"]), "date": updated}
    for field, value in values.items():
        pattern = rf'(<(?:dd|span) data-metric="{field}">)[^<]*'
        page, count = re.subn(pattern, lambda match: match[1] + str(value), page)
        if count != 1:
            raise ValueError(f"Expected a single metric for {field}")
    return page


def update_pages(data, root=ROOT, previous=None):
    baseline = read(root.parent/'content'/'baseline.json')
    previous = previous or read(root/'scholar.json')
    if previous['author'] != AUTHOR or not previous['works']:
        raise ValueError("Unexpected previous Scholar profile")
    additions = track(data, previous, baseline, CURATED, CORRECTION)
    pages = {name:(root/(name+'.html')).read_text('utf-8')
             for name in ('index','publications','gallery','news','awards','conferences','contact','about')}
    for name in ('index','publications'):
        pages[name] = render(pages[name],data)
    built = build(root,pages,data,additions)
    cv = unquote(read(root.parent/'content'/'cv.json')['file']).removeprefix('/')
    # Keep existing direct links to the original Word CV working.
    if cv.lower().endswith('.docx'):
        copyfile(root/cv,root/'Shivam-Pandit-CV.docx')
    elif root != ROOT or os.environ.get('GITHUB_ACTIONS') == 'true':
        (root/'Shivam-Pandit-CV.docx').unlink(missing_ok=True)
    for name,page in built.items():
        (root/(name+'.html')).write_text(page, encoding="utf-8")
    (root/'scholar.json').write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n",encoding="utf-8")


def live_state():
    # Fail closed on a temporary Pages outage, so a rebuild cannot reset first-seen dates.
    import time
    for attempt in range(3):
        try:
            request = Request("https://shi30.github.io/scholar.json?run=" + str(time.time_ns()),
                              headers={"Cache-Control":"no-cache"})
            with urlopen(request,timeout=15) as response:
                live = json.load(response)
            if live["author"] != AUTHOR or not live["works"]:
                raise ValueError("Invalid deployed Scholar snapshot")
            return live
        except (ValueError, KeyError, OSError):
            if attempt==2:
                raise
            time.sleep(3)


if __name__ == "__main__":
    event = os.environ.get("GITHUB_EVENT_NAME","")
    previous = live_state() if event else read(ROOT/"scholar.json")
    # No provider credits for ordinary edits, local previews or uploads.
    if event in ("schedule","workflow_dispatch"):
        data = fetch_provider() if os.environ.get("SERPAPI_KEY") else fetch_profile()
    else:
        data = previous
    update_pages(data, previous=previous)
    print(f'{data["date"]}: {data["citations"]} citations, h-index {data["h_index"]}, {len(data["works"])} records')
