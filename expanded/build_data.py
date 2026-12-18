"""Build the rows of the burden vs research interactive for every named GBD disease (the site's switch from 120 to
176 diseases; user's decision of 2026-12-17).

Which diseases (176, plus the four ME/CFS and long COVID groups):
- the 13 original comparators (searches in ../pubmed/queries_2026-11-08.csv and ../clinicaltrials/fetch_counts.py),
- the 107 of diseases.py (D minus low back pain, neck pain, conduct disorder and tension-type headache; the last two
  now come from diseases_more.py, where they passed the search check),
- the 56 of diseases_more.py (M: every named GBD cause left, after the papers search check; rule 3 there).
Since 2026-12-18, correct() (match check, option C) leaves out hypertensive heart disease, SIDS and pressure ulcers
(rule 7) and adds research filed under related terms: 173 diseases on the chart.

Counts, all pulled on one date, for 2021-2025 (per year = 5-year total / 5):
- Papers: PubMed title searches by [edat] year, raw counts (as before).
- Trials: ClinicalTrials.gov interventional studies that started in 2021-2025, found by the condition search, counted
  with weights for every disease (the user's choice after the trials search check, trial_check.py): a trial whose
  brief title names the disease counts 1, otherwise the share of its listed conditions that match. The searches are
  the outcome of that check: wider searches for hypertensive heart disease, invasive non-typhoidal Salmonella and acute
  glomerulonephritis; the round 3 fixes for melanoma, invasive non-typhoidal Salmonella and conduct disorder; measles
  failed the check and has no trials figure (left out of the trials comparison only).
- ME/CFS and long COVID groups (burden: Rozendal, 2026. ME/CFS burden model, CCC, 2026, as before):
  All ME/CFS = the ME/CFS search; long COVID = the long COVID search; classic ME/CFS = ME/CFS papers that do not also
  name long COVID (ME/CFS AND long COVID taken off), and ME/CFS trials not also found by the long COVID search;
  long COVID + classic ME/CFS = both searches together (a trial counts 1 if its title names either, else the share of
  its conditions that match either).
Burden: GBD 2023 DALYs (all ages, both sexes, global), summed over each disease's causes, 95% UI.

Run from the repo root:
  python3 -I expanded/build_data.py     -> counts_all_<date>.csv and the input rows of burden_interactive_2021-2025.json
then python3 -I expanded/shortfalls.py   (trends, shortfalls, ranges, ranks).
PubMed counts are cached in cache/build_papers_<date>.json, trials in cache/trial_check/.
"""
import csv, datetime, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from diseases import D
from diseases_more import M
import trial_check as T

YEARS = list(range(2021, 2026))
DATE = os.environ.get("PULL_DATE", datetime.date.today().isoformat())
JSON = os.path.join(HERE, "burden_interactive_2021-2025.json")
GBD_FILES = ["gbd/IHME-GBD_2023_DATA-08b3fc6f-1.csv", "gbd/IHME-GBD_2023_DATA-ff76c2f3-1.csv"]
EXCLUDE = {"Low back pain", "Neck pain", "Conduct disorder", "Tension-type headache"}  # last two: taken from M

# label -> (name in ../pubmed and ../clinicaltrials, GBD causes)
ORIG = {
    "Bipolar disorder": ("Bipolar disorder", ["Bipolar disorder"]),
    "Schizophrenia": ("Schizophrenia", ["Schizophrenia"]),
    "Endometriosis": ("Endometriosis", ["Endometriosis"]),
    "ALS / motor neuron disease": ("ALS (rare ref.)", ["Motor neuron disease"]),
    "Type 1 diabetes": ("Type 1 diabetes", ["Diabetes mellitus type 1"]),
    "Ulcerative colitis": ("Ulcerative colitis", ["Ulcerative colitis"]),
    "HIV/AIDS": ("HIV", ["HIV/AIDS"]),
    "Epilepsy": ("Epilepsy", ["Idiopathic epilepsy"]),
    "Rheumatoid arthritis": ("Rheumatoid arthritis", ["Rheumatoid arthritis"]),
    "Psoriasis": ("Psoriasis", ["Psoriasis"]),
    "Crohn's disease": ("Crohn's disease", ["Crohn's disease"]),
    "Parkinson's disease": ("Parkinson's disease", ["Parkinson's disease"]),
    "Multiple sclerosis": ("Multiple sclerosis", ["Multiple sclerosis"]),
}
# outcome of trial_check.py
TRIALS_WIDE = {"Hypertensive heart disease", "Invasive non-typhoidal Salmonella", "Acute glomerulonephritis"}
TRIALS_NONE = {"Measles"}
# the four groups: label, short label, burden (median, 5th, 95th percentile; model v11.2, CCC, 2026)
GROUPS = [("Non-COVID (classic) ME/CFS", "Classic ME/CFS", (7.7e6, 3.2e6, 18.7e6)),
          ("All ME/CFS (classic + post-COVID)", "All ME/CFS", (17.5e6, 9.9e6, 31.7e6)),
          ("Long COVID, incl. post-COVID ME", "Long COVID", (19.8e6, 12.4e6, 31.7e6)),
          ("Long COVID + non-COVID ME/CFS", "Long COVID + classic ME/CFS", (28.3e6, 18.3e6, 44.7e6))]


