"""NIH funding vs disease burden (US or global): match NIH's RCDC categories to GBD causes, fit trends, place ME/CFS and
long COVID. Same method and groups as the papers and trials charts (expanded/shortfalls.py).

Run from the repo root: python3 -I nih_funding/analyse.py   (after fetch.py), then python3 -I tools/build_catalog.py
Inputs: nih_funding/nih_rcdc_<date>.csv (fetch.py); GBD 2023 DALYs (US and global) from gbd/; ME/CFS and long COVID
burden from the ME/CFS model: US from global_burden/model_output_2026-11-28.json, global as in the 120-disease chart
(expanded/burden_interactive_2021-2025.json).
Output: nih_funding/funding_vs_burden_fy2025.csv, one row per disease or group, read by funding_burden_interactive.html.

Method (see README):
- Funding: NIH's FY2025 RCDC figure. Long COVID adds an estimate for RECOVER, which NIH leaves out of its long COVID
  category (footnote 11; see RECOVER below).
- Matching: NIH's own matching of RCDC categories to GBD causes (2019 report, "Burden 2017 Matching_Final.xlsx"),
  minus broad groups (Cancer, Heart Disease, Lung, Digestive Diseases, Injury, Mental Illness, Nutrition, Substance
  Abuse), nested duplicates (Anorexia inside Eating Disorders, Headaches next to Migraine, Hodgkin's inside Lymphoma,
  Preterm inside Neonatal, Drug Abuse (NIDA only) next to Opioids and Methamphetamine) and the hepatitis categories
  (NIH matched them to acute hepatitis only). Clean one-to-one matches NIH did not have are added ("added").
  EXCLUDE leaves out neck pain, low back pain and alcohol use disorders (category and burden cover different things),
  injuries (interpersonal violence, self-harm) and risk factors (Hypertension).
- Groups: "mainly low-income regions" is the list of the 120-disease charts; the rest are "common worldwide".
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

# label, RCDC categories (summed), GBD causes (summed; "-" subtracts), source
MATCH = [
    ("Alcohol use disorders", ["Alcoholism, Alcohol Use and Health"], ["Alcohol use disorders"], "NIH"),
    ("Alzheimer's and other dementias", ["Alzheimer's Disease including Alzheimer's Disease Related Dementias (AD/ADRD)"],
     ["Alzheimer's disease and other dementias"], "NIH, AD/ADRD"),
    ("Anxiety disorders", ["Anxiety Disorders"], ["Anxiety disorders"], "NIH"),
    ("ADHD", ["Attention Deficit Hyperactivity Disorder (ADHD)"], ["Attention-deficit/hyperactivity disorder"], "NIH"),
    ("Autism", ["Autism"], ["Autism spectrum disorders"], "NIH"),
    ("Brain cancer", ["Brain Cancer"], ["Brain and central nervous system cancer"], "NIH"),
    ("Breast cancer", ["Breast Cancer"], ["Breast cancer"], "NIH"),
    ("Cervical cancer", ["Cervical Cancer"], ["Cervical cancer"], "NIH"),
    ("Cirrhosis and chronic liver disease", ["Chronic Liver Disease and Cirrhosis"], ["Cirrhosis and other chronic liver diseases"], "NIH"),
    ("COPD", ["Chronic Obstructive Pulmonary Disease"], ["Chronic obstructive pulmonary disease"], "NIH"),
    ("Colorectal cancer", ["Colorectal Cancer"], ["Colon and rectum cancer"], "NIH"),
    ("Oral disorders", ["Dental, Oral, and Craniofacial Disease"], ["Oral disorders"], "NIH"),
    ("Depression", ["Depression"], ["Depressive disorders"], "NIH"),
    ("Diabetes", ["Diabetes"], ["Diabetes mellitus"], "NIH"),
    ("Gallbladder disease", ["Digestive Diseases - (Gallbladder)"], ["Gallbladder and biliary diseases"], "NIH"),
    ("Peptic ulcer", ["Digestive Diseases - (Peptic Ulcer)"], ["Peptic ulcer disease"], "NIH"),
    ("Down syndrome", ["Down Syndrome"], ["Down syndrome"], "NIH"),
    ("Eating disorders", ["Eating Disorders"], ["Eating disorders"], "NIH"),
    ("Endometriosis", ["Endometriosis"], ["Endometriosis"], "NIH"),
    ("Epilepsy", ["Epilepsy"], ["Idiopathic epilepsy"], "NIH"),
    ("Uterine fibroids", ["Fibroid Tumors (Uterine)"], ["Uterine fibroids"], "NIH"),
    ("Coronary heart disease", ["Heart Disease - Coronary Heart Disease"], ["Ischemic heart disease"], "NIH"),
    ("HIV/AIDS", ["HIV/AIDS"], ["HIV/AIDS"], "NIH"),
    ("Hypertensive heart disease", ["Hypertension"], ["Hypertensive heart disease"], "NIH"),
    ("Infertility", ["Infertility"], ["Male infertility", "Female infertility"], "NIH"),
    ("Inflammatory bowel disease", ["Inflammatory Bowel Disease"], ["Inflammatory bowel disease"], "NIH"),
    ("Chronic kidney disease", ["Kidney Disease"], ["Chronic kidney disease"], "NIH"),
    ("Liver cancer", ["Liver Cancer"], ["Liver cancer"], "NIH"),
    ("Lung cancer", ["Lung Cancer"], ["Tracheal, bronchus, and lung cancer"], "NIH"),
    ("Lymphoma", ["Lymphoma"], ["Non-Hodgkin lymphoma", "Hodgkin lymphoma"], "NIH"),
    ("Macular degeneration", ["Macular Degeneration"], ["Age-related macular degeneration"], "NIH"),
    ("Amphetamine use disorders", ["Methamphetamine"], ["Amphetamine use disorders"], "NIH"),
    ("Migraine", ["Migraine"], ["Migraine"], "NIH"),
    ("Multiple sclerosis", ["Multiple Sclerosis"], ["Multiple sclerosis"], "NIH"),
    ("Otitis media", ["Otitis Media"], ["Otitis media"], "NIH"),
    ("Ovarian cancer", ["Ovarian Cancer"], ["Ovarian cancer"], "NIH"),
    ("Pancreatic cancer", ["Pancreatic Cancer"], ["Pancreatic cancer"], "NIH"),
    ("Parkinson's disease", ["Parkinson's Disease"], ["Parkinson's disease"], "NIH"),
    ("Neonatal disorders", ["Perinatal Period - Conditions Originating in Perinatal Period"], ["Neonatal disorders"], "NIH"),
    ("Pneumonia", ["Pneumonia"], ["Lower respiratory infections"], "NIH"),
    ("Opioid use disorders", ["Opioid Misuse and Addiction"], ["Opioid use disorders"], "NIH, newer category"),
    ("Prostate cancer", ["Prostate Cancer"], ["Prostate cancer"], "NIH"),
    ("Psoriasis", ["Psoriasis"], ["Psoriasis"], "NIH"),
    ("Rheumatoid arthritis", ["Rheumatoid Arthritis"], ["Rheumatoid arthritis"], "NIH"),
    ("Schizophrenia", ["Schizophrenia"], ["Schizophrenia"], "NIH"),
    ("Sexually transmitted infections", ["Sexually Transmitted Infections"], ["Sexually transmitted infections excluding HIV"], "NIH"),
    ("Sickle cell disease", ["Sickle Cell Disease"], ["Sickle cell disorders", "Sickle cell trait"], "NIH"),
    ("Stroke", ["Stroke"], ["Stroke"], "NIH"),
    ("Sudden infant death", ["Sudden Infant Death Syndrome"], ["Sudden infant death syndrome"], "NIH"),
    ("Suicide and self-harm", ["Suicide"], ["Self-harm"], "NIH"),
    ("Tuberculosis", ["Tuberculosis"], ["Tuberculosis"], "NIH"),
    ("Urologic diseases", ["Urologic Diseases"], ["Urinary diseases and male infertility", "-Male infertility"], "NIH"),
    ("Uterine cancer", ["Uterine Cancer"], ["Uterine cancer"], "NIH"),
    ("Interpersonal violence", ["Violence Research"], ["Interpersonal violence"], "NIH"),
    # one-to-one matches not in NIH's 2019 list
    ("ALS", ["Amyotrophic Lateral Sclerosis (ALS)"], ["Motor neuron disease"], "added"),
    ("Bipolar disorder", ["Bipolar Disorder"], ["Bipolar disorder"], "added"),
    ("COVID-19", ["Coronaviruses"], ["COVID-19"], "added"),
    ("Esophageal cancer", ["Esophageal Cancer"], ["Esophageal cancer"], "added"),
    ("Stomach cancer", ["Stomach Cancer"], ["Stomach cancer"], "added"),
    ("Skin cancer", ["Skin Cancer"], ["Malignant skin melanoma", "Non-melanoma skin cancer"], "added"),
    ("Low back pain", ["Back Pain"], ["Low back pain"], "added"),
    ("Neck pain", ["Neck Pain"], ["Neck pain"], "added"),
    ("Osteoarthritis", ["Osteoarthritis"], ["Osteoarthritis"], "added"),
    ("Atopic dermatitis", ["Eczema / Atopic Dermatitis"], ["Atopic dermatitis"], "added"),
    ("PCOS", ["Polycystic Ovary Syndrome (PCOS)"], ["Polycystic ovarian syndrome"], "added"),
    ("Cocaine use disorders", ["Cocaine"], ["Cocaine use disorders"], "added"),
    ("Congenital heart disease", ["Congenital Heart Disease"], ["Congenital heart anomalies"], "added"),
    ("Pulmonary hypertension", ["Pulmonary Hypertension"], ["Pulmonary Arterial Hypertension"], "added"),
    ("Hearing loss", ["Hearing Loss"], ["Age-related and other hearing loss"], "added"),
    ("Thalassemia", ["Cooley's Anemia"], ["Thalassemias"], "added"),
    ("Maternal disorders", ["Maternal Morbidity and Mortality"], ["Maternal disorders"], "added"),
    ("Pulmonary fibrosis and sarcoidosis", ["Pulmonary Fibrosis", "Sarcoidosis"],
     ["Interstitial lung disease and pulmonary sarcoidosis"], "added"),
    # NIH matched malaria too; it has no US burden (GBD: 0 DALYs), so it shows only with global burden
    ("Malaria", ["Malaria"], ["Malaria"], "NIH"),
]

# Matched but left out, as in the 120-disease charts (expanded/README.md), because the funding category and the burden
# cover different things: neck pain and low back pain are loosely bounded, and most research on them is filed under
# broader categories (Chronic Pain, Pain Research), so their own categories ($4M and $80M) miss most of it; the alcohol
# category covers all research on drinking and its effects (roughly NIAAA's portfolio), while the burden is the
# disorder alone. Tension-type headache and conduct disorder, the other two left out there, have no RCDC category.
# Injuries are left out (interpersonal violence, suicide and self-harm), and so are risk factors (NIH's Hypertension
# category, matched to hypertensive heart disease): user's choice, 2026-12-02.
EXCLUDE = {"Neck pain", "Low back pain", "Alcohol use disorders", "Interpersonal violence", "Suicide and self-harm",
           "Hypertensive heart disease"}
MECFS_CAT = "Chronic Fatigue Syndrome (ME/CFS)"
LC_CAT = "Post-Acute Sequelae of SARS-CoV-2 infection (PASC) including Long COVID"
# RECOVER, NIH's main long COVID programme, is paid from pandemic money and left out of NIH's long COVID category
# (footnote 11). NIH's December 2024 plan gives it $662M ($515M + $147M reallocated) over FY2025-2029, with no split by
# year; RePORTER does not show where it went (see README). Estimate for FY2025: the plan spread evenly.
RECOVER_FY2025 = 662 / 5
# the four groups of the 120-disease chart: (label, short, RCDC categories, US model key, route, label in BVR)
GROUPS = [
    ("Non-COVID (classic) ME/CFS", "Classic ME/CFS", [MECFS_CAT], "A_daly", None, "m"),
    ("All ME/CFS (classic + post-COVID)", "All ME/CFS", [MECFS_CAT], "tot_daly", "both", "m"),
    ("Long COVID, incl. post-COVID ME", "Long COVID", [LC_CAT], "lc_daly", "both", "l"),
    ("Long COVID + non-COVID ME/CFS", "Long COVID + classic ME/CFS", [LC_CAT, MECFS_CAT], "mix_daly", "both", "l"),
]
CANCER = {"Brain cancer", "Breast cancer", "Cervical cancer", "Colorectal cancer", "Liver cancer", "Lung cancer", "Lymphoma",
          "Ovarian cancer", "Pancreatic cancer", "Prostate cancer", "Uterine cancer", "Esophageal cancer", "Stomach cancer",
          "Skin cancer"}
INFECTIOUS = {"HIV/AIDS", "Pneumonia", "Otitis media", "Sexually transmitted infections", "Tuberculosis", "COVID-19", "Malaria"}
MATNEO = {"Neonatal disorders", "Sudden infant death", "Maternal disorders"}
# "mainly low-income regions": the list of the 120-disease charts (expanded/README.md); of the matched diseases only
# these four are on it
LOW_INCOME = {"Tuberculosis", "Sickle cell disease", "Thalassemia", "Malaria"}


def cat_of(label):
    return ("Cancer" if label in CANCER else "Infectious" if label in INFECTIOUS else "Maternal/neonatal" if label in MATNEO
            else "NCD")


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
    for label, cats, causes, src in MATCH:
        if label in EXCLUDE:
            continue
        miss = [c for c in cats if c not in F] + [c.lstrip("-") for v in VIEWS for c in causes if c.lstrip("-") not in DD[v]]
        if miss:
            sys.exit(f"{label}: missing {miss}")
        kind = "h" if label == "HIV/AIDS" else "g" if label in LOW_INCOME else "c"
        r = {"label": label, "short": label, "kind": kind, "cat": cat_of(label), "funding": sum(F[c] for c in cats),
             "rcdc": "; ".join(cats), "gbd": "; ".join(causes), "match": src}
        for v in VIEWS:
            r[v] = burden(causes, DD[v]) + (1.96,)
        out.append(r)
    us = json.load(open(MODEL))["criteria"]["CCC"]["nat"]["United States"]["2026"]
    glob_ = {r["label"]: r for r in json.load(open(BVR))["rows"]}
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
    ok = np.array([r[view][0] > 0 for r in R])
    kind = np.array([r["kind"] for r in R])
    d = np.array([max(r[view][0], 1e-9) for r in R]); f = np.array([r["funding"] for r in R])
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
        for i, r in enumerate(R):
            r[f"{view}_{ref}"] = ((float(10 ** (a + b * x[i]) / f[i]), float(np.nanpercentile(s[:, i], 5)),
                                   float(np.nanpercentile(s[:, i], 95))) if ok[i] else None)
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
            cols += [f"{v}_shortfall_{ref}", f"{v}_p5_{ref}", f"{v}_p95_{ref}"]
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
