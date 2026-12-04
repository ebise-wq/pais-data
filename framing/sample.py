"""Draw a stratified random sample of ME/CFS and long COVID papers from PubMed for frame labelling.

Same title searches as the rest of the site (../pubmed/queries_2026-11-08.csv), counted by [edat].
Strata: ME/CFS in 5-year periods 1986-2025 (8 x 100), long COVID per year 2021-2025 (2020 joins 2021; 5 x 100).
Seed 6418 (from a random number generator).

Writes framing/frames_<date>.csv (one row per sampled paper: pmid, disease, stratum, year, title, journal,
publication types, has_abstract; the label columns are added later by merge_labels.py) and the full records
with abstracts to framing/cache/batch_XX.json (git-ignored: abstracts stay out of the repo), 50 papers per batch
in a shuffled order so each batch mixes diseases and periods.
Run from repo root: python3 -I framing/sample.py
"""
import csv, datetime, json, os, random, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "expanded"))
from fetch import get

CACHE = os.path.join(HERE, "cache")
EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
SEED, N, BATCH = 6418, 100, 50
Q = {r["disease"]: r["title_query"] for r in csv.DictReader(open(os.path.join(HERE, "..", "pubmed", "queries_2026-11-08.csv")))}
STRATA = [("ME/CFS", f"{a}-{a + 4}", a, a + 4) for a in range(1986, 2026, 5)]
STRATA += [("Long COVID", "2020-2021" if y == 2021 else str(y), 2020 if y == 2021 else y, y) for y in range(2021, 2026)]


def esearch(term):
    time.sleep(0.4)
    url = EU + "esearch.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "term": term, "retmax": 10000, "retmode": "json"})
    return sorted(get(url, parse_json=True)["esearchresult"]["idlist"], key=int)


def efetch(ids):
    out = {}
    for i in range(0, len(ids), 200):
        time.sleep(0.4)
        data = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(ids[i:i + 200]), "retmode": "xml"}).encode()
        for _ in range(5):
            try:
                xml = urllib.request.urlopen(EU + "efetch.fcgi", data=data, timeout=120).read(); break
            except Exception:
                time.sleep(3)
        for art in ET.fromstring(xml).iter("PubmedArticle"):
            pmid = art.findtext(".//MedlineCitation/PMID")
            a = art.find(".//Article")
            title = "".join(a.find("ArticleTitle").itertext()).strip() if a is not None and a.find("ArticleTitle") is not None else ""
            parts = []
            for t in art.iterfind(".//Abstract/AbstractText"):
                txt = "".join(t.itertext()).strip()
                if txt:
                    parts.append((t.get("Label") + ": " if t.get("Label") else "") + txt)
            out[pmid] = {"title": title, "abstract": "\n".join(parts),
                         "journal": art.findtext(".//Journal/Title") or "",
                         "pubtypes": "; ".join(p.text for p in art.iterfind(".//PublicationTypeList/PublicationType") if p.text)}
    return out


def main():
    os.makedirs(CACHE, exist_ok=True)
    rng = random.Random(SEED)
    rows = []
    for disease, label, y0, y1 in STRATA:
        ids = esearch(f"({Q[disease]}) AND {y0}:{y1}[edat]")
        pick = rng.sample(ids, min(N, len(ids)))
        print(f"{disease:10s} {label:9s} {len(ids):5d} papers, {len(pick)} sampled", flush=True)
        recs = efetch(pick)
        for p in pick:
            r = recs.get(p, {"title": "", "abstract": "", "journal": "", "pubtypes": ""})
            rows.append({"pmid": p, "disease": disease, "stratum": label, "stratum_papers": len(ids), **r})
    # edat year per paper, for the table
    for i in range(0, len(rows), 200):
        time.sleep(0.4)
        ids = ",".join(r["pmid"] for r in rows[i:i + 200])
        js = get(EU + "esummary.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "id": ids, "retmode": "json"}), parse_json=True)["result"]
        for r in rows[i:i + 200]:
            r["year"] = (js.get(r["pmid"], {}).get("history") and next((h["date"][:4] for h in js[r["pmid"]]["history"] if h["pubstatus"] == "entrez"), "")) or js.get(r["pmid"], {}).get("pubdate", "")[:4]
    order = rows[:]
    rng.shuffle(order)
    for b in range(0, len(order), BATCH):
        with open(os.path.join(CACHE, f"batch_{b // BATCH + 1:02d}.json"), "w") as f:
            json.dump([{k: r[k] for k in ("pmid", "title", "abstract", "pubtypes")} for r in order[b:b + BATCH]], f, indent=1, ensure_ascii=False)
    out = os.path.join(HERE, f"frames_{datetime.date.today()}.csv")
    cols = ["pmid", "disease", "stratum", "stratum_papers", "year", "title", "journal", "pubtypes", "has_abstract"]
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
        for r in rows:
            w.writerow({**r, "has_abstract": int(bool(r["abstract"]))})
    print(f"{len(rows)} papers -> {out}; {len(order) // BATCH + (len(order) % BATCH > 0)} batches in {CACHE}")


main()
