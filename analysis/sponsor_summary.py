"""Summarise clinicaltrials/sponsor_trials_<date>.csv: commercial vs non-commercial drug trials.

Run from repo root:
    python3 -I analysis/sponsor_summary.py clinicaltrials/sponsor_trials_2026-12-18.csv clinicaltrials/sponsor_trials_2026-11-25.csv
The first file (the 176-disease comparison, weighted trials) gives analysis/sponsor_by_disease_2021-2025.csv; the
second (the pull of 25 Nov 2026, NCT ids of 8 Nov for long COVID and ME/CFS) gives analysis/sponsor_by_year_2020-2026.csv
for the per-year drug trial charts, as before. Trials with a "weight" column count with that weight (sums, shares and
per-year figures); the trial counts are also given unweighted.
"""
import csv, re, statistics, sys, collections
src, src_years = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else sys.argv[1]


def load(path):
    R = list(csv.DictReader(open(path)))
    for r in R:
        r["start_year"] = int(r["start_year"]); r["commercial"] = int(r["commercial"])
        r["industry_collaborator"] = int(r["industry_collaborator"])
        r["w"] = float(r.get("weight") or 1)
    return R


R, RY = load(src), load(src_years)
# Large pharma: top 20 drug companies by 2024 revenue, matched on lead sponsor name (incl. main subsidiaries).
BIG = re.compile(r"Pfizer|Johnson ?& ?Johnson|Janssen|Roche|Genentech|Chugai|Merck Sharp|\bMSD\b|AbbVie|Allergan|"
                 r"AstraZeneca|MedImmune|Alexion|Novartis|Sandoz|Bristol|Celgene|Eli Lilly|Lilly|Sanofi|Genzyme|"
                 r"Novo Nordisk|GlaxoSmithKline|\bGSK\b|ViiV|Amgen|Takeda|Shire|Boehringer|Gilead|Kite|Bayer|"
                 r"Teva|Regeneron|Vertex|Moderna|Astellas|Daiichi", re.I)
for r in R:
    r["large_pharma"] = int(r["commercial"] and bool(BIG.search(r["lead_sponsor"])))
W = lambda xs: round(sum(r["w"] for r in xs), 2)

diseases = list(dict.fromkeys(r["disease"] for r in R))
out = []
for d in diseases:
    x = [r for r in R if r["disease"] == d and 2021 <= r["start_year"] <= 2025]
    n = W(x); c = W([r for r in x if r["commercial"]])
    out.append({"disease": d, "group": x[0]["group"] if x else "", "dalys": R[[r["disease"] for r in R].index(d)]["dalys"],
                "drug_trials_2021_2025": n, "commercial": c, "non_commercial": round(n - c, 2),
                "commercial_share": round(c / n, 3) if n else "",
                "non_commercial_with_industry_collaborator": W([r for r in x if not r["commercial"] and r["industry_collaborator"]]),
                "large_pharma_led": W([r for r in x if r["large_pharma"]]),
                "commercial_per_year": round(c / 5, 2), "non_commercial_per_year": round((n - c) / 5, 2),
                "drug_trials_unweighted": len(x), "commercial_unweighted": sum(r["commercial"] for r in x)})
with open("analysis/sponsor_by_disease_2021-2025.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=out[0].keys()); w.writeheader(); w.writerows(out)

yr = []
for d in dict.fromkeys(r["disease"] for r in RY):
    for y in range(2020, 2027):
        x = [r for r in RY if r["disease"] == d and r["start_year"] == y]
        yr.append({"disease": d, "year": y, "drug_trials": len(x), "commercial": sum(r["commercial"] for r in x)})
with open("analysis/sponsor_by_year_2020-2026.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=yr[0].keys()); w.writeheader(); w.writerows(yr)

print(f"{'disease':30s} {'grp':10s} {'DALYs':>5s} {'n':>7s} {'comm':>7s} {'share':>6s} {'big':>6s} {'comm/yr':>8s} {'non/yr':>7s}")
for o in sorted(out, key=lambda o: -(o["commercial_share"] or 0)):
    print(f"{o['disease'][:30]:30s} {o['group'][:10]:10s} {float(o['dalys'])/1e6:5.1f} {o['drug_trials_2021_2025']:7.1f} {o['commercial']:7.1f} "
          f"{o['commercial_share']:6.0%} {o['large_pharma_led']:6.1f} {o['commercial_per_year']:8.1f} {o['non_commercial_per_year']:7.1f}")
comp = [o for o in out if o["disease"] not in ("Long COVID", "ME/CFS")]
for lab, sub in [(f"all {len(comp)}", comp), ("non-cancer", [o for o in comp if o["group"] != "Cancer"]),
                 ("NCD non-cancer", [o for o in comp if o["group"] == "NCD"])]:
    print(lab, "median share", round(statistics.median(o["commercial_share"] for o in sub), 2),
          "median comm/yr", statistics.median(o["commercial_per_year"] for o in sub),
          "median noncomm/yr", statistics.median(o["non_commercial_per_year"] for o in sub),
          "pooled share", round(sum(o["commercial"] for o in sub) / sum(o["drug_trials_2021_2025"] for o in sub), 2))
# Year trend in commercial share, pooled comparators
for lab, keep in [("comparators", lambda d: d not in ("Long COVID", "ME/CFS")),
                  ("non-cancer comps", lambda d: d not in ("Long COVID", "ME/CFS") and [o for o in out if o["disease"] == d][0]["group"] != "Cancer")]:
    print(lab, [(y, round(sum(r["w"] for r in R if r["commercial"] and keep(r["disease"]) and r["start_year"] == y) /
                       max(1e-9, sum(r["w"] for r in R if keep(r["disease"]) and r["start_year"] == y)), 2)) for y in range(2021, 2026)])
