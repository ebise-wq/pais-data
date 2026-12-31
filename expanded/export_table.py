"""The current numbers of the research-vs-burden page as one plain CSV (one row per disease or group, clear column names).

Run from the repo root: python3 -I expanded/export_table.py   (tools/build_catalog.py also runs it on every build)
Reads expanded/burden_interactive_2021-2025.json, writes expanded/research_vs_burden_2021-2025.csv, sorted by papers
shortfall. Every row is measured against the trend of the common worldwide diseases, as on the page by default.
The trend line is fitted again from the counts, as the page's script does (the JSON holds rounded values, which moved a
few ranks and last digits); the build stops if it disagrees with shortfalls.py. The 90% ranges come from shortfalls.py.
"""
import csv, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "burden_interactive_2021-2025.json")
OUT = os.path.join(HERE, "research_vs_burden_2021-2025.csv")
METRICS = ("papers", "trials")
COLUMNS = ["disease", "type", "category", "mainly_low_income_regions", "burden_dalys", "burden_dalys_low", "burden_dalys_high"]
for _m in METRICS:
    COLUMNS += [f"{_m}_per_year", f"{_m}_expected_per_year", f"{_m}_shortfall_ratio", f"{_m}_shortfall_ratio_p5",
                f"{_m}_shortfall_ratio_p95", f"{_m}_shortfall_rank"]


def fit(rows, m):
    """Least squares of log10(count) on log10(DALYs) through the common worldwide diseases."""
    pts = [(math.log10(r["d"]), math.log10(r[m]["n"])) for r in rows
           if r["kind"] == "c" and not r["gh"] and r[m].get("n") is not None]
    mx, my = sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts)
    b = sum((x - mx) * (y - my) for x, y in pts) / sum((x - mx) ** 2 for x, _ in pts)
    return lambda d: 10 ** (my + b * (math.log10(d) - mx))


def build(write=True):
    """Rows with unrounded trend and shortfall (the page's table rounds them itself); the CSV gets rounded ones."""
    rows = json.load(open(SRC))["rows"]
    trend = {m: fit(rows, m) for m in METRICS}
    out = []
    for r in rows:
        o = {"disease": r["label"], "type": "disease" if r["kind"] == "c" else "group", "category": r["cat"],
             "mainly_low_income_regions": "yes" if r["gh"] else "no",
             "burden_dalys": round(r["d"]), "burden_dalys_low": round(r["lo"]), "burden_dalys_high": round(r["hi"])}
        for m in METRICS:
            v = r[m]
            if v.get("n") is None:      # no figure (measles trials): left blank
                continue
            t0, sf0, p5, p95 = v["ref"]["common"][:4]
            t = trend[m](r["d"])
            sf = t / v["n"]
            if abs(sf - sf0) > 0.001 + 0.002 * sf0:
                raise SystemExit(f"{r['label']}, {m}: shortfall {sf:.3f} here, {sf0} in the JSON. Re-run shortfalls.py.")
            o.update({f"{m}_per_year": v["n"], f"{m}_expected_per_year": t, f"{m}_shortfall_ratio": sf,
                      f"{m}_shortfall_ratio_p5": p5, f"{m}_shortfall_ratio_p95": p95})
        out.append(o)
    # rank 1 = furthest below the trend; as on the page: the diseases, All ME/CFS and Long COVID among those, the other
    # groups among the diseases + itself
    main = [o for o, r in zip(out, rows) if r["kind"] == "c" or r["short"] in ("All ME/CFS", "Long COVID")]
    diseases = [o for o in out if o["type"] == "disease"]
    for m in METRICS:
        k = f"{m}_shortfall_ratio"
        for o in out:
            if k in o:
                pool = main if any(o is p for p in main) else diseases
                o[f"{m}_shortfall_rank"] = 1 + sum(p.get(k, -1) > o[k] for p in pool if p is not o)
    out.sort(key=lambda o: -o["papers_shortfall_ratio"])
    if write:
        with open(OUT, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, COLUMNS, restval="", lineterminator="\n")
            w.writeheader()
            w.writerows({k: round(v, 1 if "expected" in k else 3) if isinstance(v, float) else v for k, v in o.items()}
                        for o in out)
    return out


if __name__ == "__main__":
    print(f"Wrote {OUT}: {len(build())} rows")
