"""Shortfalls, 90% ranges and ranks for the burden vs research interactive (all named GBD diseases since 2026-12-17;
120 before), with a trend per disease group.

Run from the repo root: python3 -I expanded/shortfalls.py [--check]
Reads and rewrites expanded/burden_interactive_2021-2025.json (the per-disease counts, burden and groups, written by
build_data.py, stay; the derived fields are replaced). A disease without a figure for a metric (n null: measles trials,
which failed the trials search check) is left out of that metric: no trend fit, no shortfall, no rank.

Which trend each row is measured against (log10 count on log10 DALYs, least squares):
- ME/CFS and long COVID groups and the "common worldwide" diseases: the trend of the common worldwide diseases
  ("common" fit).
- The "mainly low-income regions" diseases: the trend of all diseases ("all" fit).
These are the default fields (t, sf, p5, p95, rank). On the page every row is measured against the trend the reader
selects, so `ref` holds [trend, shortfall, p5, p95, g5, g95] against each of the three fits for every row ("own" = the
low-income diseases alone). g5-g95 is the 90% range of the absolute shortfall (trend - actual, papers or trials a year),
from the same draws as the ratio's range (added 2026-12-19; no other number moved). For the diseases with a fix whose
high-income rate is below 0.90 of the world rate, `fx` holds the same six numbers with the burden at high-income rates
(row field `fxr` = the ratio), for the list's "Adjust for fixes" option.

90% ranges: 4,000 draws, each with a bootstrap resample of the diseases behind the trend, every row's burden drawn
from a lognormal fitted to its interval (GBD 95% UI; ME/CFS model 90% range), and its count drawn from
Gamma(5-year count + 0.5) (counting noise). Since the match check (2026-12-18), a row's count is its own search (n0)
plus papers or trials from related fields weighted by the share of a labelled sample about the disease (x); in each
draw those samples are redrawn (match_check.extra), so the range includes the labelling's sampling error. Ranks: 1 = furthest below its trend; the diseases and All ME/CFS among those, the other groups among the diseases +
itself;
each disease measured against its own reference trend.

--check: also report the old method (one trend over all diseases, no counting noise); with the 120-disease rows it
reproduced the earlier numbers (ME/CFS papers 10.3x, 7.5-14.5).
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
sys.path.insert(0, HERE)
import match_check as MC
CORR = json.load(open(MC.CORR))
R = D["rows"]
N = len(R)
grp = np.array([r["kind"] != "c" for r in R])               # ME/CFS and long COVID groups
low = np.array([r["kind"] == "c" and r["gh"] for r in R])    # mainly low-income regions
com = np.array([r["kind"] == "c" and not r["gh"] for r in R])
d = np.array([r["d"] for r in R]); lo = np.array([r["lo"] for r in R]); hi = np.array([r["hi"] for r in R])
sig = np.log(hi / lo) / (2 * np.where(grp, Z["90"], Z["95"]))
SETS = {"common": com, "all": com | low, "own": low}
# Diseases with a fix (expanded/fix_adjust.py, user's choice 2026-12-19): where the DALY rate of 22 high-income countries
# is below 0.90 of the world rate, the page's shortfall list can show the shortfall at that burden (world DALYs x
# ratio). Trend at the adjusted burden from the same fits and draws as above (no extra random numbers, so no earlier
# number moves); the trend is not refitted.
FIX_CUT = 0.90
_r8 = MC.rule8(None)
FXR = np.array([_r8[r["label"]][0] if r["label"] in _r8 and _r8[r["label"]][0] < FIX_CUT else np.nan for r in R])


def fit(x, y):
    mx, my = x.mean(-1, keepdims=True), y.mean(-1, keepdims=True)
    b = ((x - mx) * (y - my)).sum(-1) / ((x - mx) ** 2).sum(-1)
    a = my[..., 0] - b * mx[..., 0]
    return a, b


def ok(metric):
    """Rows with a figure for this metric."""
    return np.array([r[metric]["n"] is not None for r in R])


def run(metric, noise=True, single=False):
    """Point shortfall, p5, p95 and trend per row for each reference set."""
    rng = np.random.default_rng(SEED)
    has = ok(metric)
    n = np.array([r[metric]["n"] if r[metric]["n"] is not None else np.nan for r in R], float)      # per year
    n0 = np.array([r[metric].get("n0", r[metric]["n"]) if r[metric]["n"] is not None else np.nan for r in R], float)
    cnt = np.nan_to_num(n0) * 5
    x, y = np.log10(d), np.log10(n)
    out = {}
    # draws shared by all reference sets: burden and counts of every row (own search: counting noise; related
    # fields of the match check: their labels redrawn, see match_check.extra)
    dd = d[None, :] * np.exp(rng.normal(0, 1, (DRAWS, N)) * sig[None, :])
    if noise:
        nn = rng.gamma(cnt + 0.5, 1.0, (DRAWS, N)) / 5
        for i, r in enumerate(R):
            c = CORR["rows"].get(r["label"], {}).get(metric)
            if c and r[metric]["n"] is not None:
                nn[:, i] += MC.extra(c, rng, DRAWS)
    else:
        nn = np.broadcast_to(n, (DRAWS, N))
    xs, ys = np.log10(dd), np.log10(np.maximum(nn, 1e-9))
    for name, m in SETS.items():
        idx = np.where(m & has)[0]
        a, b = fit(x[idx], y[idx])
        trend = 10 ** (a + b * x)
        B = idx[rng.integers(0, len(idx), (DRAWS, len(idx)))]
        aa, bb = fit(np.take_along_axis(xs, B, 1), np.take_along_axis(ys, B, 1))
        T = 10 ** (aa[:, None] + bb[:, None] * xs)
        s, g = T / nn, T - nn   # ratio and absolute shortfall (trend - actual, a year) from the same draws
        fx = {}
        for i in np.where(~np.isnan(FXR))[0]:
            if FXR[i] > 0:
                ta = 10 ** (a + b * np.log10(d[i] * FXR[i]))
                Ta = 10 ** (aa + bb * np.log10(dd[:, i] * FXR[i]))
            else:   # no burden at high-income rates: trend 0
                ta, Ta = 0.0, np.zeros(DRAWS)
            sa, ga = Ta / nn[:, i], Ta - nn[:, i]
            fx[i] = [float(ta), float(ta / n[i]), *np.percentile(sa, [5, 95]), *np.percentile(ga, [5, 95])]
        r2 = 1 - ((y[idx] - a - b * x[idx]) ** 2).sum() / ((y[idx] - y[idx].mean()) ** 2).sum()
        out[name] = {"a": float(a), "b": float(b), "r2": float(r2), "t": trend, "sf": trend / n,
                     "p5": np.percentile(s, 5, 0), "p95": np.percentile(s, 95, 0),
                     "g5": np.percentile(g, 5, 0), "g95": np.percentile(g, 95, 0), "fx": fx}
    return out


def ref_of(i):
    return "all" if low[i] else "common"


def ranks(res, metric):
    """Rank of each row, each measured against its reference trend (as before): the diseases and All ME/CFS among
    those; the other groups among the diseases + itself. Rows without a figure get none and are not counted."""
    sf = np.array([res[ref_of(i)]["sf"][i] for i in range(N)])
    me = [r["short"] for r in R].index("All ME/CFS")
    has = ok(metric)
    pool121 = (~grp | (np.arange(N) == me)) & has
    out = []
    for i in range(N):
        pool = (pool121 if pool121[i] else ~grp & has) & (np.arange(N) != i)
        out.append(1 + int((sf[pool] > sf[i]).sum()) if has[i] else None)
    return out, sf


def sens(metric):
    """ME/CFS (All) shortfall and rank against the trend of several comparator sets (point values)."""
    n = np.array([r[metric]["n"] if r[metric]["n"] is not None else np.nan for r in R], float)
    x, y = np.log10(d), np.log10(n)
    me = [r["short"] for r in R].index("All ME/CFS")
    cat = np.array([r["cat"] for r in R]); o13 = np.array([r["o13"] for r in R])
    sets = [("Common worldwide only", com), (f"All {int((com | low).sum())} diseases", com | low), ("Non-communicable only", (cat == "NCD") & ~grp),
            ("Non-communicable + cancer", ((cat == "NCD") | (cat == "Cancer")) & ~grp), ("Original 13", o13 & ~grp)]
    out = []
    for name, m in sets:
        m = m & ok(metric)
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
        rk, _ = ranks(res, metric)
        has = ok(metric)
        fits[metric] = {k: {"a": round(v["a"], 4), "b": round(v["b"], 4), "r2": round(v["r2"], 3)} for k, v in res.items()}
        for i, r in enumerate(R):
            if not has[i]:
                r[metric] = {"n": None}
                continue
            ref = res[ref_of(i)]
            keep = {k: r[metric][k] for k in ("n0", "x") if k in r[metric]}   # match check: own search, related fields
            r[metric] = {"n": r[metric]["n"], **keep, "t": round(float(ref["t"][i]), 1), "sf": round(float(ref["sf"][i]), 3),
                         "p5": round(float(ref["p5"][i]), 3), "p95": round(float(ref["p95"][i]), 3), "rank": rk[i]}
            # against each trend, for the page's trend switch: [trend, shortfall, p5, p95, g5, g95]; g5-g95 = 90% range of
            # the absolute shortfall (trend - actual, a year; the point value is trend - n)
            r[metric]["ref"] = {k: [round(float(o["t"][i]), 1), round(float(o["sf"][i]), 3), round(float(o["p5"][i]), 3),
                                    round(float(o["p95"][i]), 3), round(float(o["g5"][i]), 1), round(float(o["g95"][i]), 1)]
                                for k, o in res.items()}
            # diseases with a fix, ratio below FIX_CUT: the same six numbers at the adjusted burden
            if i in res["common"]["fx"]:
                r[metric]["fx"] = {k: [round(float(v), 1) if j in (0, 4, 5) else round(float(v), 4)
                                       for j, v in enumerate(o["fx"][i])] for k, o in res.items()}
        for i, r in enumerate(R):
            r.pop("fxr", None); r.pop("fxm", None)
            if r["label"] in _r8:
                r["fxm"] = _r8[r["label"]][1]   # the fix (match_check.FIX), for the pop-up: all 28, tagged or not
            if not np.isnan(FXR[i]):
                r["fxr"] = round(float(FXR[i]), 4)   # high-income rate / world rate (below FIX_CUT)
        g = r = R[me][metric]
        print(f"{metric}: All ME/CFS {g['sf']:.1f}x ({g['p5']:.1f}-{g['p95']:.1f}), rank {g['rank']} of {int(has[~grp].sum()) + 1}; "
              f"common fit slope {fits[metric]['common']['b']}, R2 {fits[metric]['common']['r2']}")
    D["fits"] = fits
    # [name, diseases, papers shortfall, papers rank, trials shortfall, trials rank, diseases with a trials figure]
    D["sens"] = [[s[0], s[1], s[2], s[3], t[2], t[3], t[1]] for s, t in zip(sensd["papers"], sensd["trials"])]
    D["ncomp"] = int((~grp).sum())
    D["method"] = "common worldwide trend for common diseases and groups; all-diseases trend (or own trend) for mainly low-income"
    for s in D["sens"]:
        print("  ", s)
    json.dump(D, open(PATH, "w"), ensure_ascii=False, separators=(",", ":"))
