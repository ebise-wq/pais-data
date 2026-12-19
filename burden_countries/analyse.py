"""Papers vs burden per country: trend per country, ME/CFS shortfall with 90% range, data for the interactive.

Run from the repo root: python3 -I burden_countries/analyse.py
Inputs: burden_countries/papers_by_country_<date>.csv (fetch.py); field_papers_by_country_<date>.csv (fetch.py
--fields) with expanded/match_corrections_2026-12-18.json (related topics added by the match check); expanded/burden_interactive_2021-2025.json
(all rows, global DALYs and groups of the burden vs research chart); global_burden/model_output_2026-11-28.json
(ME/CFS and long COVID burden per country); national GBD files in gbd/ when present.
Output: burden_countries/countries_interactive_2021-2025.json. Checks are printed (see README).

Method, per country and burden view:
- The comparator diseases (173 since 2026-12-18, 176 on 2026-12-17, 120 before). Fit log10(papers a year) = a + b x log10(DALYs) by least squares. Papers a year =
  (5-year count + 0.5) / 5, so diseases with no papers from a small country still have a log (the + 0.5 changes
  counts above 50 by under 1%).
- Shortfall = trend / actual, for every disease and the 4 ME/CFS and long COVID groups.
- 90% range for the groups: 4,000 draws, each with a bootstrap resample of the comparators, a burden drawn
  from a lognormal fitted to the group's 90% range, and a paper count drawn from Gamma(count + 0.5) (counting noise,
  which matters for small countries).
- 90% ranges for the comparators too (for the shortfall list when a country is picked): the same method, burden
  from the GBD 95% interval, drawn from a second random stream (RANGE_SEED) so the numbers above stay as they were.
"""
import csv, glob, json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from countries import C, EU, EU_EXTRA, EU_MEMBERS, HERE, ROOT

SEED = 3208154413   # from a random number generator
DRAWS = 4000
PAPERS = sorted(glob.glob(os.path.join(HERE, "papers_by_country_20??-??-??.csv")))[-1]
BASE = os.path.join(ROOT, "expanded", "burden_interactive_2021-2025.json")
MODEL = os.path.join(ROOT, "global_burden", "model_output_2026-11-28.json")
GLOBAL_GBD = ["gbd/IHME-GBD_2023_DATA-08b3fc6f-1.csv", "gbd/IHME-GBD_2023_DATA-ff76c2f3-1.csv"]
OUT = os.path.join(HERE, "countries_interactive_2021-2025.json")
MECFS = "All ME/CFS (classic + post-COVID)"
GROUP_KIND = {"Classic ME/CFS": "m", "All ME/CFS": "m", "Long COVID": "l", "Long COVID + classic ME/CFS": "l"}
# which national model figure each group uses (CCC, both post-COVID routes averaged; see README)
MODEL_KEY = {"Non-COVID (classic) ME/CFS": ("A_daly", None), MECFS: ("tot_daly", "both"),
             "Long COVID, incl. post-COVID ME": ("lc_daly", "both"), "Long COVID + non-COVID ME/CFS": ("mix_daly", "both")}
Z90 = 1.6449

base = json.load(open(BASE))
ROWS = [{"label": r["label"], "short": r["short"], "cat": r["cat"], "d": r["d"], "lo": r["lo"], "hi": r["hi"],
         "kind": (("g" if r["gh"] else "c") if r["kind"] == "c" else GROUP_KIND[r["short"]])} for r in base["rows"]]
LABELS = [r["label"] for r in ROWS]
COMP = np.array([r["kind"] in "cg" for r in ROWS])
COMMON = np.array([r["kind"] == "c" for r in ROWS])   # common worldwide; "g" = mainly low-income regions
CODES = ["WORLD"] + list(C) + ["EU"]   # EU: 14 member states as one (countries.EU)
NAMES = {"WORLD": "World (all papers)", **{k: v[0] for k, v in C.items()}, "EU": EU[0]}

