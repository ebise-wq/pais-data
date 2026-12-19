"""NIH funding vs disease burden (US or global): match NIH's RCDC categories to GBD causes, fit trends, place ME/CFS and
long COVID. Same method and groups as the papers-vs-burden and trials-vs-burden scatterplots (expanded/shortfalls.py).

Run from the repo root: python3 -I nih_funding/analyse.py   (after fetch.py), then python3 -I tools/build_catalog.py
Inputs: nih_funding/nih_rcdc_<date>.csv (fetch.py); GBD 2023 DALYs (US and global) from gbd/; ME/CFS and long COVID
burden from the ME/CFS model: US from global_burden/model_output_2026-11-28.json, global as in the papers-vs-burden scatterplot
(expanded/burden_interactive_2021-2025.json).
Output: nih_funding/funding_vs_burden_fy2025.csv, one row per disease or group, read by funding_burden_interactive.html.

Method (see README):
- Funding: NIH's FY2025 RCDC figure. Long COVID adds an estimate for RECOVER, which NIH leaves out of its long COVID
  category (footnote 11; see RECOVER below).
- Matching: the rule above MATCH; every other disease of the papers-vs-burden scatterplot (176 since 2026-12-17, 173 since 2026-12-18) is left out (README lists them by reason).
- Groups: "mainly low-income regions" is the list of the papers-vs-burden scatterplots; the rest are "common worldwide".
- Trends: least squares of log10(funding) on log10(DALYs), per burden view, over the common worldwide diseases
  ("common"), all comparators ("all") or the low-income ones ("own"). HIV/AIDS is left out of every trend (NIH reports
  its whole AIDS budget, overhead included, footnote 8). Diseases with 0 DALYs in a view (malaria in the US) drop out.
- Shortfall = trend at the burden / funding. 90% range: 4,000 draws, each a bootstrap resample of the diseases behind
  the trend and every row's burden drawn from a lognormal fitted to its interval (GBD 95%, model 90%).
"""
import csv, glob, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RCDC = sorted(glob.glob(os.path.join(HERE, "nih_rcdc_20??-??-??.csv")))[-1]
MODEL = os.path.join(ROOT, "global_burden", "model_output_2026-11-28.json")
BVR = os.path.join(ROOT, "expanded", "burden_interactive_2021-2025.json")
OUT = os.path.join(HERE, "funding_vs_burden_fy2025.csv")
SEED = 1825514938   # from a random number generator
DRAWS = 4000
VIEWS = {"us": "United States of America", "global": "Global"}
REFS = ("common", "all", "own")