def pubmed_queries():
    return {r["disease"]: r["title_query"] for r in csv.DictReader(open(os.path.join(REPO, "pubmed", "queries_2026-11-08.csv")))}


def diseases():
    """label -> spec with group, gh, gbd, pm, trial spec (cond, inc, exc, title_ok, title_exc), o13."""
    pq = pubmed_queries()
    out = {}
    for lab, (src, gbd) in ORIG.items():
        out[lab] = dict(group=None, gh=False, gbd=gbd, pm=pq[src], tr=T.orig(src), o13=True, src=src)
    for n, s in D.items():
        if n not in EXCLUDE:
            out[n] = dict(group=s["group"], gh=None, gbd=s["gbd"], pm=s["pm"], o13=False,
                          tr=dict(cond=s["cond"], inc=s["inc"], exc=s["exc"], title_ok=False))
    for n, s in M.items():
        out[n] = dict(group=s["group"], gh=s["gh"], gbd=s["gbd"], pm=s["pm"], o13=False,
                      tr={**dict(cond=s["cond"], inc=s["inc"], exc=s["exc"], title_ok=False), **T.FIX.get(n, {})})
    return out


# ---------- counting
PCACHE = os.path.join(HERE, "cache", f"build_papers_{DATE}.json")


def papers(key, q, cache):
    if key not in cache:
        from fetch import pubmed_count
        cache[key] = [pubmed_count(f"({q}) AND {y}[edat]") for y in YEARS]
        json.dump(cache, open(PCACHE, "w"))
    return cache[key]


def nct(s):
    return s["protocolSection"]["identificationModule"]["nctId"]


def year(s):
    return int(s["protocolSection"]["statusModule"]["startDateStruct"]["date"][:4])


def trial_weights(name, sp, wide=False):
    """NCT id -> (start year, weight) of every trial counted for the disease."""
    if wide:
        byid, base, wider = T.sets(name, sp)
        both = f"(?:{sp['inc']})|(?:{T.WIDE[name]})"
        return {k: (year(byid[k]), T.weight(byid[k], sp["inc"] if k in base else both, sp["exc"])) for k in wider}
    te = re.compile(sp["title_exc"], re.I) if sp.get("title_exc") else None
    out = {}
    for s in T.fetch(name, "cond", sp["cond"]):
        if T.in_range(s) and T.base_keep(s, sp) and not (te and te.search(T.parts(s)["brief"])):
            out[nct(s)] = (year(s), T.weight(s, sp["inc"], sp["exc"]))
    return out


def per_year(W):
    return [round(sum(w for y, w in W.values() if y == yr), 4) for yr in YEARS]


def gbd_burden():
    g = {}
    for p in GBD_FILES:
        for r in csv.DictReader(open(os.path.join(REPO, p))):
            if r["measure_id"] == "2" and r["metric_id"] == "1" and r["year"] == "2023":
                g[r["cause_name"]] = tuple(float(r[k]) for k in ("val", "lower", "upper"))
    return g


