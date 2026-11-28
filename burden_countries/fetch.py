"""PubMed paper counts per disease and country, 2021-2025, by count queries only (no records downloaded).

For each of the 124 title searches in countries.py and each of the 25 countries:
    (<title search>) AND <country affiliation filter> AND 2021:2025[edat]
and the same with PubMed's standard animal filter NOT (animals[mh] NOT humans[mh]).
Country "WORLD" is the title search with no country filter.

Whole counting: a paper counts for every country with at least one author affiliation there.

Run from the repo root: python3 -I burden_countries/fetch.py
Writes burden_countries/papers_by_country_<date>.csv. Counts are cached in cache/counts.json, so a
stopped run picks up where it left off.
"""
import csv, datetime, json, os, re, sys, threading, time, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from countries import C, ANIMAL, DATES, diseases, HERE

EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
CACHE = os.path.join(HERE, "cache", "counts.json")


LOCK, LAST = threading.Lock(), [0.0]


def wait_turn():
    """At most 3 requests a second in all threads (the limit without an API key)."""
    with LOCK:
        t = max(0.0, LAST[0] + 0.36 - time.time())
        time.sleep(t)
        LAST[0] = time.time()


def count(term):
    err = None
    for i in range(7):
        try:
            wait_turn()
            t = urllib.request.urlopen(EU, urllib.parse.urlencode({"db": "pubmed", "rettype": "count", "term": term}).encode(),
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
    countries = [("WORLD", "World", None)] + [(k, v[0], v[2]) for k, v in C.items()]
    rows = []
    for lab, grp, q in diseases():
        for code, name, cq in countries:
            r = {"disease": lab, "group": grp, "country_code": code, "country": name}
            for col, extra in (("papers", ""), ("papers_no_animal", " " + ANIMAL)):
                term = f"({q}) AND {DATES}" + (f" AND {cq}" if cq else "")
                r[col] = f"({term}){extra}" if extra else term
            rows.append(r)
        todo = [t for x in rows[-len(countries):] for t in (x["papers"], x["papers_no_animal"]) if t not in cache]
        with ThreadPoolExecutor(4) as ex:   # requests take about a second each, so 4 at a time stay under 3 a second
            for t, n in zip(todo, ex.map(count, todo)):
                cache[t] = n
        for x in rows[-len(countries):]:
            x["papers"], x["papers_no_animal"] = cache[x["papers"]], cache[x["papers_no_animal"]]
        json.dump(cache, open(CACHE, "w"))
        w = [x for x in rows if x["disease"] == lab]
        print(f"{lab:45s} world {w[0]['papers']:7d}  US {w[1]['papers']:6d}  UK {w[2]['papers']:6d}", flush=True)
    today = datetime.date.today().isoformat()
    with open(os.path.join(HERE, f"papers_by_country_{today}.csv"), "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=rows[0].keys()); wr.writeheader(); wr.writerows(rows)
