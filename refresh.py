"""Refresh only the ORCID portion of the publication list. Python 3, no dependencies."""
import json
import re
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import quote

PROFILE = "0000-0002-2533-327X"
PAGE = Path(__file__).parent / "docs" / "index.html"
GROUPS = {"journal-article": "journal", "preprint": "preprint", "conference-abstract": "conference"}


def render(page, record):
    if record.get("path") != "/" + PROFILE + "/works":
        raise ValueError("Unexpected ORCID record")
    for key in GROUPS.values():
        start, end = f"<!-- ORCID-{key}-START -->", f"<!-- ORCID-{key}-END -->"
        before, rest = page.split(start)
        _, after = rest.split(end)
        page = before + start + "\n" + end + after
    seen = set(re.findall(r'https://doi.org/([^"]+)', page.lower()))
    titles = {s.casefold() for s in re.findall(r'<h4><a [^>]+>([^<]+)</a>', page)}
    additions = {key: [] for key in GROUPS.values()}
    for group in record["group"]:
        work = group["work-summary"][0]
        title = work["title"]["title"]["value"].strip()
        ids = (group.get("external-ids") or {}).get("external-id", [])
        doi = next((i["external-id-value"].strip().lower() for i in ids
                    if i.get("external-id-type") == "doi" and i.get("external-id-relationship") == "self"), "")
        doi = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", doi)
        key = GROUPS.get(work["type"])
        if not key or doi == "10.1038/s41597-024-03585-6" or title.casefold().startswith(("author correction:", "correction:")):
            continue
        if doi in seen or title.casefold() in titles:
            continue
        year = ((work.get("publication-date") or {}).get("year") or {}).get("value", "")
        url = "https://doi.org/" + quote(doi, safe="/") if doi else "https://orcid.org/" + PROFILE
        kind = work["type"].replace("-", " ").capitalize()
        additions[key].append((str(year), f'<li><span class="year">{escape(str(year))}</span><div><span class="type">{escape(kind)} · ORCID</span><h4><a href="{url}">{escape(title)}</a></h4></div></li>'))
        if doi:
            seen.add(doi)
        titles.add(title.casefold())
    for key, entries in additions.items():
        end = f"<!-- ORCID-{key}-END -->"
        rows = "".join(row + "\n" for _, row in sorted(entries, reverse=True))
        page = page.replace(end, rows + end)
    return page


if __name__ == "__main__":
    request = Request("https://pub.orcid.org/v3.0/" + PROFILE + "/works",
                      headers={"Accept": "application/json", "User-Agent": "Shi30-academic-portfolio"})
    with urlopen(request, timeout=30) as response:
        updated = render(PAGE.read_text(encoding="utf-8"), json.load(response))
    temporary = PAGE.with_suffix(".tmp")
    temporary.write_text(updated, encoding="utf-8")
    temporary.replace(PAGE)
