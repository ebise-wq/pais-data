"""Download every ME/CFS and long COVID paper (title, abstract, publication types) for the keyword census.

Same title searches and periods as sample.py ([edat]). The records go to framing/cache/all_papers.json
(git-ignored; abstracts stay out of the repo). Run from repo root: python3 -I framing/census_fetch.py
"""
import csv, json, os, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "expanded"))
from fetch import get

EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
Q = {r["disease"]: r["title_query"] for r in csv.DictReader(open(os.path.join(HERE, "..", "pubmed", "queries_2026-11-08.csv")))}
STRATA = [("ME/CFS", f"{a}-{a + 4}", a, a + 4) for a in range(1986, 2026, 5)]
STRATA += [("Long COVID", "2020-2021" if y == 2021 else str(y), 2020 if y == 2021 else y, y) for y in range(2021, 2026)]
OUT = os.path.join(HERE, "cache", "all_papers.json")


def efetch(ids):
    out = {}
    for i in range(0, len(ids), 200):
        time.sleep(0.4)
        data = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(ids[i:i + 200]), "retmode": "xml"}).encode()
        for k in range(6):
            try:
                xml = urllib.request.urlopen(EU + "efetch.fcgi", data=data, timeout=180).read(); break
            except Exception:
                time.sleep(2 ** k)
        for art in ET.fromstring(xml).iter("PubmedArticle"):
            pmid = art.findtext(".//MedlineCitation/PMID")
            a = art.find(".//Article")
            t = a.find("ArticleTitle") if a is not None else None
            parts = []
            for x in art.iterfind(".//Abstract/AbstractText"):
                txt = "".join(x.itertext()).strip()
                if txt:
                    parts.append((x.get("Label") + ": " if x.get("Label") else "") + txt)
            out[pmid] = {"title": "".join(t.itertext()).strip() if t is not None else "", "abstract": "\n".join(parts),
                         "pubtypes": "; ".join(p.text for p in art.iterfind(".//PublicationTypeList/PublicationType") if p.text)}
    return out


def main():
    allp = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for disease, label, y0, y1 in STRATA:
        key = f"{disease}|{label}"
        if key in allp:
            continue
        url = EU + "esearch.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "term": f"({Q[disease]}) AND {y0}:{y1}[edat]",
                                                              "retmax": 10000, "retmode": "json"})
        ids = get(url, parse_json=True)["esearchresult"]["idlist"]
        recs = efetch(ids)
        allp[key] = recs
        json.dump(allp, open(OUT, "w"))
        print(f"{key}: {len(ids)} ids, {len(recs)} records", flush=True)


main()
