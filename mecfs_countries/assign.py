"""Label every ME/CFS paper with a country from its first and last author's affiliations.

Reads the caches written by fetch.py and writes mecfs_countries/papers_countries_<pull date>.csv,
one row per paper. For each of the two authors the country comes from, in order:
  1. the first PubMed affiliation string of that author (read with places.country);
  2. OpenAlex: the first raw affiliation string, then the first institution's country code, then
     the author's first listed country.
Hong Kong and Macao count as China (PubMed writes "Hong Kong, China"). Taiwan is separate.

Paper label: both authors in one country -> that country; two countries -> INT (international);
one author, or only one of the two with a known country -> that country; neither -> UNK.

Left out of the chart (column left_out, the rows stay in the table), for every country alike:
  tcm     traditional Chinese, Japanese (Kampo) or Korean medicine, acupuncture, moxibustion, qigong, tai chi
          and similar, named in the title;
  animal  rat or mouse studies ("CFS models" made by forced swimming, sleep loss and so on): an animal word
          in the title; or, in a non-review, an animal word in an abstract with no humans in it, three animal words
          with "model" or "induced", or "model rats" / "CFS model mice".
          Papers about the mouse retrovirus XMRV are not animal studies.
Many of these papers diagnose by fatigue alone or study animals, so they say little about ME/CFS.

Run from the repo root: python3 -I mecfs_countries/assign.py
"""
import csv, datetime, json, os, re, sys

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


TCM = re.compile(r"traditional Chinese|Chinese (herbal )?medicin|Chinese herb|\bTCM\b|acupunct|moxibust|acupoint|acupressure|"
                 r"decoction|\brecipe\b|qigong|qi ?gong|\bqi\b|tai ?chi|baduanjin|tuina|cupping|catgut|gua sha|bian-stone|"
                 r"syndrome differentiation|yang deficiency|qi deficiency|qi-blood|liver-spleen|five elements|nine turn|"
                 r"Siguan|meridian|point pressure|turtle massage|Kampo|Korean medicine|Japanese herbal|herbal (medicine|therapy)", re.I)
# herbal formula names: Hochu-ekki-to, Sipjeondaebo-tang, Kuibitang, Xiaoyao San (case-sensitive)
FORMULA = re.compile(r"\b[A-Za-z]+-(?:[a-z]+-)*(?:tang|to)\b(?!-)|\b[A-Z][a-z]+tang\b|\b[A-Z][a-z]+ (?:San|Tang|Wan)\b")
ANIMAL = re.compile(r"\b(rats?|mice|mouse|murine|rodents?|animal models?|Wistar|Sprague)\b", re.I)
ANIMAL_ABS = re.compile(r"\b(rats?|mice|mouse|murine|rodents?|animal model|Wistar|Sprague)\b", re.I)   # abstracts: plural "animal models" is often only discussed
HUMAN = re.compile(r"\b(patients?|participants?|subjects|cases|women|men|adults|children|individuals)\b", re.I)
MODEL = re.compile(r"\bmodel (rats|mice)\b|\b(CFS|chronic fatigue syndrome)[- ]model (rats|mice|group)\b", re.I)
VIRUS = re.compile(r"virus|retrovir|XMRV|MLV", re.I)


def left_out(title, abstract, typ):
    if TCM.search(title) or FORMULA.search(title):
        return "tcm"
    if ANIMAL.search(title) and not VIRUS.search(title):
        return "animal"
    if typ == "review" or VIRUS.search(title + abstract):
        return ""
    n = len(ANIMAL_ABS.findall(abstract))
    if (n >= 1 and not HUMAN.search(abstract)) or (n >= 3 and re.search(r"model|induced", abstract, re.I)) \
            or MODEL.search(abstract):
        return "animal"
    return ""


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
            out["left_out"] = left_out(r.get("title", ""), r.get("abstract", ""), out["type"])
            rows.append(out)
    path = os.path.join(HERE, f"papers_countries_{pulled}.csv")
    cols = ["pmid", "year", "label", "first", "last", "first_source", "last_source", "n_authors", "type", "left_out"]
    with open(path, "w", newline="") as fh:
        w = csv.DictWriter(fh, cols)
        w.writeheader()
        w.writerows(rows)
    print("wrote", path, len(rows), "papers")


if __name__ == "__main__":
    main()
