"""Test the country affiliation filters in countries.py on real PubMed records.

1. Sample papers from the 124 title searches, 2021-2025: a general sample of 4,000 (each paper equally likely)
   and, for each country, 60 papers that its filter matches.
2. Ask PubMed which sampled papers each filter matches (the real [ad] search, not a copy of it).
3. Compare with OpenAlex, which links each author to institutions with a country code (ROR registry):
   a separate source that does not read the address text the way PubMed does.
4. Where the filter matches a paper that OpenAlex does not place in the country, check whether a PubMed address
   ends with the country (precision_target_checked): OpenAlex misses many real addresses.
5. Write the affiliation strings of the remaining disagreements to cache/disagreements.txt for reading.

Run from the repo root: python3 -I burden_countries/test_terms.py
Writes burden_countries/term_test_<date>.csv (one row per country). Caches in burden_countries/cache/.
"""
import csv, datetime, html, json, os, random, re, sys, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from countries import C, STATES, diseases, HERE

CACHE = os.path.join(HERE, "cache")
EU = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
SEED = 1844512369   # from a random number generator
N_GENERAL, N_TARGET = 4000, 60
os.makedirs(CACHE, exist_ok=True)


def post(url, data, tries=6):
    err = None
    for i in range(tries):
        try:
            time.sleep(0.35)
            return urllib.request.urlopen(url, urllib.parse.urlencode(data).encode(), timeout=120).read().decode()
        except Exception as e:
            err = e
            time.sleep(2 ** i)
    raise err


def cached(name, fn):
    p = os.path.join(CACHE, name)
    if os.path.exists(p):
        return json.load(open(p))
    v = fn()
    json.dump(v, open(p, "w"))
    return v


def esearch(term, retmax=2000, retstart=0):
    for i in range(5):
        t = post(EU + "esearch.fcgi", {"db": "pubmed", "term": term, "retmax": retmax, "retstart": retstart, "retmode": "json"})
        r = json.loads(t).get("esearchresult", {})
        if "count" in r:
            return int(r["count"]), r["idlist"]
        print("esearch error, retrying:", t[:200], flush=True)
        time.sleep(5 * (i + 1))
    raise RuntimeError(t[:300])


def pool():
    """{disease|year: [count, ids (first 2,000)]}, saved after each disease"""
    p = os.path.join(CACHE, "pool.json")
    out = json.load(open(p)) if os.path.exists(p) else {}
    for lab, _, q in diseases():
        if f"{lab}|2025" in out:
            continue
        for y in range(2021, 2026):
            out[f"{lab}|{y}"] = esearch(f"({q}) AND {y}[edat]")
        json.dump(out, open(p, "w"))
        print("pool", lab, flush=True)
    return out


def general_sample(P, rng):
    # strata: disease-year. Papers in several searches can be drawn twice; duplicates are dropped.
    keys = sorted(P)
    tot = sum(P[k][0] for k in keys)
    out = []
    for k in keys:
        n, ids = P[k]
        m = round(N_GENERAL * n / tot)
        if m and ids:
            out += rng.sample(ids, min(m, len(ids)))
    return sorted(set(out))


def target_sample(P, rng):
    def f():
        out = {}
        keys = sorted(P)
        w = [P[k][0] for k in keys]
        qs = {lab: q for lab, _, q in diseases()}
        for code, (_, _, cq) in C.items():
            got = set()
            tries = 0
            while len(got) < N_TARGET and tries < 80:
                tries += 1
                k = rng.choices(keys, w)[0]
                lab, y = k.split("|")
                n, ids = esearch(f"({qs[lab]}) AND {y}[edat] AND {cq}", retmax=200)
                got.update(rng.sample(ids, min(3, len(ids))))
            out[code] = sorted(got)[:N_TARGET]
            print("target", code, len(out[code]), flush=True)
        return out
    return cached("target.json", f)


def affiliations(pmids):
    p = os.path.join(CACHE, "affs.json")
    have = json.load(open(p)) if os.path.exists(p) else {}
    need = [x for x in pmids if x not in have]
    for i in range(0, len(need), 200):
        xml = post(EU + "efetch.fcgi", {"db": "pubmed", "id": ",".join(need[i:i + 200]), "retmode": "xml"})
        for art in xml.split("<PubmedArticle>")[1:]:
            pm = re.search(r"<PMID[^>]*>(\d+)</PMID>", art).group(1)
            authors = re.findall(r"<Author[ >].*?</Author>", art, re.S)
            have[pm] = [[re.sub(r"<[^>]+>", "", a) for a in re.findall(r"<Affiliation>(.*?)</Affiliation>", au, re.S)]
                        for au in authors]
        json.dump(have, open(p, "w"))
    return have


def openalex(pmids):
    p = os.path.join(CACHE, "openalex.json")
    have = json.load(open(p)) if os.path.exists(p) else {}
    need = [x for x in pmids if x not in have]
    for i in range(0, len(need), 50):
        batch = need[i:i + 50]
        q = {"filter": "pmid:" + "|".join(batch), "per_page": 100, "select": "ids,authorships"}
        for k in range(6):
            try:
                r = json.loads(urllib.request.urlopen("https://api.openalex.org/works?" + urllib.parse.urlencode(q),
                                                      timeout=120).read().decode())
                break
            except Exception:
                time.sleep(2 ** k)
        else:
            raise RuntimeError("OpenAlex")
        for w in r["results"]:
            pm = (w.get("ids") or {}).get("pmid", "").rsplit("/", 1)[-1]
            if pm:
                have[pm] = [{"c": a.get("countries") or [],
                             "ic": [i.get("country_code") for i in a.get("institutions") or []],
                             "raw": a.get("raw_affiliation_strings") or []} for a in w.get("authorships") or []]
        for pm in batch:
            have.setdefault(pm, None)   # not found in OpenAlex
        json.dump(have, open(p, "w"))
        time.sleep(0.15)
    return have


