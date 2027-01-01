"""PubMed papers and ClinicalTrials.gov interventional trials per year, 1996-2025, for the per-year chart: every disease
of the burden vs research chart (176, as built by build_data.py), ME/CFS, long COVID, and nine conditions without a GBD
burden estimate (celiac disease, lupus, fibromyalgia, POTS, irritable bowel syndrome, Sjogren's, Gulf War illness,
post-treatment Lyme, cystic fibrosis; searches in ../clinicaltrials/fetch_counts.py and ../pubmed/).

Same searches and counting as the 2021-2025 chart (build_data.py), for every year from 1996:
- papers: PubMed title search by [edat] year;
- trials: weighted (a trial whose brief title names the disease counts 1, otherwise the share of its listed conditions
  that match), by start year, with the searches the trials check chose (wider for hypertensive heart disease, invasive
  non-typhoidal Salmonella and acute glomerulonephritis; fixes for melanoma, iNTS and conduct disorder). Measles has no
  trials figure (it failed the check). trials_raw is the unweighted count, for reference.
The 2021-2025 rows add up to the counts in counts_all_<date>.csv when both are pulled on the same date.
Since 2026-12-18 (match check, option C): papers and trials include the related topics each disease gets on the
2021-2025 chart, counted per year and weighted by the share of the 2021-2025 sample about the disease (so earlier
years assume the same share); papers_related and trials_related give that part. The three causes left out by rule 7
(hypertensive heart disease, sudden infant death syndrome, pressure ulcers) are left out here too. The related counts
were pulled on 2026-12-18 into the 2026-12-17 caches (PULL_DATE=2026-12-17).

Run from the repo root: python3 -I expanded/fetch_per_year.py
Drug trials (2026-12-25, user's request; the chart's trials view shows these): python3 -I expanded/fetch_per_year.py
--drug <per_year csv> pulls the trials again (own cache, today's date) and adds to that table trials_drug (weighted, incl.
related topics), trials_drug_raw and trials_drug_related. Drug trial = interventional with a DRUG, BIOLOGICAL or GENETIC
intervention, as in ../clinicaltrials/. Related topics: only their drug trials, weighted by the mean label of the drug
trials in the hand-labelled sample, or of the whole sample when it has fewer than 10 drug trials (set before counting).
It also recounts all trials and prints how far they are from the table's trials column.
Writes expanded/per_year_<date>.csv (one row per disease and year). ClinicalTrials.gov pages are cached in
expanded/cache/per_year_<date>/ and PubMed counts in expanded/cache/pubmed_per_year_<date>.json (not committed).
Until 2026-12-17 this script counted only the 111 causes of diseases.py, with raw trial counts (per_year_2026-11-26.csv).
"""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_data as B
import trial_check as T
from fetch import pubmed_count

YEARS = list(range(1996, 2026))
HERE = os.path.dirname(os.path.abspath(__file__))
DATE = B.DATE
PM_CACHE = os.path.join(HERE, "cache", f"pubmed_per_year_{DATE}.json")
# every start date (trial_check's own filter keeps 2021-2025 only)
T.FILTER = "AREA[StudyType]INTERVENTIONAL"
T.CACHE = os.path.join(HERE, "cache", f"per_year_{DATE}")
T.YEARS = range(1996, 2026)
# conditions without a GBD burden estimate: name in ../clinicaltrials and ../pubmed -> label on the chart
OTHER = {"ME/CFS": "All ME/CFS (classic + post-COVID)", "Long COVID": "Long COVID, incl. post-COVID ME",
         "Celiac disease": "Celiac disease", "Systemic lupus": "Systemic lupus", "Fibromyalgia": "Fibromyalgia",
         "POTS": "POTS", "Irritable bowel syndrome": "Irritable bowel syndrome", "Sjogren's": "Sjogren's",
         "Gulf War illness": "Gulf War illness", "Post-treatment Lyme": "Post-treatment Lyme",
         "Cystic fibrosis (rare ref.)": "Cystic fibrosis"}


import match_check as MC
CORR = json.load(open(MC.CORR))
MC_NAME = {v: k for k, v in MC.GROUP_ROW.items()}   # chart row -> name in match_check's lists


DRUG = {"DRUG", "BIOLOGICAL", "GENETIC"}


def is_drug(s):
    iv = s["protocolSection"].get("armsInterventionsModule", {}).get("interventions", [])
    return bool({i.get("type") for i in iv} & DRUG)


