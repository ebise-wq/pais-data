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

Run from the repo root: python3 -I expanded/fetch_per_year.py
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
        rows += [{"disease": lab, "year": y, "papers": got[str(y)], "trials": wt.get(y, ""), "trials_raw": raw.get(y, "")}
                 for y in YEARS]
        print(f"{lab:45s} papers 2025 {got['2025']:6d}  trials 2025 {wt.get(2025, '-')}", flush=True)
    out = os.path.join(HERE, f"per_year_{DATE}.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["disease", "year", "papers", "trials", "trials_raw"]); w.writeheader(); w.writerows(rows)
    print("Wrote", out)


if __name__ == "__main__":
    main()
