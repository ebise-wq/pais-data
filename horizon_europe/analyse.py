"""Horizon Europe funding vs global disease burden: sum the EU contribution of the projects labelled with each disease
(pipeline.py), fit the same trends as the NIH chart and place ME/CFS and long COVID.

Run from the repo root: python3 -I horizon_europe/analyse.py   (after pipeline.py merge), then python3 -I tools/build_catalog.py
Inputs: horizon_europe/labels_<pull date>.csv; burden as in the 120-disease chart (expanded/burden_interactive_2021-2025.json:
GBD 2023 global DALYs, and the ME/CFS model for ME/CFS and long COVID).
Output: horizon_europe/funding_vs_burden_he.csv, one row per disease or group, read by
nih_funding/funding_burden_interactive.html (the funder picker).

Method (see README):
- Funding: the EU contribution (ecMaxContribution) of every signed project, summed over the projects whose main target
  is the disease. A project with several diseases counts in full for each (as NIH's RCDC does); the split column
  divides it equally instead.
- ME/CFS and long COVID: the four groups of the 120-disease chart. Classic ME/CFS and all ME/CFS both use the projects
  labelled ME/CFS; long COVID + classic ME/CFS uses every project labelled with either, each counted once.
  The two long COVID groups stay in the CSV with on_chart = 0 and a note, and the chart leaves them out (user's
  request, 2026-12-04): most of the long COVID money is in COVID-19 projects with long COVID as one aim, which this
  rule counts in full, while funding_over_time/ counts them with a share. One rule can't fit both.
- Trends, shortfalls, 90% ranges: nih_funding/analyse.py (the same code), with global burden only. Diseases with no
  project have no shortfall and are left out of the trends (a log scale has no zero); they rank below every disease
  with funding.
"""
import collections, csv, glob, importlib.util, json, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location("nih", os.path.join(ROOT, "nih_funding", "analyse.py"))
nih = importlib.util.module_from_spec(spec); spec.loader.exec_module(nih)
LABELS = sorted(glob.glob(os.path.join(HERE, "labels_20??-??-??.csv")))[-1]
OUT = os.path.join(HERE, "funding_vs_burden_he.csv")


def _share_per_aim():
    """Long COVID money in Horizon Europe by the share-per-aim rule of funding_over_time/ (EUR M, projects)."""
    f = sorted(glob.glob(os.path.join(ROOT, "funding_over_time", "eu_projects_20??-??-??.csv")))[-1]
    P = [r for r in csv.DictReader(open(f)) if r["programme"] == "Horizon Europe" and float(r["share_long_covid"]) > 0]
    return sum(float(r["eu_contribution_eur"]) * float(r["share_long_covid"]) for r in P) / 1e6, len(P)


NOTE = ("Not shown on the chart: most long COVID money is in COVID-19 projects with long COVID as one aim among several, which "
        "this rule counts in full. With a share per listed aim (funding_over_time/), Horizon Europe gives long COVID "
        "EUR {:.1f}M from {} projects, the preferred figure.".format(*_share_per_aim()))
SEED = 1401327035   # from a random number generator
GROUPS = {   # label in the 120-disease chart: (project labels it covers, kind as in the NIH chart)
    "Non-COVID (classic) ME/CFS": (["ME/CFS"], "m"),
    "All ME/CFS (classic + post-COVID)": (["ME/CFS"], "m"),
    "Long COVID, incl. post-COVID ME": (["Long COVID"], "l"),
    "Long COVID + non-COVID ME/CFS": (["Long COVID", "ME/CFS"], "l"),
}