def pubmed_matches(pmids):
    """{code: set of pmids the filter matches}"""
    p = os.path.join(CACHE, "matches.json")
    have = json.load(open(p)) if os.path.exists(p) else {}
    key = str(len(pmids))
    out = {}
    for code, (_, _, cq) in C.items():
        k = code + "|" + cq
        if k in have and have[k][0] == key:
            out[code] = set(have[k][1])
            continue
        hits = []
        for i in range(0, len(pmids), 400):
            chunk = pmids[i:i + 400]
            _, ids = esearch(f"({cq}) AND (" + " OR ".join(f"{x}[pmid]" for x in chunk) + ")", retmax=1000)
            hits += ids
        have[k] = [key, sorted(set(hits))]
        out[code] = set(hits)
        json.dump(have, open(p, "w"))
        print("matched", code, len(hits), flush=True)
    return out


# For papers the filter matches but OpenAlex does not place in the country: a PubMed address that ends with the
# country (addresses end with the country, so "Denmark Hill, London" or "Beth Israel ..., Boston" do not count).
END = {"US": "USA|United States(?: of America)?|U\\.S\\.A|" + "|".join(STATES), "GB": "UK|U\\.K|United Kingdom|England|Scotland|Wales|Northern Ireland|GBR",
       "DE": "Germany|Deutschland", "CN": "China|Hong Kong|Macau|Macao", "JP": "Japan|JPN", "FR": "France", "IT": "Italy|Italia",
       "CA": "Canada", "AU": "Australia", "ES": "Spain|España|Espana", "NL": "Netherlands", "KR": "Korea", "IN": "India|IND",
       "BR": "Brazil|Brasil", "SE": "Sweden", "CH": "Switzerland|Suisse|Schweiz", "BE": "Belgium|Belgique", "NO": "Norway",
       "DK": "Denmark", "PL": "Poland|Polska", "IL": "Israel", "IE": "Ireland", "NZ": "New Zealand", "FI": "Finland",
       "AT": "Austria|Österreich"}


def address_ends(aff, code):
    s = re.sub(r"(Electronic address:)?\s*\S+@\S+", "", html.unescape(aff))
    pat = re.compile(r"(?:^|[\s,(])(?:" + END[code] + r")\)?\W*\d*$", 0 if code in ("GB", "IN", "JP") else re.I)
    return any(pat.search(part.strip(" .,")) for part in re.split(r";\s*", s))


def oa_countries(rec):
    """Countries of a paper in OpenAlex: institution countries of all authors (GB as GB, HK/MO folded into CN)."""
    s = set()
    for a in rec:
        for c in a["c"] + [x for x in a["ic"] if x]:
            s.add({"HK": "CN", "MO": "CN"}.get(c, c))
    return s


if __name__ == "__main__":
    rng = random.Random(SEED)
    P = pool()
    G = general_sample(P, rng)
    T = target_sample(P, rng)
    allp = sorted(set(G) | {x for v in T.values() for x in v})
    print(len(G), "general,", len(allp), "in all", flush=True)
    A = affiliations(allp)
    O = openalex(allp)
    M = pubmed_matches(allp)
    # Papers usable for the check: OpenAlex has them and gives at least one country
    ok = [p for p in allp if O.get(p) and oa_countries(O[p])]
    rows, dis = [], []
    Gs = set(G) & set(ok)
    for code, (name, _, _) in C.items():
        truth = {p for p in ok if code in oa_countries(O[p])}
        # recall: general sample, papers OpenAlex places in the country
        tg = truth & Gs
        rec = len(tg & M[code]) / len(tg) if tg else float("nan")
        # precision: targeted sample (papers the filter matched)
        tt = [p for p in T[code] if p in ok and p in M[code]]   # samples drawn before a filter change: only what it still matches
        prec = sum(p in truth for p in tt) / len(tt) if tt else float("nan")
        checked = [p for p in tt if p in truth or any(address_ends(x, code) for a in A.get(p, []) for x in a)]
        prec_c = len(checked) / len(tt) if tt else float("nan")
        # general sample precision too
        mg = M[code] & Gs
        prec_g = len(mg & truth) / len(mg) if mg else float("nan")
        rows.append({"code": code, "country": name, "general_openalex_n": len(tg), "recall": round(rec, 3),
                     "general_filter_n": len(mg), "precision_general": round(prec_g, 3),
                     "target_n": len(tt), "precision_target": round(prec, 3), "precision_target_checked": round(prec_c, 3),
                     "filter_vs_openalex_ratio": round(len(mg) / len(tg), 3) if tg else ""})
        for p in sorted((tg - M[code]))[:15]:
            dis.append((code, "missed", p))
        for p in [p for p in tt if p not in checked][:15]:
            dis.append((code, "extra", p))
    today = datetime.date.today().isoformat()
    with open(os.path.join(HERE, f"term_test_{today}.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    with open(os.path.join(CACHE, "disagreements.txt"), "w") as f:
        for code, kind, p in dis:
            f.write(f"\n=== {code} {kind} {p}  OpenAlex: {sorted(oa_countries(O[p]))}\n")
            for a in A.get(p, []):
                for s in a:
                    f.write("   " + s[:220] + "\n")
    for r in rows:
        print(r)
    print(len(ok), "of", len(allp), "papers have an OpenAlex country")