# ---------- papers
P, PNA = {c: [0] * len(ROWS) for c in CODES}, {c: [0] * len(ROWS) for c in CODES}
for r in csv.DictReader(open(PAPERS)):
    if r["disease"] not in LABELS:   # left out by the match check (rule 7)
        continue
    i = LABELS.index(r["disease"])
    P[r["country_code"]][i] = int(r["papers"])
    PNA[r["country_code"]][i] = int(r["papers_no_animal"])
# match check (expanded/match_check.py): add each corrected disease's related topics, counted per country
# (fetch.py --fields), weighted by the share of the labelled sample about the disease; the overlap between two of a
# disease's topics is the world overlap scaled by the country's share of the first topic. Point values only: the
# labels' sampling error is in the global ranges, not the national ones. 5-year counts, rounded.
CORR = json.load(open(os.path.join(ROOT, "expanded", "match_corrections_2026-12-18.json")))
FIELDP = sorted(glob.glob(os.path.join(HERE, "field_papers_by_country_20??-??-??.csv")))[-1]
FC = {(r["disease"], r["field"], r["country_code"]): int(r["papers"]) for r in csv.DictReader(open(FIELDP))}
for lab, ms in CORR["rows"].items():
    if lab not in LABELS or "papers" not in ms:
        continue
    i, c = LABELS.index(lab), ms["papers"]
    mean = [sum(f["v"]) / len(f["v"]) for f in c["fields"]]
    for code in CODES:
        n = [FC[(lab, f["name"], code)] for f in c["fields"]]
        w = [FC[(lab, f["name"], "WORLD")] for f in c["fields"]]
        x = sum(k * m for k, m in zip(n, mean))
        x -= sum(o * 5 * (n[a] / w[a] if w[a] else 0) * (mean[a] + mean[b]) / 2 for o, a, b in c["overlap"])
        P[code][i] += round(max(x, 0))
        PNA[code][i] += round(max(x, 0))   # no animal-filtered field counts; only used in a printed check


# ---------- national burden
def read_gbd(paths):
    """{(location, cause): {"n": (val, lo, hi), "rate": val}} for DALYs, 2023, all ages, both sexes."""
    out, meta = {}, {"years": set(), "ages": set(), "sexes": set(), "measures": set()}
    for p in paths:
        for r in csv.DictReader(open(p)):
            meta["years"].add(r["year"]); meta["ages"].add(r["age_name"]); meta["sexes"].add(r["sex_name"])
            meta["measures"].add(r["measure_name"])
            if not r["measure_name"].startswith("DALYs") or r["year"] != "2023" or r["age_name"] != "All ages" or r["sex_name"] != "Both":
                continue
            k = (r["location_name"], r["cause_name"])
            if r["metric_name"] == "Number":
                out.setdefault(k, {})["n"] = (float(r["val"]), float(r["lower"]), float(r["upper"]))
            elif r["metric_name"] == "Rate":
                out.setdefault(k, {})["rate"] = float(r["val"])
    return out, meta