# The rule (fixed before looking at results; see README). A disease from the papers-vs-burden scatterplot (same labels and GBD
# causes as expanded/) is in only if:
#  1. NIH has an RCDC category for the same condition: synonyms are fine, but not a broader group, a narrower subtype,
#     or a topic such as a substance, behaviour or risk factor;
#  2. where no single disease matches, a category may match several of its diseases that together make up exactly its scope
#     (Diabetes = type 1 + type 2), used only when none of them has a category of its own;
#  3. NIH compiles the figure in the standard RCDC way (so not HIV/AIDS, footnote 8).
# label (as in the papers-vs-burden scatterplot), RCDC category, GBD causes (summed)
MATCH = [
    ("Peptic ulcer disease", ["Digestive Diseases - (Peptic Ulcer)"], ["Peptic ulcer disease"]),
    ("Anxiety disorders", ["Anxiety Disorders"], ["Anxiety disorders"]),
    ("Otitis media", ["Otitis Media"], ["Otitis media"]),
    ("Hearing loss", ["Hearing Loss"], ["Age-related and other hearing loss"]),
    ("Migraine", ["Migraine"], ["Migraine"]),
    ("Gallstones & biliary disease", ["Digestive Diseases - (Gallbladder)"], ["Gallbladder and biliary diseases"]),
    ("Opioid use disorders", ["Opioid Misuse and Addiction"], ["Opioid use disorders"]),
    ("Testicular cancer", ["Testicular Cancer"], ["Testicular cancer"]),
    ("Lower respiratory infections", ["Pneumonia"], ["Lower respiratory infections"]),
    ("COPD", ["Chronic Obstructive Pulmonary Disease"], ["Chronic obstructive pulmonary disease"]),
    ("Down syndrome", ["Down Syndrome"], ["Down syndrome"]),
    ("Malaria", ["Malaria"], ["Malaria"]),
    ("Bipolar disorder", ["Bipolar Disorder"], ["Bipolar disorder"]),
    ("Congenital heart disease", ["Congenital Heart Disease"], ["Congenital heart anomalies"]),
    ("Hepatitis C", ["Hepatitis - C"], ["Chronic hepatitis C including cirrhosis", "Acute hepatitis C"]),
    ("Atopic dermatitis", ["Eczema / Atopic Dermatitis"], ["Atopic dermatitis"]),
    ("Sickle cell disease", ["Sickle Cell Disease"], ["Sickle cell disorders"]),
    ("Ischemic heart disease", ["Heart Disease - Coronary Heart Disease"], ["Ischemic heart disease"]),
    ("Esophageal cancer", ["Esophageal Cancer"], ["Esophageal cancer"]),
    ("Uterine fibroids", ["Fibroid Tumors (Uterine)"], ["Uterine fibroids"]),
    ("Hepatitis B", ["Hepatitis - B"], ["Chronic hepatitis B including cirrhosis", "Acute hepatitis B"]),
    ("Eating disorders", ["Eating Disorders"], ["Eating disorders"]),
    ("Schizophrenia", ["Schizophrenia"], ["Schizophrenia"]),
    ("Cervical cancer", ["Cervical Cancer"], ["Cervical cancer"]),
    ("Asthma", ["Asthma"], ["Asthma"]),
    ("Osteoarthritis", ["Osteoarthritis"], ["Osteoarthritis"]),
    ("ADHD", ["Attention Deficit Hyperactivity Disorder (ADHD)"], ["Attention-deficit/hyperactivity disorder"]),
    ("Diabetes (type 1 + type 2)", ["Diabetes"], ["Diabetes mellitus"]),
    ("Endometriosis", ["Endometriosis"], ["Endometriosis"]),
    ("Stomach cancer", ["Stomach Cancer"], ["Stomach cancer"]),
    ("Tuberculosis", ["Tuberculosis"], ["Tuberculosis"]),
    ("Stroke", ["Stroke"], ["Stroke"]),
    ("Pancreatic cancer", ["Pancreatic Cancer"], ["Pancreatic cancer"]),
    ("ALS / motor neuron disease", ["Amyotrophic Lateral Sclerosis (ALS)"], ["Motor neuron disease"]),
    ("Ovarian cancer", ["Ovarian Cancer"], ["Ovarian cancer"]),
    ("Macular degeneration", ["Macular Degeneration"], ["Age-related macular degeneration"]),
    ("Autism", ["Autism"], ["Autism spectrum disorders"]),
    ("Polycystic ovary syndrome", ["Polycystic Ovary Syndrome (PCOS)"], ["Polycystic ovarian syndrome"]),
    ("Epilepsy", ["Epilepsy"], ["Idiopathic epilepsy"]),
    ("Rheumatoid arthritis", ["Rheumatoid Arthritis"], ["Rheumatoid arthritis"]),
    ("Psoriasis", ["Psoriasis"], ["Psoriasis"]),
    ("Depressive disorders", ["Depression"], ["Depressive disorders"]),
    ("Crohn's disease", ["Crohn's Disease"], ["Crohn's disease"]),
    ("Alzheimer's & other dementias", ["Dementia"], ["Alzheimer's disease and other dementias"]),
    ("Parkinson's disease", ["Parkinson's Disease"], ["Parkinson's disease"]),
    ("Lung cancer", ["Lung Cancer"], ["Tracheal, bronchus, and lung cancer"]),
    ("Prostate cancer", ["Prostate Cancer"], ["Prostate cancer"]),
    ("Colorectal cancer", ["Colorectal Cancer"], ["Colon and rectum cancer"]),
    ("Liver cancer", ["Liver Cancer"], ["Liver cancer"]),
    ("Brain & CNS cancer", ["Brain Cancer"], ["Brain and central nervous system cancer"]),
    ("Multiple sclerosis", ["Multiple Sclerosis"], ["Multiple sclerosis"]),
    ("Breast cancer", ["Breast Cancer"], ["Breast cancer"]),
    # added 2026-12-17 with the papers-vs-burden scatterplot's switch to every named GBD disease (176); same rule, applied to the 56
    ("Hepatitis A", ["Hepatitis - A"], ["Acute hepatitis A"]),
    ("Urinary tract infections", ["Urinary Infection"], ["Urinary tract infections and interstitial nephritis"]),
    ("Infertility", ["Infertility"], ["Female infertility", "Male infertility"]),
    ("Sudden infant death syndrome", ["Sudden Infant Death Syndrome"], ["Sudden infant death syndrome"]),
    ("Uterine cancer", ["Uterine Cancer"], ["Uterine cancer"]),
    ("Hodgkin lymphoma", ["Hodgkin's Disease"], ["Hodgkin lymphoma"]),
    ("Neuroblastoma", ["Neuroblastoma"], ["Neuroblastoma and other peripheral nervous cell tumors"]),
    ("Skin cancer (melanoma + non-melanoma)", ["Skin Cancer"], ["Malignant skin melanoma", "Non-melanoma skin cancer"]),
]
# group (common worldwide / mainly low-income regions) and category come from the papers-vs-burden scatterplot;
# Diabetes combines its type 1 and type 2 rows
PARTS = {"Diabetes (type 1 + type 2)": ["Type 1 diabetes", "Type 2 diabetes"],
         "Skin cancer (melanoma + non-melanoma)": ["Melanoma", "Non-melanoma skin cancer"]}
