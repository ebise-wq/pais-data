"""Download the CORDIS open data for Horizon Europe (all signed projects) and unpack the two tables used here.

Run from the repo root: python3 -I horizon_europe/fetch.py
Source: https://cordis.europa.eu/data/cordis-HORIZONprojects-csv.zip (the European Commission's CORDIS, also on
data.europa.eu). Unpacks project.csv and euroSciVoc.csv into horizon_europe/cache/<pull date>/ (git-ignored).
The tables use ";" as separator and decimal commas.
"""
import datetime, io, os, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
URL = "https://cordis.europa.eu/data/cordis-HORIZONprojects-csv.zip"

if __name__ == "__main__":
    out = os.path.join(HERE, "cache", datetime.date.today().isoformat())
    os.makedirs(out, exist_ok=True)
    with urllib.request.urlopen(URL, timeout=300) as r:
        z = zipfile.ZipFile(io.BytesIO(r.read()))
    for name in z.namelist():
        base = os.path.basename(name)
        if base in ("project.csv", "euroSciVoc.csv"):
            open(os.path.join(out, base), "wb").write(z.read(name))
            print(base, "->", os.path.relpath(os.path.join(out, base)))
