"""Update a static portfolio from its public Scholar profile; keep dated data on failure."""
import json
import os
import re
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlparse
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup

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
            works[uid] = {"id": uid, "title": article["title"], "year": str(article.get("year") or "")}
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
    if "<!-- ADDITIONS-START -->" not in page:
        return page
    additions = []
    for work in works:
        uid, title = work["id"], work["title"]
        if uid in CURATED or uid == CORRECTION or re.match(r"(author correction|correction|erratum)\s*:", title, re.I):
            continue
        url = BASE + "?" + urlencode({"view_op":"view_citation","user":AUTHOR,"citation_for_view":AUTHOR+":"+uid})
        additions.append(f'<li><span class="year">{escape(work["year"])}</span><div><h3><a href="{escape(url)}">{escape(title)}</a></h3></div></li>')
    extra = ""
    if additions:
        extra = '<h2>New on Google Scholar</h2><ul class="works">' + "".join(additions) + "</ul>"
    before, rest = page.split("<!-- ADDITIONS-START -->")
    _, after = rest.split("<!-- ADDITIONS-END -->")
    return before + "<!-- ADDITIONS-START -->\n" + extra + "\n<!-- ADDITIONS-END -->" + after


def update_pages(data, root=ROOT):
    pages = {}
    for name in ("index.html", "publications.html"):
        path = root / name
        page = path.read_text(encoding="utf-8")
        if name == "publications.html" and "<!-- ADDITIONS-START -->" not in page:
            raise ValueError("Missing Scholar publication section")
        pages[path] = render(page, data)
    for path, page in pages.items():
        path.write_text(page, encoding="utf-8")
    (root / "scholar.json").write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    try:
        data = fetch_provider() if os.environ.get("SERPAPI_KEY") else fetch_profile()
    except Exception as error:
        # Fail scheduled updates without replacing the last successful deployment.
        if os.environ.get("GITHUB_EVENT_NAME") != "push":
            raise
        print(f"::warning::Scholar refresh unavailable ({type(error).__name__}). Using the last verified snapshot.")
        data = json.loads((ROOT/"scholar.json").read_text(encoding="utf-8"))
        try:
            with urlopen("https://shi30.github.io/scholar.json", timeout=10) as response:
                live = json.load(response)
            if live["author"] == AUTHOR and live["date"] > data["date"]:
                data = live
        except (OSError, ValueError, KeyError):
            pass
    update_pages(data)
    print(f'{data["date"]}: {data["citations"]} citations, h-index {data["h_index"]}, {len(data["works"])} records')
