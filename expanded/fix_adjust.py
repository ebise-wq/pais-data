"""Diseases with a fix: each disease's shortfall as it is, and with its burden at the rate of high-income countries.

Run from the repo root: python3 -I expanded/fix_adjust.py   (after shortfalls.py), then python3 -I tools/build_catalog.py
Writes expanded/fix_adjusted_2021-2025.json, read by expanded/fix_card.html and fix_scatter.html (page fix-exists).

Which diseases: the 28 with a cheap, proven fix listed in match_check.FIX (rule 8, test 1), tagged or not.
Ratio: the DALY rate of the 22 high-income countries pooled ÷ the world rate, GBD 2023, all ages (match_check.rule8).
Adjustment (user's choice, 2026-12-19): for a ratio below 0.90, the burden becomes world DALYs × ratio, the burden the
world would have at high-income rates; the shortfall is then measured against the same trend, which is not refitted:
the common worldwide trend for every disease, as on the research vs burden page by default (until v144 the mainly
low-income diseases were measured against the trend of all diseases here, so the two pages disagreed). A ratio
of 0.90 or more is left as it is. The adjusted 90% range comes from shortfalls.py (`fx`: the same draws, trend at
the adjusted burden), so run that first.
Rank: among the diseases and All ME/CFS, as on the shortfall list, with only this disease adjusted.
"considered": the diseases that failed test 1 (match_check.NOT_FIX), with the reason, the same rate ratio and their
shortfall as it is; not adjusted (fix page, "Considered but not counted as a fix").
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import match_check as M  # noqa: E402

CUT = 0.90
DATA = os.path.join(HERE, "burden_interactive_2021-2025.json")
OUT = os.path.join(HERE, "fix_adjusted_2021-2025.json")


def main():
    D = json.load(open(DATA))
    rows = {r["label"]: r for r in D["rows"]}
    grp = {r["label"] for r in D["rows"] if r.get("kind") != "c"}       # ME/CFS and long COVID groups
    pool = [r for r in D["rows"] if r["label"] not in grp or r["short"] == "All ME/CFS"]
    r8 = M.rule8(None)
    out = []
    for lab, (ratio, measure) in r8.items():
        r = rows[lab]
        adj = ratio < CUT
        o = {"label": lab, "short": r["short"], "low": bool(r.get("gh")), "fix": measure, "ratio": float(f"{ratio:.3g}"),
             "adj": adj, "tag": bool(r.get("fix")), "d": r["d"], "d_adj": r["d"] * ratio if adj else r["d"]}
        for m in ("papers", "trials"):
            p = r[m]
            if p.get("n") is None:
                o[m] = None
                continue
            f = D["fits"][m]["common"]
            t, sf, p5, p95 = p["ref"]["common"][:4]
            t_adj = 10 ** (f["a"] + f["b"] * math.log10(o["d_adj"])) if o["d_adj"] > 0 else 0.0
            sf_adj = t_adj / p["n"] if adj else sf
            g5, g95 = p["ref"]["common"][4:6]    # absolute shortfall (trend - actual, a year): 90% range, and ranks by it
            gaps = [q[m]["ref"]["common"][0] - q[m]["n"] for q in pool if q is not r and q[m].get("n") is not None]
            others = [q[m]["ref"]["common"][1] for q in pool if q is not r and q[m].get("n") is not None]
            fx = p.get("fx", {}).get("common")   # same fit and draws (shortfalls.py)
            if adj:
                assert fx and abs(fx[1] - sf_adj) <= 1e-3 * max(1, sf_adj), (lab, m, fx, sf_adj)
            o[m] = {"n": p["n"], "t": t, "sf": sf, "p5": p5, "p95": p95, "rank": 1 + sum(v > sf for v in others),
                    "t_adj": round(t_adj, 2) if adj else t, "sf_adj": round(sf_adj, 4),
                    "p5_adj": fx[2] if adj else p5, "p95_adj": fx[3] if adj else p95,
                    "rank_adj": 1 + sum(v > sf_adj for v in others), "of": len(others) + 1,
                    "g5": g5, "g95": g95, "g5_adj": fx[4] if adj else g5, "g95_adj": fx[5] if adj else g95,
                    "rank_ab": 1 + sum(v > t - p["n"] for v in gaps),
                    "rank_ab_adj": 1 + sum(v > (t_adj if adj else t) - p["n"] for v in gaps)}
        out.append(o)
    out.sort(key=lambda o: o["ratio"])
    cons = []
    for lab, (ratio, why) in M.rule8(None, M.NOT_FIX).items():
        r = rows[lab]
        cons.append({"label": lab, "short": r["short"], "low": bool(r.get("gh")), "why": why, "ratio": float(f"{ratio:.3g}"),
                     **{m: (dict(zip(("sf", "p5", "p95"), r[m]["ref"]["common"][1:4])) if r[m].get("n") is not None
                            else None) for m in ("papers", "trials")}})
    cons.sort(key=lambda o: o["ratio"])
    json.dump({"cut": CUT, "rows": out, "considered": cons, "note": "ratio: DALY rate of 22 high-income countries / world rate, GBD 2023, "
               "all ages; adjusted burden = world DALYs x ratio when the ratio is below the cut"},
              open(OUT, "w"), ensure_ascii=False, separators=(",", ":"))
    for o in out:
        p, t = o["papers"], o["trials"]
        print(f"{o['ratio']:.4f} {o['short'][:30]:30} {'tag' if o['tag'] else '   '} "
              f"papers {p['sf']:.2f}x (rank {p['rank']}) -> {p['sf_adj']:.2f}x (rank {p['rank_adj']})  "
              + (f"trials {t['sf']:.2f}x -> {t['sf_adj']:.2f}x" if t else "trials -"))
    for m in ("papers", "trials"):
        ok = [o for o in out if o[m] and o["adj"]]
        print(m, f"{len(ok)} adjusted; below the trend as is: {sum(o[m]['sf'] > 1 for o in ok)}, "
                 f"after: {sum(o[m]['sf_adj'] > 1 for o in ok)}")


if __name__ == "__main__":
    main()