def national():
    """Check the national GBD files against the global ones. Returns {code: {"d","lo","hi","est"}} for countries
    with every needed cause, or None. est: 1 = ME/CFS model's national figure; groups the model does not cover have
    no point (None)."""
    files = [p for p in sorted(glob.glob(os.path.join(ROOT, "gbd", "IHME-GBD_*.csv"))) if os.path.relpath(p, ROOT) not in GLOBAL_GBD]
    if not files:
        print("National burden: no national GBD files in gbd/ yet.")
        return None
    nat, meta = read_gbd(files)
    glob_, _ = read_gbd([os.path.join(ROOT, p) for p in GLOBAL_GBD])
    print("National files:", [os.path.basename(f) for f in files])
    print("  years", sorted(meta["years"]), "ages", sorted(meta["ages"]), "sexes", sorted(meta["sexes"]), "measures", sorted(meta["measures"]))
    # same GBD release: any Global rows in the national files must equal the global files
    diff = [k for k, v in nat.items() if k[0] == "Global" and k in glob_ and "n" in v and abs(v["n"][0] - glob_[k]["n"][0]) > 1e-6 * glob_[k]["n"][0]]
    print("  Global rows that differ from the global files:", len(diff))
    sys.path.insert(0, os.path.join(ROOT, "expanded"))
    from diseases import D as EX
    from diseases_more import M
    EX = {**EX, **M}   # every named GBD disease since 2026-12-17
    causes = {r["label"]: EX[r["label"]]["gbd"] if r["label"] in EX else
              [base_cause(r["label"])] for r in ROWS if r["kind"] in "cg"}
    locs = {v[1]: k for k, v in C.items()}
    have_locs = {l for l, _ in nat}
    if any(l not in have_locs for l in EU[1]):
        print("  MISSING EU members:", [l for l in EU[1] if l not in have_locs])
    missing_locs = [l for l in locs if l not in have_locs]
    if missing_locs:
        print("  MISSING countries:", missing_locs)
    need = sorted({c for v in causes.values() for c in v})
    missing_causes = sorted({c for c in need for l in locs if l in have_locs and "n" not in nat.get((l, c), {})})
    if missing_causes:
        print(f"  MISSING causes ({len(missing_causes)} of {len(need)}):", "; ".join(missing_causes))
    mn = json.load(open(MODEL))["criteria"]["CCC"]["nat"]
    out = {}
    for loc, code in locs.items():
        if loc not in have_locs or any("n" not in nat.get((loc, c), {}) for c in need):
            continue   # a country's national view needs every cause
        d, lo, hi, est = [], [], [], []
        for r in ROWS:
            if r["kind"] in "cg":
                v = [nat[(loc, c)]["n"] for c in causes[r["label"]]]
                d.append(sum(x[0] for x in v)); lo.append(sum(x[1] for x in v)); hi.append(sum(x[2] for x in v)); est.append(0)
            elif C[code][0] in mn:   # the ME/CFS model's own national figure: the country's ages, infection history, vaccination
                key, route = MODEL_KEY[r["label"]]
                q = mn[C[code][0]]["2026"][key]
                q = q[route] if route else q
                d.append(q[1]); lo.append(q[0]); hi.append(q[2]); est.append(1)
            else:                    # not in the model: no national ME/CFS or long COVID estimate (user's choice)
                d.append(None); lo.append(None); hi.append(None); est.append(0)
        r3 = lambda v: None if v is None else float(f"{v:.3g}")   # 3 significant figures keep the page light
        out[code] = {"d": [r3(v) for v in d], "lo": [r3(v) for v in lo], "hi": [r3(v) for v in hi], "est": est}
    print(f"  national view for {len(out)} of {len(locs)} countries")
    # the EU: sums over its 14 members, from the full-precision numbers. GBD causes: sums of counts and of the bounds
    # (as for causes summed within one country). ME/CFS and long COVID: sums of the model's national medians and of
    # its 5th and 95th percentiles; the model's countries share their uncertain inputs, so their errors move together.
    r3 = lambda v: None if v is None else float(f"{v:.3g}")
    if all(l in have_locs and all("n" in nat.get((l, c), {}) for c in need) for l in EU[1]) and all(
            ({**C, **EU_EXTRA})[c][0] in mn for c in EU_MEMBERS):
        d, lo, hi, est = [], [], [], []
        for r in ROWS:
            if r["kind"] in "cg":
                v = [nat[(l, c)]["n"] for l in EU[1] for c in causes[r["label"]]]
                d.append(sum(x[0] for x in v)); lo.append(sum(x[1] for x in v)); hi.append(sum(x[2] for x in v)); est.append(0)
            else:
                key, route = MODEL_KEY[r["label"]]
                qs = [mn[({**C, **EU_EXTRA})[c][0]]["2026"][key] for c in EU_MEMBERS]
                qs = [q[route] if route else q for q in qs]
                d.append(sum(q[1] for q in qs)); lo.append(sum(q[0] for q in qs)); hi.append(sum(q[2] for q in qs)); est.append(1)
        out["EU"] = {"d": [r3(v) for v in d], "lo": [r3(v) for v in lo], "hi": [r3(v) for v in hi], "est": est}
        print("  EU view: sum of", len(EU[1]), "members")
    else:
        print("  NO EU view: a member lacks a GBD cause or a model figure")
    for r in ROWS:   # national sums should not exceed global
        if r["kind"] in "cg" and out:
            t = sum(out[c]["d"][LABELS.index(r["label"])] for c in out if c != "EU")
            if t > r["d"] * 1.001:
                print("  sum of countries exceeds global for", r["label"], t, r["d"])
    return out or None