def related(lab, pm, own_ids, papers=True, means=None, keep=None):
    """Match check, per year: the related topics of this row (papers by [edat] year, trials by start year, minus the
    row's own trials), each weighted by the mean label of its 2021-2025 sample; overlaps scaled by the first topic's
    count that year. Returns ({year: papers}, {year: trials}); empty when the row has no correction. With papers=False
    only the trials dict; means replaces the sample means, keep filters the trials (both for drug trials)."""
    c = CORR["rows"].get(lab, {})
    rp, rt = {}, {}
    if "papers" in c and papers:
        fs, mean = c["papers"]["fields"], [sum(f["v"]) / len(f["v"]) for f in c["papers"]["fields"]]
        cnt = []
        for f in fs:
            got = pm.setdefault("related|" + lab + "|" + f["name"], {})
            for y in YEARS:
                if str(y) not in got:
                    got[str(y)] = pubmed_count(f"({f['q']}) AND {y}[edat]")
            cnt.append({y: got[str(y)] for y in YEARS})
        json.dump(pm, open(PM_CACHE, "w"))
        for y in YEARS:
            x = sum(k[y] * m for k, m in zip(cnt, mean))
            for o, a, b in c["papers"]["overlap"]:
                avg = sum(cnt[a][yy] for yy in range(2021, 2026)) / 5
                x -= o * (cnt[a][y] / avg if avg else 0) * (mean[a] + mean[b]) / 2
            rp[y] = max(x, 0)
    if "trials" in c:
        name = MC_NAME.get(lab, lab)
        if name == "Non-COVID (classic) ME/CFS" or lab not in MC_NAME and name not in MC.TFIELDS:
            return (rp, rt) if papers else rt
        fs, mean = c["trials"]["fields"], means or [sum(f["v"]) / len(f["v"]) for f in c["trials"]["fields"]]
        sets = []
        for f in fs:
            cond = next(t["cond"] for t in MC.TFIELDS[name] if t["name"] == f["name"])
            st = T.fetch("match_" + name + "_" + f["name"], "cond", cond)
            sets.append({B.nct(x): B.year(x) for x in st if B.nct(x) not in own_ids and (not keep or keep(x))
                         and x["protocolSection"]["statusModule"].get("startDateStruct")})   # no start date: no year
        for y in YEARS:
            per = [sum(1 for v in S.values() if v == y) for S in sets]
            x = sum(k * m for k, m in zip(per, mean))
            for i in range(len(sets)):
                for j in range(i + 1, len(sets)):
                    both = sum(1 for k, v in sets[i].items() if v == y and k in sets[j])
                    x -= both * (mean[i] + mean[j]) / 2
            rt[y] = max(x, 0)
    return (rp, rt) if papers else rt


def main():
    pm = json.load(open(PM_CACHE)) if os.path.exists(PM_CACHE) else {}
    pq = B.pubmed_queries()
    todo = [(lab, s["pm"], s.get("src", lab), s["tr"], lab) for lab, s in B.diseases().items()]
    todo += [(lab, pq[src], src, T.orig(src), src) for src, lab in OTHER.items()]
    rows = []
    for lab, q, name, sp, key in todo:
        got = pm.setdefault(lab, {})
        for y in YEARS:
            if str(y) not in got:
                got[str(y)] = pubmed_count(f"({q}) AND {y}[edat]")
        json.dump(pm, open(PM_CACHE, "w"))
        if lab in B.TRIALS_NONE:
            wt, raw = {}, {}
        else:
            W = B.trial_weights(name, sp, wide=lab in B.TRIALS_WIDE)
            wt = {y: round(sum(w for yy, w in W.values() if yy == y), 4) for y in YEARS}
            raw = {y: sum(1 for yy, _ in W.values() if yy == y) for y in YEARS}
        if lab in CORR["exclude"]:
            continue
        rp, rt = related(lab, pm, set(W) if wt else set())
        rows += [{"disease": lab, "year": y, "papers": round(got[str(y)] + rp.get(y, 0)),
                  "trials": "" if lab in B.TRIALS_NONE else round(wt.get(y, 0) + rt.get(y, 0), 4),
                  "trials_raw": raw.get(y, ""), "papers_related": round(rp[y], 1) if y in rp else "",
                  "trials_related": round(rt[y], 2) if y in rt else ""} for y in YEARS]
        print(f"{lab:45s} papers 2025 {got['2025']:6d}  trials 2025 {wt.get(2025, '-')}", flush=True)
    out = os.path.join(HERE, f"per_year_{DATE}.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["disease", "year", "papers", "trials", "trials_raw", "papers_related",
                                          "trials_related"]); w.writeheader(); w.writerows(rows)
    print("Wrote", out)