MECFS_CAT = "Chronic Fatigue Syndrome (ME/CFS)"
LC_CAT = "Post-Acute Sequelae of SARS-CoV-2 infection (PASC) including Long COVID"
# RECOVER, NIH's main long COVID programme, is paid from pandemic money and left out of NIH's long COVID category
# (footnote 11). NIH's December 2024 plan gives it $662M ($515M + $147M reallocated) over FY2025-2029, with no split by
# year; RePORTER does not show where it went (see README). Estimate for FY2025: the plan spread evenly.
RECOVER_FY2025 = 662 / 5
# the four groups of the papers-vs-burden scatterplot: (label, short, RCDC categories, US model key, route, label in BVR)
GROUPS = [
    ("Non-COVID (classic) ME/CFS", "Classic ME/CFS", [MECFS_CAT], "A_daly", None, "m"),
    ("All ME/CFS (classic + post-COVID)", "All ME/CFS", [MECFS_CAT], "tot_daly", "both", "m"),
    ("Long COVID, incl. post-COVID ME", "Long COVID", [LC_CAT], "lc_daly", "both", "l"),
    ("Long COVID + non-COVID ME/CFS", "Long COVID + classic ME/CFS", [LC_CAT, MECFS_CAT], "mix_daly", "both", "l"),
]
BVR_ROWS = {r["label"]: r for r in json.load(open(BVR))["rows"]}


def funding():
    """{category: $M in FY2025}."""
    return {r["category"]: float(r["fy2025"]) for r in csv.DictReader(open(RCDC)) if r["fy2025"]}


def dalys():
    """{view: {cause: (val, lo, hi)}}: DALYs, 2023, all ages, both sexes, from every GBD file in gbd/ (rows must agree)."""
    out = {v: {} for v in VIEWS}
    loc = {l: v for v, l in VIEWS.items()}
    for p in sorted(glob.glob(os.path.join(ROOT, "gbd", "IHME-GBD_*.csv"))):
        for r in csv.DictReader(open(p)):
            if (r["location_name"] in loc and r["measure_name"].startswith("DALYs") and r["metric_name"] == "Number"
                    and r["year"] == "2023" and r["age_name"] == "All ages" and r["sex_name"] == "Both"):
                o = out[loc[r["location_name"]]]
                v = (float(r["val"]), float(r["lower"]), float(r["upper"]))
                if r["cause_name"] in o and abs(o[r["cause_name"]][0] - v[0]) > 1e-6 * max(v[0], 1):
                    sys.exit(f"GBD files disagree for {r['location_name']}, {r['cause_name']}")
                o[r["cause_name"]] = v
    return out


def burden(causes, D):
    """Sum of causes ("-" subtracts). Ranges: summed bounds, scaled to the net value when something is subtracted."""
    d = lo = hi = 0.0
    for c in causes:
        s, c = (-1, c[1:]) if c.startswith("-") else (1, c)
        d += s * D[c][0]
        if s > 0:
            lo += D[c][1]; hi += D[c][2]
    if any(c.startswith("-") for c in causes):
        pos = sum(D[c][0] for c in causes if not c.startswith("-"))
        lo, hi = lo * d / pos, hi * d / pos
    return d, lo, hi


