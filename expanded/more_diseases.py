"""Does the ME/CFS shortfall change when every named GBD disease is included? (user's request, 2026-12-17)

The 56 causes in diseases_more.py (rule at its top) are added to the 120 of the interactive charts, and the trends,
shortfalls, 90% ranges and ranks are recomputed with exactly the method of shortfalls.py (same seed, same draws).

Run from the repo root:
  python3 -I expanded/more_diseases.py --fetch [name ...]   PubMed and ClinicalTrials.gov counts -> more_counts_<date>.csv
  python3 -I expanded/more_diseases.py           comparison -> more_diseases_2021-2025.csv and the numbers for the README
Counts are raw (no cleaning), like the counts in the interactive charts.
"""
import csv, datetime, glob, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from diseases_more import M

YEARS = list(range(2021, 2026))
SEED = 2558632273   # as in shortfalls.py
DRAWS = 4000
GBD_FILES = ["gbd/IHME-GBD_2023_DATA-08b3fc6f-1.csv", "gbd/IHME-GBD_2023_DATA-ff76c2f3-1.csv"]


def fetch(only=None):
    """Count every disease in M, or only the names given (merged into the newest counts file, whose rows for
    diseases no longer in M are dropped)."""
    from fetch import pubmed_count, trials_per_year
    rows = []
    for n, s in M.items():
        if only and n not in only:
            continue
        papers = {y: pubmed_count(f"({s['pm']}) AND {y}[edat]") for y in YEARS}
        raw, trials = trials_per_year(n, s)
        rows.append({"disease": n, "group": s["group"], "low_income": int(s["gh"]), "gbd_causes": "; ".join(s["gbd"]),
                     **{f"papers_{y}": papers[y] for y in YEARS}, **{f"trials_{y}": trials[y] for y in YEARS},
                     "ctg_raw_hits_2021_2025": raw, "pubmed_title_query": s["pm"], "ctg_query_cond": s["cond"],
                     "ctg_condition_regex": s["inc"], "ctg_exclude_regex": s["exc"] or ""})
        print(f"{n:40s} papers/yr {sum(papers.values()) / 5:9.1f}  trials/yr {sum(trials.values()) / 5:7.1f}  (raw {raw})",
              flush=True)
    if only:
        old = sorted(glob.glob(os.path.join(HERE, "more_counts_20??-??-??.csv")))[-1]
        new = {r["disease"]: r for r in rows}
        rows = [new.get(r["disease"], r) for r in csv.DictReader(open(old)) if r["disease"] in M]
        rows += [r for k, r in new.items() if k not in {x["disease"] for x in rows}]
    out = os.path.join(HERE, f"more_counts_{datetime.date.today().isoformat()}.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("wrote", out)


def fit(x, y):
    mx, my = x.mean(-1, keepdims=True), y.mean(-1, keepdims=True)
    b = ((x - mx) * (y - my)).sum(-1) / ((x - mx) ** 2).sum(-1)
    return my[..., 0] - b * mx[..., 0], b


def run(R, metric):
    """shortfalls.run() for any list of rows: point shortfall, p5, p95 per row against each reference set."""
    N = len(R)
    n = np.array([r[metric]["n"] for r in R], float)
    # A disease with no trials at all cannot sit on a log scale: it stays out of the trend, its shortfall is infinite
    # (it counts as further below than anything with trials).
    grp = np.array([r["kind"] != "c" for r in R])
    low = np.array([r["kind"] == "c" and r["gh"] for r in R]) & (n > 0)
    com = np.array([r["kind"] == "c" and not r["gh"] for r in R]) & (n > 0)
    d = np.array([r["d"] for r in R]); lo = np.array([r["lo"] for r in R]); hi = np.array([r["hi"] for r in R])
    sig = np.log(hi / lo) / (2 * np.where(grp, 1.6449, 1.96))
    rng = np.random.default_rng(SEED)
    x, y = np.log10(d), np.log10(np.where(n > 0, n, np.nan))
    dd = d[None, :] * np.exp(rng.normal(0, 1, (DRAWS, N)) * sig[None, :])
    nn = rng.gamma(n * 5 + 0.5, 1.0, (DRAWS, N)) / 5
    xs, ys = np.log10(dd), np.log10(np.maximum(nn, 1e-9))
    out = {}
    for name, m in {"common": com, "all": com | low, "own": low}.items():
        idx = np.where(m)[0]
        a, b = fit(x[idx], y[idx])
        B = idx[rng.integers(0, len(idx), (DRAWS, len(idx)))]
        aa, bb = fit(np.take_along_axis(xs, B, 1), np.take_along_axis(ys, B, 1))
        s = 10 ** (aa[:, None] + bb[:, None] * xs) / nn
        r2 = 1 - ((y[idx] - a - b * x[idx]) ** 2).sum() / ((y[idx] - y[idx].mean()) ** 2).sum()
        out[name] = {"a": float(a), "b": float(b), "r2": float(r2), "n": len(idx), "t": 10 ** (a + b * x),
                     "sf": np.where(n > 0, 10 ** (a + b * x) / np.maximum(n, 1e-12), np.inf), "p5": np.percentile(s, 5, 0), "p95": np.percentile(s, 95, 0)}
    return out, low


def rank(R, res, low, i, ref=None):
    """Rank of row i (1 = furthest below), among the diseases + row i; each disease against its own default trend
    (ref=None, as on the page) or every row against one trend."""
    pick = lambda j: ref or ("all" if R[j]["gh"] else "common")
    sf = np.array([res[pick(j)]["sf"][j] for j in range(len(R))])
    pool = np.array([r["kind"] == "c" for r in R]); pool[i] = False
    return 1 + int((sf[pool] > sf[i]).sum()), int(pool.sum()) + 1


def analyse():
    J = json.load(open(os.path.join(HERE, "burden_interactive_2021-2025.json")))
    R0 = J["rows"]
    gbd = {}
    for p in GBD_FILES:
        for r in csv.DictReader(open(p)):
            if r["measure_id"] == "2" and r["metric_id"] == "1" and r["year"] == "2023":
                gbd[r["cause_name"]] = tuple(float(r[k]) for k in ("val", "lower", "upper"))
    counts = sorted(glob.glob(os.path.join(HERE, "more_counts_20??-??-??.csv")))[-1]
    new = []
    for c in csv.DictReader(open(counts)):
        s = M[c["disease"]]
        v = [gbd[k] for k in s["gbd"]]
        new.append({"label": c["disease"], "short": c["disease"], "kind": "c", "cat": s["group"], "o13": False,
                    "gh": s["gh"], "d": sum(t[0] for t in v), "lo": sum(t[1] for t in v), "hi": sum(t[2] for t in v),
                    "papers": {"n": sum(int(c[f"papers_{y}"]) for y in YEARS) / 5},
                    "trials": {"n": sum(int(c[f"trials_{y}"]) for y in YEARS) / 5}})
    R1 = R0 + new
    me0 = [r["short"] for r in R0].index("All ME/CFS")
    sets = {"120": R0, f"{120 + len(new)}": R1}
    summary, table = [], {r["label"]: {} for r in new}
    for metric in ("papers", "trials"):
        for sname, R in sets.items():
            res, low = run(R, metric)
            for ref in ("common", "all"):
                o = res[ref]
                rk, of = rank(R, res, low, me0, ref if ref == "all" else None)
                summary.append({"metric": metric, "diseases": sname, "trend": ref, "trend_n": o["n"],
                                "slope": round(o["b"], 3), "r2": round(o["r2"], 3),
                                "mecfs_shortfall": round(float(o["sf"][me0]), 1), "p5": round(float(o["p5"][me0]), 1),
                                "p95": round(float(o["p95"][me0]), 1), "rank": rk, "of": of})
            if R is R1:
                for j, r in enumerate(R1[len(R0):], len(R0)):
                    ref = "all" if r["gh"] else "common"
                    rk, of = rank(R1, res, low, j)
                    table[r["label"]].update({f"{metric}_per_year": r[metric]["n"],
                                              f"{metric}_trend": round(float(res[ref]["t"][j]), 1),
                                              f"{metric}_shortfall": round(float(res[ref]["sf"][j]), 2),
                                              f"{metric}_rank": rk})
    with open(os.path.join(HERE, "more_diseases_2021-2025.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["part", "label", "group", "low_income", "gbd_causes", "dalys", "dalys_low", "dalys_high",
                    "papers_per_year", "papers_trend", "papers_shortfall", "papers_rank",
                    "trials_per_year", "trials_trend", "trials_shortfall", "trials_rank"])
        for r in new:
            t = table[r["label"]]
            w.writerow(["added disease", r["label"], r["cat"], int(r["gh"]), "; ".join(M[r["label"]]["gbd"]),
                        round(r["d"]), round(r["lo"]), round(r["hi"]),
                        t["papers_per_year"], t["papers_trend"], t["papers_shortfall"], t["papers_rank"],
                        t["trials_per_year"], t["trials_trend"], t["trials_shortfall"], t["trials_rank"]])
        w.writerow([])
        w.writerow(["part", "metric", "diseases", "trend", "trend_n", "slope", "r2", "mecfs_shortfall", "p5", "p95",
                    "rank", "of"])
        for s in summary:
            w.writerow(["All ME/CFS"] + list(s.values()))
    for s in summary:
        print(s)


if __name__ == "__main__":
    fetch(sys.argv[sys.argv.index("--fetch") + 1:]) if "--fetch" in sys.argv else analyse()
