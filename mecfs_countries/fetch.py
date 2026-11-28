"""Fetch every ME/CFS paper (same PubMed title search as pubmed/pubs_per_year.py) with its first and
last author affiliations.

Three steps, each cached in mecfs_countries/cache/ (git-ignored), so a rerun only fetches what is missing:
  1. PubMed esearch, one call per year of [edat] (date added to PubMed), 1996-2026 -> PMIDs by year.
  2. PubMed efetch XML in batches of 200 -> title, abstract, language, journal, publication types,
     author names and the affiliation strings of the first and last author.
  3. OpenAlex /works filtered by PMID, 50 per call -> the first and last authorship with institution
     country codes (ROR-based).

No API keys needed. Set OPENALEX_API_KEY in the environment to use your own OpenAlex budget.
Run from the repo root: python3 -I mecfs_countries/fetch.py
"""
import json, os, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
os.makedirs(CACHE, exist_ok=True)
Y0, Y1 = 1996, 2026
EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
UA = {"User-Agent": "pais-data research script (python urllib)"}

# The same ME/CFS title query as pubmed/pubs_per_year.py
QUERY = " OR ".join(f'"{p}"[ti]' for p in ("chronic fatigue syndrome", "myalgic encephalomyelitis",
    "myalgic encephalopathy", "ME/CFS", "CFS/ME", "systemic exertion intolerance"))


def get(url, data=None, tries=5):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, data=data, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            if i == tries - 1:
                raise
            print("  retry", i + 1, e, file=sys.stderr)
            time.sleep(2 * (i + 1))


def load(name, default):
    p = os.path.join(CACHE, name)
    return json.load(open(p)) if os.path.exists(p) else default


def store(name, obj):
    json.dump(obj, open(os.path.join(CACHE, name), "w"))


def pmids_by_year():
    by = load("pmids.json", {})
    for y in range(Y0, Y1 + 1):
        if str(y) in by and y < Y1:   # the current year is always refetched
            continue
        term = f'({QUERY}) AND ("{y}/01/01"[edat] : "{y}/12/31"[edat])'
        url = EU + "esearch.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "term": term, "retmax": 5000, "retmode": "json"})
        r = json.loads(get(url))["esearchresult"]
        by[str(y)] = r["idlist"]
        assert int(r["count"]) == len(r["idlist"]), y
        print(y, len(r["idlist"]))
        time.sleep(0.4)
    store("pmids.json", by)
    return by


def text(el):
    return "".join(el.itertext()).strip() if el is not None else ""


def author(a):
    if a is None:
        return None
    name = text(a.find("CollectiveName")) or " ".join(x for x in (text(a.find("ForeName")), text(a.find("LastName"))) if x)
    return {"name": name, "aff": [text(x) for x in a.findall("AffiliationInfo/Affiliation")]}


def pubmed_records(pmids):
    recs = load("pubmed.json", {})
    todo = [p for p in pmids if p not in recs]
    for i in range(0, len(todo), 200):
        batch = todo[i:i + 200]
        xml = get(EU + "efetch.fcgi", urllib.parse.urlencode({"db": "pubmed", "id": ",".join(batch), "retmode": "xml"}).encode())
        for art in ET.fromstring(xml).findall("PubmedArticle"):
            pm = text(art.find("MedlineCitation/PMID"))
            a = art.find("MedlineCitation/Article")
            authors = a.findall("AuthorList/Author")
            recs[pm] = {
                "title": text(a.find("ArticleTitle")),
                "journal": text(a.find("Journal/Title")),
                "types": [text(t) for t in a.findall("PublicationTypeList/PublicationType")],
                "n_authors": len(authors),
                "first": author(authors[0]) if authors else None,
                "last": author(authors[-1]) if len(authors) > 1 else None,
                "abstract": " ".join(text(t) for t in a.findall("Abstract/AbstractText")),
                "lang": [text(l) for l in a.findall("Language")],
                "doi": next((text(x) for x in art.findall("PubmedData/ArticleIdList/ArticleId") if x.get("IdType") == "doi"), ""),
            }
        print(f"  PubMed {min(i + 200, len(todo))}/{len(todo)}")
        store("pubmed.json", recs)
        time.sleep(0.4)
    return recs


def oa_author(a):
    return {"name": (a.get("author") or {}).get("display_name", ""),
            "inst": [[i.get("display_name"), i.get("country_code")] for i in a.get("institutions") or []],
            "countries": a.get("countries") or [],
            "raw": a.get("raw_affiliation_strings") or []}


def openalex(pmids):
    recs = load("openalex.json", {})
    todo = [p for p in pmids if p not in recs]
    key = os.environ.get("OPENALEX_API_KEY")
    for i in range(0, len(todo), 50):
        batch = todo[i:i + 50]
        q = {"filter": "pmid:" + "|".join(batch), "per-page": 50, "select": "id,ids,type,authorships"}
        if key:
            q["api_key"] = key
        r = json.loads(get("https://api.openalex.org/works?" + urllib.parse.urlencode(q)))
        for w in r["results"]:
            pm = (w.get("ids") or {}).get("pmid", "").rsplit("/", 1)[-1]
            au = w.get("authorships") or []
            first = next((a for a in au if a.get("author_position") == "first"), au[0] if au else None)
            last = next((a for a in au if a.get("author_position") == "last"), au[-1] if len(au) > 1 else None)
            recs[pm] = {"id": w["id"].rsplit("/", 1)[-1], "type": w.get("type"), "n_authors": len(au),
                        "first": oa_author(first) if first else None, "last": oa_author(last) if last else None}
        for p in batch:   # mark PMIDs OpenAlex does not have, so they are not asked again
            recs.setdefault(p, None)
        print(f"  OpenAlex {min(i + 50, len(todo))}/{len(todo)}")
        store("openalex.json", recs)
        time.sleep(0.15)
    return recs


if __name__ == "__main__":
    by = pmids_by_year()
    allp = [p for y in sorted(by) for p in by[y]]
    print(len(allp), "papers,", len(set(allp)), "unique")
    pubmed_records(allp)
    openalex(allp)