def base_cause(label):
    """GBD cause of a comparator from analysis/plot_data (the 13 originals)."""
    for r in csv.DictReader(open(os.path.join(ROOT, "analysis", "plot_data_2021-2025.csv"))):
        if r["label"] == label:
            return r["burden_source"].replace("GBD 2023: ", "")
    raise KeyError(label)


# ---------- fits and shortfalls
def fit(x, y):
    mx, my = x.mean(), y.mean()
    b = ((x - mx) * (y - my)).sum() / ((x - mx) ** 2).sum()
    a = my - b * mx
    res = y - a - b * x
    return a, b, 1 - (res ** 2).sum() / ((y - my) ** 2).sum()


def analyse(n, d, lo, hi, rng):
    """n: 5-year counts, d/lo/hi: burden per row. Returns the common fit and, per group (ME/CFS, long COVID):
    - groups[label] = [shortfall, p5, p95, rank] against the trend of the common worldwide diseases (the default on the
      page; rank among the comparators, common ones against the common trend and low-income ones against all 120);
    - refs[label] = {"common"|"all"|"own": [shortfall, p5, p95, rank, g5, g95, ab, rank_ab]} (ab: absolute shortfall,
      trend - actual, papers a year; g5-g95 its 90% range; rank_ab: rank by it): against each trend the reader can select, with
      every comparator measured against that same trend for the rank ("own" = the low-income diseases alone)."""
    n = np.array(n, float); d = np.array([np.nan if v is None else v for v in d], float)
    ok = COMP & np.isfinite(d) & (d > 0)
    with np.errstate(divide="ignore"):   # diseases with no burden in a country (0 DALYs) are left out of its fit
        x = np.log10(d)
    y = np.log10((n + 0.5) / 5)
    masks = {"common": ok & COMMON, "all": ok, "own": ok & ~COMMON}
    fits, sfs, boot = {}, {}, {}
    for k, m in masks.items():
        if m.sum() < 3:
            continue
        a, b, r2 = fit(x[m], y[m])
        fits[k] = (a, b, r2)
        sfs[k] = 10 ** (a + b * x) / ((n + 0.5) / 5)
        idx = np.where(m)[0]
        B = rng.integers(0, len(idx), size=(DRAWS, len(idx)))
        xs, ys = x[idx][B], y[idx][B]
        mx, my = xs.mean(1, keepdims=True), ys.mean(1, keepdims=True)
        bb = ((xs - mx) * (ys - my)).sum(1) / ((xs - mx) ** 2).sum(1)
        boot[k] = (my[:, 0] - bb * mx[:, 0], bb)
    sf_mixed = np.where(COMMON, sfs["common"], sfs["all"])
    groups, refs = {}, {}
    for i, r in enumerate(ROWS):
        if r["kind"] in "cg" or not np.isfinite(d[i]):
            continue
        sig = (math.log(hi[i]) - math.log(lo[i])) / (2 * Z90)
        dd = d[i] * np.exp(rng.normal(0, sig, DRAWS))
        nn = rng.gamma(n[i] + 0.5, 1.0, DRAWS) / 5
        refs[r["label"]] = {}
        for k in fits:
            aa, bb = boot[k]
            T = 10 ** (aa + bb * np.log10(dd))
            sd, gd = T / nn, T - nn
            rank = 1 + int((sfs[k][ok] > sfs[k][i]).sum())
            ab = 10 ** (fits[k][0] + fits[k][1] * x) - n / 5   # absolute shortfall, papers a year
            refs[r["label"]][k] = [round(float(sfs[k][i]), 3), round(float(np.percentile(sd, 5)), 3),
                                   round(float(np.percentile(sd, 95)), 3), rank,
                                   round(float(np.percentile(gd, 5)), 1), round(float(np.percentile(gd, 95)), 1),
                                   round(float(ab[i]), 1), 1 + int((ab[ok] > ab[i]).sum())]
        c = refs[r["label"]]["common"]
        groups[r["label"]] = c[:3] + [1 + int((sf_mixed[ok] > sfs["common"][i]).sum())]
    a, b, r2 = fits["common"]
    return {"a": round(float(a), 4), "b": round(float(b), 4), "r2": round(float(r2), 3),
            "zeros": int(((n == 0) & ok).sum()), "ncomp": int(ok.sum()), "ncommon": int(masks["common"].sum())}, groups, refs