def rows():
    F, DD = funding(), dalys()
    out = []
    for label, cats, causes in MATCH:
        if any(x not in BVR_ROWS for x in PARTS.get(label, [label])):   # match check rule 7 (burden not comparable)
            print(f"{label}: left out, as on the papers-vs-burden scatterplot (match check, rule 7)")
            continue
        miss = [c for c in cats if c not in F] + [c for v in VIEWS for c in causes if c not in DD[v]]
        if miss:
            sys.exit(f"{label}: missing {miss}")
        src = [BVR_ROWS[x] for x in PARTS.get(label, [label])]
        r = {"label": label, "short": label, "kind": "g" if src[0]["gh"] else "c", "cat": src[0]["cat"],
             "funding": sum(F[c] for c in cats), "rcdc": "; ".join(cats), "gbd": "; ".join(causes), "match": "rule"}
        for v in VIEWS:
            r[v] = burden(causes, DD[v]) + (1.96,)
        out.append(r)
    us = json.load(open(MODEL))["criteria"]["CCC"]["nat"]["United States"]["2026"]
    glob_ = BVR_ROWS
    for label, short, cats, key, route, kind in GROUPS:
        q = us[key][route] if route else us[key]   # [p5, median, p95, mean]
        g = glob_[label]
        out.append({"label": label, "short": short, "kind": kind, "cat": "ME/CFS or long COVID",
                    "funding": sum(F[c] for c in cats) + (RECOVER_FY2025 if LC_CAT in cats else 0),
                    "rcdc": "; ".join(cats) + (" + RECOVER estimate ($662M over FY2025-2029 / 5)" if LC_CAT in cats else ""),
                    "gbd": "ME/CFS model (CCC)", "match": "model",
                    "us": (q[1], q[0], q[2], 1.6449), "global": (g["d"], g["lo"], g["hi"], 1.6449)})
    return out


