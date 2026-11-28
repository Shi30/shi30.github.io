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


def render(page, data):
    if data["author"] != AUTHOR or not data["works"]:
        raise ValueError("Invalid snapshot")
    works = data["works"]
    metrics = (("Scholar records", len(works)), ("All-time citations", data["citations"]), ("h-index", data["h_index"]))
    cards = "".join(f"<div><dt>{name}</dt><dd>{int(value)}</dd></div>" for name, value in metrics)
    block = f'<dl class="metrics" aria-label="Google Scholar metrics">{cards}</dl>\n<p class="metrics-note">Google Scholar · {escape(data["date"])}. The record count includes preprints, abstracts and corrections.</p>'
    additions = []
    for work in works:
        uid, title = work["id"], work["title"]
        if uid in CURATED or uid == CORRECTION or re.match(r"(author correction|correction|erratum)\s*:", title, re.I):
            continue
        url = BASE + "?" + urlencode({"view_op":"view_citation","user":AUTHOR,"citation_for_view":AUTHOR+":"+uid})
        additions.append(f'<li><span class="year">{escape(work["year"])}</span><div><h4><a href="{escape(url)}">{escape(title)}</a></h4></div></li>')
    extra = ""
    if additions:
        extra = '<h3 class="group-title">Additional works on Google Scholar</h3><ul class="works">' + "".join(additions) + "</ul>"
    for key, value in (("METRICS", block), ("ADDITIONS", extra)):
        start, end = f"<!-- {key}-START -->", f"<!-- {key}-END -->"
        before, rest = page.split(start)
        _, after = rest.split(end)
        page = before + start + "\n" + value + "\n" + end + after
    return page


if __name__ == "__main__":
    try:
        data = fetch_profile()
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
    p = ROOT/"index.html"
    page = render(p.read_text(encoding="utf-8"), data)
    p.write_text(page,encoding="utf-8")
    (ROOT/"scholar.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f'{data["date"]}: {data["citations"]} citations, h-index {data["h_index"]}, {len(data["works"])} records')