def rows():
    P = [r for r in csv.DictReader(open(LABELS)) if r["labels"]]
    for p in P:
        p["L"] = p["labels"].split("; "); p["eur"] = float(p["eu_contribution_eur"])
    # only the diseases the projects were labelled with (the first 120): one added to the site later has no label, which
    # is not the same as no project
    asked = {r["label"] for r in csv.DictReader(open(os.path.join(ROOT, "expanded", "burden_vs_research_expanded_2021-2025.csv")))}
    bvr = [b for b in json.load(open(nih.BVR))["rows"] if b["label"] in asked or b["label"] in GROUPS]
    gone = asked - {b["label"] for b in bvr}
    if gone:
        print("labelled but not on the site:", sorted(gone))
    out = []
    for b in bvr:
        cover, kind = GROUPS.get(b["label"], ([b["label"]], "g" if b["gh"] else "c"))
        ps = [p for p in P if set(p["L"]) & set(cover)]
        model = b["label"] in GROUPS
        top = sorted(ps, key=lambda p: -p["eur"])
        out.append({"label": b["label"], "short": b["short"], "kind": kind,
                    "cat": b["cat"], "funding": sum(p["eur"] for p in ps) / 1e6,
                    "split": sum(p["eur"] / len(p["L"]) for p in ps) / 1e6,
                    "projects": len(ps), "hard": sum(1 for p in ps if p["hard"]),
                    "largest": "; ".join(f"{p['acronym']} (€{p['eur'] / 1e6:.1f}M)" for p in top[:3]),
                    "global": (b["d"], b["lo"], b["hi"], 1.6449 if model else 1.96)})
    return out


def write(R):
    g = lambda v: "" if v is None else float(f"{v:.4g}")
    cols = ["disease", "short", "kind", "group", "eu_funding_meur", "eu_funding_split_meur", "projects", "hard_projects",
            "global_dalys", "global_dalys_lo", "global_dalys_hi", "global_rank"]
    for ref in nih.REFS:
        cols += [f"global_shortfall_{ref}", f"global_p5_{ref}", f"global_p95_{ref}", f"global_g5_{ref}", f"global_g95_{ref}"]
    cols += ["largest_projects", "on_chart", "note"]
    with open(OUT, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in sorted(R, key=lambda r: -(r["global_common"] or (float("inf"),))[0]):
            row = [r["label"], r["short"], r["kind"], r["cat"], g(r["funding"]), g(r["split"]), r["projects"], r["hard"],
                   g(r["global"][0]), g(r["global"][1]), g(r["global"][2]), "" if r["global_rank"] is None else r["global_rank"]]
            for ref in nih.REFS:
                row += [g(x) for x in (r[f"global_{ref}"] or (None, None, None))]
                row += [g(x) for x in (r[f"global_{ref}_g"] or (None, None))]   # absolute shortfall, 90% range
            lc = r["kind"] == "l"   # long COVID: kept for the record, not plotted (see the docstring)
            w.writerow(row + [r["largest"], 0 if lc else 1, NOTE if lc else ""])


if __name__ == "__main__":
    R = rows()
    fits = nih.analyse(R, "global", np.random.default_rng(SEED))
    # no project: below every disease with funding (rank 1 = furthest below); ties share the rank after the funded ones
    zero = [r for r in R if r["kind"] in "cg" and r["funding"] == 0]
    for r in R:
        if r["global_rank"] is not None:
            r["global_rank"] += len(zero)
    for r in zero:
        r["global_rank"] = 1
    print(f"labels: {os.path.relpath(LABELS, ROOT)}; {sum(r['projects'] for r in R if r['kind'] in 'cg')} disease labels")
    for k, v in fits.items():
        print(f"  trend {k} ({v['n']}): log10(EUR M) = {v['a']:.3f} + {v['b']:.3f} x log10(DALYs); R2 = {v['r2']:.3f}")
    print("  no project:", [r["label"] for r in zero])
    for r in R:
        if r["kind"] in "ml":
            c, al = r["global_common"], r["global_all"]
            print(f"  {r['short']}: EUR {r['funding']:.1f}M ({r['projects']} projects; split {r['split']:.1f}M), "
                  f"{r['global'][0]:.3g} DALYs; vs common {c[0]:.2f}x ({c[1]:.1f}-{c[2]:.1f}); vs all {al[0]:.2f}x; "
                  f"rank {r['global_rank']}")
    cs = sorted([r for r in R if r["kind"] == "c" and r["global_common"]], key=lambda r: -r["global_common"][0])
    print("  below:", [(r["label"], round(r["global_common"][0], 1)) for r in cs[:8]])
    print("  above:", [(r["label"], round(r["global_common"][0], 2)) for r in cs[-6:]])
    write(R)
