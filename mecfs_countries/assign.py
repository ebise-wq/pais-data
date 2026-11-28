"""Label every ME/CFS paper with a country from its first and last author's affiliations.

Reads the caches written by fetch.py and writes mecfs_countries/papers_countries_<pull date>.csv,
one row per paper. For each of the two authors the country comes from, in order:
  1. the first PubMed affiliation string of that author (read with places.country);
  2. OpenAlex: the first raw affiliation string, then the first institution's country code, then
     the author's first listed country.
Hong Kong and Macao count as China (PubMed writes "Hong Kong, China"). Taiwan is separate.

Paper label: both authors in one country -> that country; two countries -> INT (international);
one author, or only one of the two with a known country -> that country; neither -> UNK.

Run from the repo root: python3 -I mecfs_countries/assign.py
"""
import csv, datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from places import country  # noqa: E402

MERGE = {"HK": "CN", "MO": "CN"}


def norm(c):
    return MERGE.get(c, c) if c else None


def from_pubmed(a):
    return norm(country(a["aff"][0])) if a and a["aff"] else None


def from_openalex(a):
    if not a:
        return None
    if a["raw"]:
        c = country(a["raw"][0])
        if c:
            return norm(c)
    for _, cc in a["inst"]:
        if cc:
            return norm(cc)
    return norm(a["countries"][0]) if a["countries"] else None


def ptype(types):
    """One simple paper type from PubMed's publication types."""
    t = set(types)
    for k, v in (("Retraction of Publication", "retraction"), ("Published Erratum", "erratum"), ("Comment", "comment"),
                 ("Letter", "letter"), ("Editorial", "editorial"), ("Systematic Review", "review"),
                 ("Meta-Analysis", "review"), ("Review", "review"), ("Randomized Controlled Trial", "trial"),
                 ("Clinical Trial", "trial"), ("Case Reports", "case report")):
        if k in t:
            return v
    return "article"


def main():
    C = os.path.join(HERE, "cache")
    by = json.load(open(os.path.join(C, "pmids.json")))
    pm = json.load(open(os.path.join(C, "pubmed.json")))
    oa = json.load(open(os.path.join(C, "openalex.json")))
    pulled = datetime.date.fromtimestamp(os.path.getmtime(os.path.join(C, "pmids.json"))).isoformat()
    rows = []
    for y in sorted(by, key=int):
        for p in by[y]:
            r, o = pm.get(p) or {}, oa.get(p) or {}
            n = r.get("n_authors") or o.get("n_authors") or 0
            out = {"pmid": p, "year": int(y), "type": ptype(r.get("types", [])), "n_authors": n}
            for pos in ("first", "last"):
                if pos == "last" and n < 2:
                    c, src = None, ""
                else:
                    c, src = from_pubmed(r.get(pos)), "pubmed"
                    if not c:
                        c, src = from_openalex(o.get(pos)), "openalex"
                    if not c:
                        src = ""
                out[pos] = c or ""
                out[pos + "_source"] = src
            f, l = out["first"], out["last"]
            out["label"] = ("INT" if f and l and f != l else f or l or "UNK")
            rows.append(out)
    path = os.path.join(HERE, f"papers_countries_{pulled}.csv")
    cols = ["pmid", "year", "label", "first", "last", "first_source", "last_source", "n_authors", "type"]
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(rows)
    print("wrote", path, len(rows), "papers")


if __name__ == "__main__":
    main()
