"""Shortfalls, 90% ranges and ranks for the 120-disease interactive, with a trend per disease group.

Run from the repo root: python3 -I expanded/shortfalls.py [--check]
Reads and rewrites expanded/burden_interactive_2021-2025.json (the per-disease counts, burden and groups stay; the
derived fields are replaced).

Which trend each row is measured against (log10 count on log10 DALYs, least squares):
- ME/CFS and long COVID groups and the 90 "common worldwide" diseases: the trend of the 90 common worldwide
  diseases ("common" fit).
- The 30 "mainly low-income regions" diseases: the trend of all 120 ("all" fit).
These are the default fields (t, sf, p5, p95, rank). On the page every row is measured against the trend the reader
selects, so `ref` holds [trend, shortfall, p5, p95] against each of the three fits for every row ("own" = the 30
low-income diseases alone).

90% ranges: 4,000 draws, each with a bootstrap resample of the diseases behind the trend, every row's burden drawn
from a lognormal fitted to its interval (GBD 95% UI; ME/CFS model 90% range), and its count drawn from
Gamma(5-year count + 0.5) (counting noise). Ranks: 1 = furthest below its trend; the 120 and All ME/CFS among those 121, the other groups among the 120 + itself;
each disease measured against its own reference trend.

--check: also report the old method (one trend over all 120, no counting noise), which should reproduce the
earlier numbers (ME/CFS papers 10.3x, 7.5-14.5).
"""
import json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "burden_interactive_2021-2025.json")
SEED = 2558632273   # as before
DRAWS = 4000
Z = {"95": 1.96, "90": 1.6449}
METRICS = ("papers", "trials")

D = json.load(open(PATH))
R = D["rows"]
N = len(R)
grp = np.array([r["kind"] != "c" for r in R])               # ME/CFS and long COVID groups
low = np.array([r["kind"] == "c" and r["gh"] for r in R])    # mainly low-income regions
com = np.array([r["kind"] == "c" and not r["gh"] for r in R])
d = np.array([r["d"] for r in R]); lo = np.array([r["lo"] for r in R]); hi = np.array([r["hi"] for r in R])
sig = np.log(hi / lo) / (2 * np.where(grp, Z["90"], Z["95"]))
SETS = {"common": com, "all": com | low, "own": low}


def fit(x, y):
    mx, my = x.mean(-1, keepdims=True), y.mean(-1, keepdims=True)
    b = ((x - mx) * (y - my)).sum(-1) / ((x - mx) ** 2).sum(-1)
    a = my[..., 0] - b * mx[..., 0]
    return a, b


def run(metric, noise=True, single=False):
    """Point shortfall, p5, p95 and trend per row for each reference set."""
    rng = np.random.default_rng(SEED)
    n = np.array([r[metric]["n"] for r in R], float)      # per year
    cnt = n * 5
    x, y = np.log10(d), np.log10(n)
    out = {}
    # draws shared by all reference sets: burden and counts of every row
    dd = d[None, :] * np.exp(rng.normal(0, 1, (DRAWS, N)) * sig[None, :])
    nn = rng.gamma(cnt + 0.5, 1.0, (DRAWS, N)) / 5 if noise else np.broadcast_to(n, (DRAWS, N))
    xs, ys = np.log10(dd), np.log10(np.maximum(nn, 1e-9))
    for name, m in SETS.items():
        idx = np.where(m)[0]
        a, b = fit(x[idx], y[idx])
        trend = 10 ** (a + b * x)
        B = idx[rng.integers(0, len(idx), (DRAWS, len(idx)))]
        aa, bb = fit(np.take_along_axis(xs, B, 1), np.take_along_axis(ys, B, 1))
        s = 10 ** (aa[:, None] + bb[:, None] * xs) / nn
        r2 = 1 - ((y[idx] - a - b * x[idx]) ** 2).sum() / ((y[idx] - y[idx].mean()) ** 2).sum()
        out[name] = {"a": float(a), "b": float(b), "r2": float(r2), "t": trend, "sf": trend / n,
                     "p5": np.percentile(s, 5, 0), "p95": np.percentile(s, 95, 0)}
    return out