def fit(x, y):
    mx, my = x.mean(-1, keepdims=True), y.mean(-1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        b = ((x - mx) * (y - my)).sum(-1) / ((x - mx) ** 2).sum(-1)
    return my[..., 0] - b * mx[..., 0], b


def analyse(R, view, rng):
    """As expanded/shortfalls.py, without counting noise (funding is not a count). Per row and trend: shortfall and
    90% range in r[view + "_" + ref]; r[view + "_rank"] against the default trend (common worldwide; all comparators for
    the low-income diseases): comparators and All ME/CFS among those, the other rows among the comparators + itself."""
    ok = np.array([r[view][0] > 0 and r["funding"] > 0 for r in R])   # no funding (Horizon Europe): no shortfall
    kind = np.array([r["kind"] for r in R])
    d = np.array([max(r[view][0], 1e-9) for r in R]); f = np.array([max(r["funding"], 1e-9) for r in R])
    f0 = np.array([r["funding"] for r in R], float)
    sig = np.array([math.log(r[view][2] / r[view][1]) / (2 * r[view][3]) if r[view][1] > 0 else 0 for r in R])
    x, y = np.log10(d), np.log10(f)
    xs = np.log10(d[None, :] * np.exp(rng.normal(0, 1, (DRAWS, len(R))) * sig[None, :]))
    ys = np.broadcast_to(y, xs.shape)
    fits = {}
    for ref, m in {"common": kind == "c", "all": (kind == "c") | (kind == "g"), "own": kind == "g"}.items():
        idx = np.where(m & ok)[0]
        a, b = fit(x[idx], y[idx])
        r2 = 1 - ((y[idx] - a - b * x[idx]) ** 2).sum() / ((y[idx] - y[idx].mean()) ** 2).sum()
        fits[ref] = {"a": float(a), "b": float(b), "r2": float(r2), "n": len(idx)}
        B = idx[rng.integers(0, len(idx), (DRAWS, len(idx)))]
        aa, bb = fit(np.take_along_axis(xs, B, 1), np.take_along_axis(ys, B, 1))
        with np.errstate(invalid="ignore", over="ignore"):
            s = 10 ** (aa[:, None] + bb[:, None] * xs) / f
        s = np.where(np.isfinite(s), s, np.nan)   # a resample of the few low-income diseases can repeat one: no slope
        # absolute shortfall (trend - actual, $M a year; added 2026-12-19 from the same draws, so nothing else moved):
        # defined also with no funding (then it is the trend itself)
        with np.errstate(invalid="ignore", over="ignore"):
            g = 10 ** (aa[:, None] + bb[:, None] * xs) - f0
        g = np.where(np.isfinite(g), g, np.nan)
        for i, r in enumerate(R):
            r[f"{view}_{ref}"] = ((float(10 ** (a + b * x[i]) / f[i]), float(np.nanpercentile(s[:, i], 5)),
                                   float(np.nanpercentile(s[:, i], 95))) if ok[i] else None)
            r[f"{view}_{ref}_g"] = ((float(np.nanpercentile(g[:, i], 5)), float(np.nanpercentile(g[:, i], 95)))
                                    if r[view][0] > 0 else None)
    sf = {id(r): r[f"{view}_{'all' if r['kind'] == 'g' else 'common'}"] for r in R}
    comp = [r for r in R if r["kind"] in "cg" and sf[id(r)]]
    pool = comp + [r for r in R if r["short"] == "All ME/CFS"]
    for r in R:
        if not sf[id(r)] or r["kind"] == "h":
            r[f"{view}_rank"] = None
            continue
        p = pool if r in pool else comp + [r]
        r[f"{view}_rank"] = 1 + sum(sf[id(q)][0] > sf[id(r)][0] for q in p if q is not r)
    return fits


def write(R):
    g = lambda v: "" if v is None else float(f"{v:.4g}")
    cols = ["disease", "short", "kind", "group", "nih_funding_musd_fy2025"]
    for v in VIEWS:
        cols += [f"{v}_dalys", f"{v}_dalys_lo", f"{v}_dalys_hi", f"{v}_rank"]
        for ref in REFS:
            cols += [f"{v}_shortfall_{ref}", f"{v}_p5_{ref}", f"{v}_p95_{ref}", f"{v}_g5_{ref}", f"{v}_g95_{ref}"]
    cols += ["rcdc_categories", "gbd_causes", "match"]
    with open(OUT, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        key = lambda r: -(r["us_common"] or (0,))[0]
        for r in sorted(R, key=key):
            row = [r["label"], r["short"], r["kind"], r["cat"], g(r["funding"])]
            for v in VIEWS:
                row += [g(r[v][0]), g(r[v][1]), g(r[v][2]), "" if r[f"{v}_rank"] is None else r[f"{v}_rank"]]
                for ref in REFS:
                    row += [g(x) for x in (r[f"{v}_{ref}"] or (None, None, None))]
                    row += [g(x) for x in (r[f"{v}_{ref}_g"] or (None, None))]
            w.writerow(row + [r["rcdc"], r["gbd"], r["match"]])


if __name__ == "__main__":
    R = rows()
    rng = np.random.default_rng(SEED)
    print(f"RCDC file: {os.path.relpath(RCDC, ROOT)}; FY2025")
    for view in VIEWS:
        fits = analyse(R, view, rng)
        print(f"== {view} burden")
        for k, v in fits.items():
            print(f"  trend {k} ({v['n']}): log10($M) = {v['a']:.3f} + {v['b']:.3f} x log10(DALYs); R2 = {v['r2']:.3f}")
        for r in R:
            if r["kind"] in "hmlg" and r[f"{view}_common"]:
                c, al = r[f"{view}_common"], r[f"{view}_all"]
                print(f"  {r['short']}: ${r['funding']:.1f}M, {r[view][0]:.3g} DALYs; vs common {c[0]:.2f}x ({c[1]:.1f}-{c[2]:.1f}); "
                      f"vs all {al[0]:.2f}x ({al[1]:.1f}-{al[2]:.1f}); rank {r[f'{view}_rank']}")
        cs = sorted([r for r in R if r["kind"] == "c" and r[f"{view}_common"]], key=lambda r: -r[f"{view}_common"][0])
        print("  below:", [(r["label"], round(r[f"{view}_common"][0], 1)) for r in cs[:8]])
        print("  above:", [(r["label"], round(r[f"{view}_common"][0], 2)) for r in cs[-6:]])
    write(R)
