"""Download NIH's RCDC table (funding per research, condition and disease category) and save it as a CSV.

Run from the repo root: python3 -I nih_funding/fetch.py
Source: the API behind https://report.nih.gov/funding/categorical-spending (the page's own table).
Writes nih_funding/nih_rcdc_<pull date>.csv: one row per category, funding in millions of US dollars for FY2008-FY2025
(FY2009 and FY2010 without the one-off ARRA money), plus FY2023 and FY2024 recalculated with the FY2025 method where NIH
gives them (footnote 16), and the footnote numbers. The raw JSON goes to nih_funding/cache/ (git-ignored).
"""
import csv, datetime, json, os, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
API = "https://report.nih.gov/reportweb/api/"
YEARS = [("2008", "Y2008"), ("2009", "Y2009NA"), ("2010", "Y2010NA")] + [(str(y), f"Y{y}") for y in range(2011, 2026)]


def get(path):
    os.makedirs(os.path.join(HERE, "cache"), exist_ok=True)
    with urllib.request.urlopen(API + path, timeout=120) as r:
        data = r.read()
    open(os.path.join(HERE, "cache", path.replace("/", "_") + ".json"), "wb").write(data)
    return json.loads(data)


def num(v):
    return "" if v in (None, "") else f"{float(v):g}"


if __name__ == "__main__":
    rows, notes = get("CategoricalSpendings"), get("CategoricalSpendings/footnotes")
    out = os.path.join(HERE, f"nih_rcdc_{datetime.date.today().isoformat()}.csv")
    seen = set()
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["category_id", "category", "footnotes"] + [f"fy{y}" for y, _ in YEARS] + ["fy2023_new_method", "fy2024_new_method"])
        for r in sorted(rows, key=lambda r: r["dC_Name"].lower()):
            if r["category_ID"] in seen:   # the API lists one category twice
                continue
            seen.add(r["category_ID"])
            v = {x["fY_Dataset"]: x for x in r["data"]}
            alt = [num(v.get(k, {}).get("alternateAmount")) for k in ("Y2023", "Y2024")]
            w.writerow([r["category_ID"], r["dC_Name"], r["footnote_Num"] or ""] +
                       [num(v.get(k, {}).get("amount")) for _, k in YEARS] + alt)
    print(f"{len(seen)} categories -> {os.path.relpath(out)}; {len(notes)} footnotes in cache/")