def sample_drug_flags():
    """NCT id -> is it a drug trial, for the hand-labelled trials of the match check."""
    ids = sorted({r["id"] for r in csv.DictReader(open(MC.SAMPLES)) if r["metric"] == "trials"})
    fn = os.path.join(T.CACHE, "sample_flags.json")
    if os.path.exists(fn):
        return json.load(open(fn))
    out = {}
    for i in range(0, len(ids), 100):
        d = T.get({"filter.ids": ",".join(ids[i:i + 100]), "pageSize": 100, "fields": T.FIELDS})
        out.update({B.nct(x): is_drug(x) for x in d["studies"]})
    json.dump(out, open(fn, "w"))
    return out


def add_drug(path):
    import datetime
    from concurrent.futures import ThreadPoolExecutor
    T.CACHE = os.path.join(HERE, "cache", f"per_year_drug_{datetime.date.today().isoformat()}")
    T.FIELDS += ",InterventionType"
    os.makedirs(T.CACHE, exist_ok=True)
    todo = [(lab, s.get("src", lab), s["tr"]) for lab, s in B.diseases().items()]
    todo += [(lab, src, T.orig(src)) for src, lab in OTHER.items()]
    todo = [t for t in todo if t[0] not in CORR["exclude"] and t[0] not in B.TRIALS_NONE]
    jobs = {}
    for lab, name, sp in todo:
        jobs[(name, "cond")] = sp["cond"]
        if lab in B.TRIALS_WIDE:
            jobs[(name, "term")] = T.WIDE_Q[name]
        mc = MC_NAME.get(lab, lab)
        for f in CORR["rows"].get(lab, {}).get("trials", {}).get("fields", []):
            c = [t["cond"] for t in MC.TFIELDS.get(mc, []) if t["name"] == f["name"]]
            if c:
                jobs[("match_" + mc + "_" + f["name"], "cond")] = c[0]
    with ThreadPoolExecutor(4) as ex:   # downloads only; the pages land in the cache
        list(ex.map(lambda j: len(T.fetch(j[0][0], j[0][1], j[1])), jobs.items()))
    flags = sample_drug_flags()
    samples = [r for r in csv.DictReader(open(MC.SAMPLES)) if r["label"] != "x" and r["metric"] == "trials"]
    rows = list(csv.DictReader(open(path)))
    new, check, shares = {}, [], []
    for lab, name, sp in todo:
        W = B.trial_weights(name, sp, wide=lab in B.TRIALS_WIDE)
        st = {B.nct(x): x for x in T.fetch(name, "cond", sp["cond"])}
        if lab in B.TRIALS_WIDE:
            st.update({B.nct(x): x for x in T.fetch(name, "term", T.WIDE_Q[name])})
        dr = {k: v for k, v in W.items() if is_drug(st[k])}
        full = related(lab, {}, set(W), papers=False)
        mc, means = MC_NAME.get(lab, lab), []
        for f in CORR["rows"].get(lab, {}).get("trials", {}).get("fields", []):
            items = [r for r in samples if r["field"] == f["name"] and mc in r["diseases"].split("; ")]
            if len(items) != len(f["v"]):   # only the group rows that related() skips
                assert lab in MC_NAME, lab
                means = None
                break
            d = [v for v, r in zip(f["v"], items) if flags.get(r["id"])]
            use = d if len(d) >= 10 else f["v"]
            means.append(sum(use) / len(use))
            shares.append((lab, f["name"], round(sum(f["v"]) / len(f["v"]), 2), len(d), round(means[-1], 2)))
        rel = related(lab, {}, set(W), papers=False, means=means, keep=is_drug)
        for y in YEARS:
            w = sum(v for yy, v in dr.values() if yy == y)
            r = rel.get(y)
            new[lab, y] = {"trials_drug": round(w + (r or 0), 4), "trials_drug_raw": sum(1 for yy, _ in dr.values() if yy == y),
                           "trials_drug_related": "" if r is None else round(r, 2)}
        a = sum(v for yy, v in W.values()) + sum(full.values())
        b = sum(float(r["trials"] or 0) for r in rows if r["disease"] == lab)
        check.append((lab, round(b, 1), round(a, 1)))
    extra = ["trials_drug", "trials_drug_raw", "trials_drug_related"]
    for r in rows:
        r.update(new.get((r["disease"], int(r["year"])), dict.fromkeys(extra, "")))
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print("related topics (share in sample, drug trials in sample, share used):"); [print("  ", *s, sep=" | ") for s in shares]
    print("all trials, table vs now: total", round(sum(c[1] for c in check)), round(sum(c[2] for c in check)))
    for c in sorted(check, key=lambda c: -abs(c[2] / max(c[1], 1) - 1))[:12]:
        print("  ", *c, sep=" | ")
    print("rows without a drug figure:", sorted({r["disease"] for r in rows if r["trials_drug"] == ""}))


if __name__ == "__main__":
    if "--drug" in sys.argv:
        add_drug(sys.argv[sys.argv.index("--drug") + 1])
    else:
        main()