def build():
    S = diseases()
    pc = json.load(open(PCACHE)) if os.path.exists(PCACHE) else {}
    g = gbd_burden()
    old = {r["label"]: r for r in json.load(open(JSON))["rows"]}
    rows, table = [], []
    for lab, s in S.items():
        p = papers(lab, s["pm"], pc)
        if lab in TRIALS_NONE:
            t, ntr = None, ""
        else:
            name = s.get("src", lab)
            W = trial_weights(name, s["tr"], wide=lab in TRIALS_WIDE)
            t, ntr = per_year(W), len(W)
        v = [g[c] for c in s["gbd"]]
        d, lo, hi = (sum(x[i] for x in v) for i in range(3))
        cat = s["group"] or old[lab]["cat"]
        gh = old[lab]["gh"] if s["gh"] is None else s["gh"]   # D's flag was set in the earlier table (the JSON)
        rows.append({"label": lab, "short": lab, "kind": "c", "cat": cat, "o13": s["o13"], "gh": gh,
                     "d": round(d), "lo": round(lo), "hi": round(hi),
                     "papers": {"n": round(sum(p) / 5, 2)}, "trials": {"n": None if t is None else round(sum(t) / 5, 2)}})
        table.append([lab, cat, int(gh), "; ".join(s["gbd"]), round(d), round(lo), round(hi), *p,
                      *(t if t else [""] * 5), ntr])
        print(f"{lab:45s} papers/yr {sum(p) / 5:9.1f}  trials/yr {'-' if t is None else f'{sum(t) / 5:7.2f}'}", flush=True)
    # ME/CFS and long COVID
    pq = pubmed_queries()
    me, lc = papers("ME/CFS", pq["ME/CFS"], pc), papers("Long COVID", pq["Long COVID"], pc)
    ov = papers("ME/CFS AND long COVID", f"({pq['ME/CFS']}) AND ({pq['Long COVID']})", pc)
    sm, sl = T.orig("ME/CFS"), T.orig("Long COVID")
    wm, wl = trial_weights("ME/CFS", sm), trial_weights("Long COVID", sl)
    both = dict(sm, inc=f"(?:{sm['inc']})|(?:{sl['inc']})")
    union = {}
    for name in ("ME/CFS", "Long COVID"):
        for s in T.fetch(name, "cond", T.orig(name)["cond"]):
            k = nct(s)
            if k in wm or k in wl:
                union[k] = (year(s), T.weight(s, both["inc"], None))
    cnt = {"Classic ME/CFS": ([a - b for a, b in zip(me, ov)], {k: v for k, v in wm.items() if k not in wl}),
           "All ME/CFS": (me, wm), "Long COVID": (lc, wl),
           "Long COVID + classic ME/CFS": ([a + b - c for a, b, c in zip(me, lc, ov)], union)}
    for lab, short, (d, lo, hi) in GROUPS:
        p, W = cnt[short]
        t = per_year(W)
        rows.append({"label": lab, "short": short, "kind": "g_", "cat": "ME/CFS or long COVID", "o13": False, "gh": False,
                     "d": d, "lo": lo, "hi": hi, "papers": {"n": round(sum(p) / 5, 2)}, "trials": {"n": round(sum(t) / 5, 2)}})
        table.append([lab, "ME/CFS or long COVID", 0, "Rozendal, 2026. ME/CFS burden model.", d, lo, hi, *p, *t, len(W)])
        print(f"{lab:45s} papers/yr {sum(p) / 5:9.1f}  trials/yr {sum(t) / 5:7.2f}")
    print("ME/CFS AND long COVID papers per year:", ov)
    # order: the earlier rows keep their place (the page's country tables follow the row order), new ones after them
    pos = {lab: i for i, lab in enumerate(old)}
    rows.sort(key=lambda r: (r["kind"] != "c", pos.get(r["label"], len(pos)), -r["d"]))
    J = json.load(open(JSON))
    J["rows"] = rows
    J["ncomp"] = sum(r["kind"] == "c" for r in rows)
    json.dump(J, open(JSON, "w"), ensure_ascii=False, separators=(",", ":"))
    correct()
    with open(os.path.join(HERE, f"counts_all_{DATE}.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["disease", "group", "low_income", "gbd_causes", "dalys_2023", "dalys_low", "dalys_high",
                    *[f"papers_{y}" for y in YEARS], *[f"trials_weighted_{y}" for y in YEARS], "trials_counted"])
        w.writerows(table)
    print(len(rows), "rows;", J["ncomp"], "diseases")


CORR = os.path.join(HERE, "match_corrections_2026-12-18.json")


def correct():
    """Match check (match_check.py, option C chosen by the user on 2026-12-18): drop the rule 7 causes, and add to each
    corrected row's count the weighted papers or trials of its related fields. n = own search + x; n0 = own search.
    Rows of rule 8 get "fix" (the cheap proven measure; shown as "A fix exists"). Safe to run again: it starts from n0."""
    import match_check as MC
    C = json.load(open(CORR))
    J = json.load(open(JSON))
    J["rows"] = [r for r in J["rows"] if r["label"] not in C["exclude"]]
    for r in J["rows"]:
        r.pop("fix", None)
        if r["label"] in C["fix"]:
            r["fix"] = C["fix"][r["label"]]
        for m in ("papers", "trials"):
            n0 = r[m].get("n0", r[m]["n"])
            c = C["rows"].get(r["label"], {}).get(m)
            if n0 is None or not c:
                r[m] = {"n": n0}
                continue
            x = MC.extra(c)
            r[m] = {"n": round(n0 + x, 2), "n0": n0, "x": round(x, 2)}
    J["ncomp"] = sum(r["kind"] == "c" for r in J["rows"])
    json.dump(J, open(JSON, "w"), ensure_ascii=False, separators=(",", ":"))
    print(len(J["rows"]), "rows after the match check;", sum("x" in r[m] for r in J["rows"] for m in ("papers", "trials")),
          "counts corrected")


if __name__ == "__main__":
    if "--correct" in sys.argv:
        correct()
    else:
        build()
