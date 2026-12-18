"""PubMed paper counts per disease and country, 2021-2025, by count queries only (no records downloaded).

For each of the 180 title searches in countries.py and each of the 25 countries:
    (<title search>) AND <country affiliation filter> AND 2021:2025[edat]
and the same with PubMed's standard animal filter NOT (animals[mh] NOT humans[mh]).
Country "WORLD" is the title search with no country filter.

Whole counting: a paper counts for every country with at least one author affiliation there.

Run from the repo root: python3 -I burden_countries/fetch.py
Writes burden_countries/papers_by_country_<date>.csv. Counts are cached in cache/counts_<date>.json, so a
stopped run picks up where it left off (set PULL_DATE=<date> to finish a pull begun on an earlier day).

python3 -I burden_countries/fetch.py --fields counts, for every country, the related topics that the match check
(expanded/match_check.py) adds to a disease's papers, into field_papers_by_country_<date>.csv.

python3 -I burden_countries/fetch.py --eu fetches only the European Union rows (country code EU, one search over the 14
member states in countries.EU; imported as EU_SET, since EU here is the E-utilities URL) and adds them to the newest papers_by_country file, replacing earlier EU rows.
"""
import csv, datetime, json, os, re, sys, threading, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import glob
from countries import C, ANIMAL, DATES, diseases, HERE, ROOT
from countries import EU as EU_SET

EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
# one cache per pull date (PULL_DATE, default today), so a new pull counts every search afresh
PULL = os.environ.get("PULL_DATE", datetime.date.today().isoformat())
CACHE = os.path.join(HERE, "cache", f"counts_{PULL}.json")


LOCK, LAST = threading.Lock(), [0.0]
KEY = os.environ.get("NCBI_API_KEY")   # with a key PubMed allows 10 requests a second, without 3


def wait_turn():
    """At most 3 requests a second in all threads (10 with an API key)."""
    with LOCK:
        t = max(0.0, LAST[0] + (0.11 if KEY else 0.36) - time.time())
        time.sleep(t)
        LAST[0] = time.time()


def count(term):
    err = None
    for i in range(7):
        try:
            wait_turn()
            t = urllib.request.urlopen(EU, urllib.parse.urlencode({"db": "pubmed", "rettype": "count", "term": term, **({"api_key": KEY} if KEY else {})}).encode(),
                                       timeout=120).read().decode()
            m = re.search(r"<Count>(\d+)</Count>", t)
            if m:
                return int(m.group(1))
            raise ValueError(t[:300])
        except Exception as e:
            err = e
            time.sleep(2 ** i)
    raise err


if __name__ == "__main__":
    os.makedirs(os.path.dirname(CACHE), exist_ok=True)
    cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
    if "--fields" in sys.argv:   # match check: the related topics of each corrected disease, by country
        corr = json.load(open(os.path.join(ROOT, "expanded", "match_corrections_2026-12-18.json")))
        codes = [("WORLD", "World", None)] + [(k, v[0], v[2]) for k, v in C.items()] + [("EU", EU_SET[0], EU_SET[2])]
        rows, todo = [], set()
        for lab, ms in corr["rows"].items():
            if lab in corr["exclude"] or "papers" not in ms:
                continue
            for f in ms["papers"]["fields"]:
                for code, name, cq in codes:
                    t = f"({f['q']}) AND {DATES}" + (f" AND {cq}" if cq else "")
                    rows.append({"disease": lab, "field": f["name"], "country_code": code, "papers": t})
                    if t not in cache:
                        todo.add(t)
        todo = sorted(todo)
        print(len(rows), "rows,", len(todo), "searches to run", flush=True)
        for k in range(0, len(todo), 200):
            with ThreadPoolExecutor(10) as ex:
                for t, n in zip(todo[k:k + 200], ex.map(count, todo[k:k + 200])):
                    cache[t] = n
            json.dump(cache, open(CACHE, "w"))
            print(k + 200, flush=True)
        for r in rows:
            r["papers"] = cache[r["papers"]]
        with open(os.path.join(HERE, f"field_papers_by_country_{PULL}.csv"), "w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=rows[0].keys()); wr.writeheader(); wr.writerows(rows)
        sys.exit()
    eu = "--eu" in sys.argv
    countries = [("EU", EU_SET[0], EU_SET[2])] if eu else [("WORLD", "World", None)] + [(k, v[0], v[2]) for k, v in C.items()]
    rows = []
    for lab, grp, q in diseases():
        for code, name, cq in countries:
            r = {"disease": lab, "group": grp, "country_code": code, "country": name}
            for col, extra in (("papers", ""), ("papers_no_animal", " " + ANIMAL)):
                term = f"({q}) AND {DATES}" + (f" AND {cq}" if cq else "")
                r[col] = f"({term}){extra}" if extra else term
            rows.append(r)
        todo = [t for x in rows[-len(countries):] for t in (x["papers"], x["papers_no_animal"]) if t not in cache]
        with ThreadPoolExecutor(10) as ex:   # requests can take several seconds; wait_turn() keeps all threads under 3 a second
            for t, n in zip(todo, ex.map(count, todo)):
                cache[t] = n
        for x in rows[-len(countries):]:
            x["papers"], x["papers_no_animal"] = cache[x["papers"]], cache[x["papers_no_animal"]]
        json.dump(cache, open(CACHE, "w"))
        w = [x for x in rows if x["disease"] == lab]
        print(f"{lab:45s} " + "  ".join(f"{x['country_code']} {x['papers']:7d}" for x in w[:3]), flush=True)
    if eu:   # add to the newest file; the EU rows' pull date is in the README
        path = sorted(glob.glob(os.path.join(HERE, "papers_by_country_20??-??-??.csv")))[-1]
        old = [r for r in csv.DictReader(open(path)) if r["country_code"] != "EU"]
        with open(path, "w", newline="") as f:
            wr = csv.DictWriter(f, fieldnames=rows[0].keys()); wr.writeheader(); wr.writerows(old + rows)
        print("EU rows written to", os.path.basename(path))
        sys.exit()
    with open(os.path.join(HERE, f"papers_by_country_{PULL}.csv"), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=rows[0].keys()); wr.writeheader(); wr.writerows(rows)