RANGE_SEED = 3977988209   # from a random number generator; a stream of its own, so the numbers above don't move


def ranges(n, d, lo, hi, rng):
    """90% ranges of every comparator's shortfall against each trend, for the shortfall list when a country is picked.
    Same method as the groups' ranges in analyse() (bootstrap of the trend's diseases, burden from a lognormal fitted
    to the GBD 95% interval, count from Gamma(count + 0.5)). Returns {ref: [p5 list, p95 list]} over all rows, with
    None for the groups (their ranges are in refs) and for diseases with no burden there. Stored as round(100 x log10)
    (shortfall = 10 ** (v / 100), within about 1%) to keep the page light: these are only drawn as bars. The same ranges
for the absolute shortfall (trend - actual) would add about 100 KB to the page, so the page works them out itself with
this method when the list shows them (absRange() in expanded/burden_interactive.html; checked against this script on
2026-12-19: median difference 1%, 90% of ends within 5%, the chance of the draws)."""
    n = np.array(n, float); d = np.array([np.nan if v is None else v for v in d], float)
    lo = np.array([np.nan if v is None else v for v in lo], float); hi = np.array([np.nan if v is None else v for v in hi], float)
    ok = COMP & np.isfinite(d) & (d > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        x = np.log10(d)
        sig = np.where(ok & (lo > 0), np.log(hi / lo) / (2 * 1.96), 0.0)
    y = np.log10((n + 0.5) / 5)
    idx_ok = np.where(ok)[0]
    dd = d[None, idx_ok] * np.exp(rng.normal(0, 1, (DRAWS, len(idx_ok))) * sig[None, idx_ok])
    nn = rng.gamma(n[idx_ok] + 0.5, 1.0, (DRAWS, len(idx_ok))) / 5
    out = {}
    for k, m in {"common": ok & COMMON, "all": ok, "own": ok & ~COMMON}.items():
        if m.sum() < 3:
            continue
        idx = np.where(m)[0]
        B = rng.integers(0, len(idx), size=(DRAWS, len(idx)))
        xs, ys = x[idx][B], y[idx][B]
        mx, my = xs.mean(1, keepdims=True), ys.mean(1, keepdims=True)
        bb = ((xs - mx) * (ys - my)).sum(1) / ((xs - mx) ** 2).sum(1)
        aa = my[:, 0] - bb * mx[:, 0]
        sd = 10 ** (aa[:, None] + bb[:, None] * np.log10(dd)) / nn
        p5, p95 = [None] * len(ROWS), [None] * len(ROWS)
        for j, i in enumerate(idx_ok):
            p5[i] = int(round(100 * math.log10(np.percentile(sd[:, j], 5))))
            p95[i] = int(round(100 * math.log10(np.percentile(sd[:, j], 95))))
        out[k] = [p5, p95]
    return out


if __name__ == "__main__":
    rng = np.random.default_rng(SEED)
    NAT = national()
    gd, glo, ghi = [r["d"] for r in ROWS], [r["lo"] for r in ROWS], [r["hi"] for r in ROWS]
    res = {"global": {}, "national": {}}
    for c in CODES:
        f, g, rf = analyse(P[c], gd, glo, ghi, rng)
        res["global"][c] = {"fit": f, "groups": g, "refs": rf}
        if NAT and c in NAT:
            f, g, rf = analyse(P[c], NAT[c]["d"], NAT[c]["lo"], NAT[c]["hi"], rng)
            res["national"][c] = {"fit": f, "groups": g, "refs": rf}
    rng2 = np.random.default_rng(RANGE_SEED)
    for c in CODES:
        if c == "WORLD":   # the world list uses expanded/'s own ranges
            continue
        res["global"][c]["rng"] = ranges(P[c], gd, glo, ghi, rng2)
        if c in res["national"]:
            res["national"][c]["rng"] = ranges(P[c], NAT[c]["d"], NAT[c]["lo"], NAT[c]["hi"], rng2)
    out = {"countries": [[c, NAMES[c]] for c in CODES],
           "rows": [{k: r[k] for k in ("label", "short", "kind", "cat", "d", "lo", "hi")} for r in ROWS],
           "n": P, "nat": NAT, "res": res, "seed": SEED, "draws": DRAWS,
           "pulled": os.path.basename(PAPERS)[18:28]}
    json.dump(out, open(OUT, "w"), separators=(",", ":"))
    print(f"wrote {os.path.relpath(OUT, ROOT)} ({os.path.getsize(OUT) // 1024} KB)")

    # ---------- printed checks for the README
    me = LABELS.index(MECFS)
    print("\nAll ME/CFS shortfall vs each country's trend (global DALYs):")
    for c in sorted(CODES, key=lambda c: -res["global"][c]["groups"][MECFS][0]):
        f, g = res["global"][c]["fit"], res["global"][c]["groups"][MECFS]
        print(f"  {NAMES[c]:20s} ME/CFS papers {P[c][me]:5d}  shortfall {g[0]:6.1f}x ({g[1]:.1f}-{g[2]:.1f})  rank {g[3]:3d}"
              f"  slope {f['b']:.2f}  R2 {f['r2']:.2f}  zeros {f['zeros']}")
    if NAT:
        print("\nAll ME/CFS shortfall vs each country's trend (national DALYs; countries in the ME/CFS model):")
        for c in sorted(res["national"], key=lambda c: -(res["national"][c]["groups"].get(MECFS) or [0])[0]):
            f, g = res["national"][c]["fit"], res["national"][c]["groups"].get(MECFS)
            gg = res["global"][c]["groups"][MECFS]
            txt = f"shortfall {g[0]:6.1f}x ({g[1]:.1f}-{g[2]:.1f})  rank {g[3]:3d}" if g else "no ME/CFS estimate"
            print(f"  {NAMES[c]:20s} {txt}   slope {f['b']:.2f}  R2 {f['r2']:.2f}   (global view {gg[0]:.1f}x)")
    print("\nAnimal filter NOT (animals[mh] NOT humans[mh]): share of papers kept")
    for c in CODES:
        t, ta = sum(np.array(P[c])[COMP]), sum(np.array(PNA[c])[COMP])
        print(f"  {NAMES[c]:20s} all diseases {ta / t:.3f}   ME/CFS {PNA[c][me] / max(P[c][me], 1):.3f}   ({P[c][me]} -> {PNA[c][me]})")
    print("  All ME/CFS shortfall (global DALYs) with the animal filter, against without:")
    for c in CODES:
        g = analyse(PNA[c], gd, glo, ghi, rng)[1][MECFS]
        print(f"    {NAMES[c]:20s} {g[0]:6.1f}x  (without filter {res['global'][c]['groups'][MECFS][0]:.1f}x)")
    w, wa = np.array(P["WORLD"], float), np.array(PNA["WORLD"], float)
    keep = wa / np.maximum(w, 1)
    print("  largest drops (world):", ", ".join(f"{LABELS[i]} {keep[i]:.2f}" for i in np.argsort(keep)[:12]))
    # ME/CFS sanity check against the first/last-author table
    mc = sorted(glob.glob(os.path.join(ROOT, "mecfs_countries", "papers_countries_*.csv")))[-1]
    fl = {}
    for r in csv.DictReader(open(mc)):
        if 2021 <= int(r["year"]) <= 2025:
            for cc in {r["first"], r["last"]} - {""}:
                fl[cc] = fl.get(cc, 0) + 1
    print(f"\nME/CFS 2021-2025: whole count here vs first or last author in {os.path.basename(mc)}")
    for c in C:
        print(f"  {NAMES[c]:20s} {P[c][me]:5d}  {fl.get(c, 0):5d}  ratio {P[c][me] / max(fl.get(c, 0), 1):.2f}")
    print(f"  {'World':20s} {P['WORLD'][me]:5d}")
