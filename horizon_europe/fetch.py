"""Download the CORDIS open data for Horizon Europe (all signed projects) and unpack the two tables used here.

Run from the repo root: python3 -I horizon_europe/fetch.py [--since YYYY-MM-DD]
Source: https://cordis.europa.eu/data/cordis-HORIZONprojects-csv.zip (the European Commission's CORDIS, also on
data.europa.eu). Unpacks project.csv and euroSciVoc.csv into horizon_europe/cache/<pull date>/ (git-ignored).
The tables use ";" as separator and decimal commas.

--since: also asks CORDIS's search API (https://cordis.europa.eu/search, format=json) for every Horizon Europe
project added to CORDIS on or after that date (contentCreationDate), and saves them as api_since_<date>.json in the
same folder. The zip lags the website by weeks (on 2026-12-31 it still ended in early November), so pick a date before the zip was last
refreshed; pipeline.py newchunks then takes those added since the last pull.
"""
import datetime, io, json, os, sys, urllib.parse, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "https://cordis.europa.eu/data/cordis-HORIZONprojects-csv.zip"
API = "https://cordis.europa.eu/search?"


def api_since(since, out):
    q = f"contenttype='project' AND frameworkProgramme='HORIZON' AND contentCreationDate>='{since}'"
    hits, p = [], 1   # sorted by id: paging by relevance repeats some projects
    while True:
        url = API + urllib.parse.urlencode({"q": q, "format": "json", "p": p, "num": 50, "srt": "/project/id:increasing"})
        with urllib.request.urlopen(url, timeout=120) as r:
            c = json.load(r)["content"]
        hits += [h["source"] for h in c.get("hits", [])]
        if not c["header"].get("hasNext"):
            break
        p += 1
    total = c["header"]["total"]
    ids = {h["id"] for h in hits}
    if len(ids) != total:
        sys.exit(f"API gave {len(ids)} distinct projects of {total}")
    path = os.path.join(out, f"api_since_{since}.json")
    json.dump(hits, open(path, "w"))
    print(f"{total} projects added since {since} ->", os.path.relpath(path))


if __name__ == "__main__":
    out = os.path.join(HERE, "cache", datetime.date.today().isoformat())
    os.makedirs(out, exist_ok=True)
    if not os.path.exists(os.path.join(out, "project.csv")):
        with urllib.request.urlopen(URL, timeout=300) as r:
            z = zipfile.ZipFile(io.BytesIO(r.read()))
        for name in z.namelist():
            base = os.path.basename(name)
            if base in ("project.csv", "euroSciVoc.csv"):
                open(os.path.join(out, base), "wb").write(z.read(name))
                print(base, "->", os.path.relpath(os.path.join(out, base)))
    if "--since" in sys.argv:
        api_since(sys.argv[sys.argv.index("--since") + 1], out)