def ref_of(i):
    return "all" if low[i] else "common"


def ranks(res):
    """Rank of each row, each measured against its reference trend (as before): the 120 and All ME/CFS among those 121;
    the other groups among the 120 + itself."""
    sf = np.array([res[ref_of(i)]["sf"][i] for i in range(N)])
    me = [r["short"] for r in R].index("All ME/CFS")
    pool121 = ~grp | (np.arange(N) == me)
    out = []
    for i in range(N):
        pool = (pool121 if pool121[i] else ~grp) & (np.arange(N) != i)
        out.append(1 + int((sf[pool] > sf[i]).sum()))
    return out, sf


def sens(metric):
    """ME/CFS (All) shortfall and rank against the trend of several comparator sets (point values)."""
    n = np.array([r[metric]["n"] for r in R], float)
    x, y = np.log10(d), np.log10(n)
    me = [r["short"] for r in R].index("All ME/CFS")
    cat = np.array([r["cat"] for r in R]); o13 = np.array([r["o13"] for r in R])
    sets = [("Common worldwide only", com), ("All 120 diseases", com | low), ("Non-communicable only", (cat == "NCD") & ~grp),
            ("Non-communicable + cancer", ((cat == "NCD") | (cat == "Cancer")) & ~grp), ("Original 13", o13 & ~grp)]
    out = []
    for name, m in sets:
        a, b = fit(x[m], y[m])
        sf = 10 ** (a + b * x) / n
        out.append((name, int(m.sum()), round(float(sf[me]), 1), 1 + int((sf[m] > sf[me]).sum())))
    return out


if __name__ == "__main__":
    me = [r["short"] for r in R].index("All ME/CFS")
    if "--check" in sys.argv:
        for metric in METRICS:
            o = run(metric, noise=False)["all"]
            print(f"old method, {metric}: ME/CFS {o['sf'][me]:.2f}x ({o['p5'][me]:.2f}-{o['p95'][me]:.2f}), "
                  f"slope {o['b']:.4f}, R2 {o['r2']:.3f}")
    fits, sensd = {}, {m: sens(m) for m in METRICS}
    for metric in METRICS:
        res = run(metric)
        rk, _ = ranks(res)
        fits[metric] = {k: {"a": round(v["a"], 4), "b": round(v["b"], 4), "r2": round(v["r2"], 3)} for k, v in res.items()}
        for i, r in enumerate(R):
            ref = res[ref_of(i)]
            r[metric] = {"n": r[metric]["n"], "t": round(float(ref["t"][i]), 1), "sf": round(float(ref["sf"][i]), 3),
                         "p5": round(float(ref["p5"][i]), 3), "p95": round(float(ref["p95"][i]), 3), "rank": rk[i]}
            # against each trend, for the page's trend switch: [trend, shortfall, p5, p95]
            r[metric]["ref"] = {k: [round(float(o["t"][i]), 1), round(float(o["sf"][i]), 3), round(float(o["p5"][i]), 3),
                                    round(float(o["p95"][i]), 3)] for k, o in res.items()}
        g = r = R[me][metric]
        print(f"{metric}: All ME/CFS {g['sf']:.1f}x ({g['p5']:.1f}-{g['p95']:.1f}), rank {g['rank']} of 121; "
              f"common fit slope {fits[metric]['common']['b']}, R2 {fits[metric]['common']['r2']}")
    D["fits"] = fits
    D["sens"] = [[s[0], s[1], s[2], s[3], t[2], t[3]] for s, t in zip(sensd["papers"], sensd["trials"])]
    D["method"] = "common worldwide trend for common diseases and groups; all-120 trend (or own trend) for mainly low-income"
    for s in D["sens"]:
        print("  ", s)
    json.dump(D, open(PATH, "w"), ensure_ascii=False, separators=(",", ":"))
