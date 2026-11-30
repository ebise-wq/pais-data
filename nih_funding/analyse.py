"""NIH funding vs US disease burden: match NIH's RCDC categories to GBD causes, fit a trend, place ME/CFS and long COVID.

Run from the repo root: python3 -I nih_funding/analyse.py   (after fetch.py)
Inputs: nih_funding/nih_rcdc_<date>.csv (fetch.py); US DALYs from the national GBD 2023 files in gbd/;
ME/CFS and long COVID US burden from the ME/CFS model (global_burden/model_output_2026-11-28.json).
Outputs: nih_funding/funding_vs_burden_us_fy2023-2025.csv (one row per matched disease, plus ME/CFS and long COVID),
nih_funding/funding_vs_dalys_us.png (portrait), wide/ (landscape) and solid/ copies. Checks are printed.

Method (see README):
- Funding: mean NIH funding a year over FY2023-FY2025 (Skin Cancer: FY2024-2025, its first years), all on NIH's current (FY2025) method: FY2023 and FY2024 use
  NIH's recalculated amounts where it gives them (footnote 16).
- Matching: NIH's own matching of RCDC categories to GBD causes (2019 report, "Burden 2017 Matching_Final.xlsx"),
  minus broad groups (Cancer, Heart Disease, Lung, Digestive Diseases, Injury, Mental Illness, Nutrition, Substance
  Abuse) and nested duplicates (Anorexia inside Eating Disorders, Headaches next to Migraine, Hodgkin's inside
  Lymphoma, Preterm inside Neonatal, Drug Abuse (NIDA only) next to Opioids and Methamphetamine), and minus the
  hepatitis categories (NIH matched them to acute hepatitis only) and malaria (no US burden). Some clean one-to-one
  matches NIH did not have are added (marked "added").
- Trend: least squares of log10(funding) on log10(US DALYs) over the matched diseases, without HIV/AIDS (NIH reports
  its whole AIDS budget, overhead included, footnote 8), ME/CFS and long COVID.
- Shortfall = trend at the burden / actual funding. 90% range: 4,000 draws, each a bootstrap resample of the diseases
  and a burden drawn from a lognormal fitted to the 90% range.
"""
import csv, glob, json, math, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RCDC = sorted(glob.glob(os.path.join(HERE, "nih_rcdc_20??-??-??.csv")))[-1]
MODEL = os.path.join(ROOT, "global_burden", "model_output_2026-11-28.json")
OUT = os.path.join(HERE, "funding_vs_burden_us_fy2023-2025.csv")
SEED = 1825514938   # from a random number generator
DRAWS = 4000
Z90 = 1.6449
US = "United States of America"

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
]
MECFS_CAT = "Chronic Fatigue Syndrome (ME/CFS)"
LC_CAT = "Post-Acute Sequelae of SARS-CoV-2 infection (PASC) including Long COVID"
# RECOVER, NIH's main long COVID programme, is paid from American Rescue Plan money and left out of the PASC category
# (footnote 11): $1.15 billion over four years from FY2021 and $515 million over four years from FY2025 (NIH statements).
# Spread evenly, FY2023-2025 get 1150/4, 1150/4 and 515/4 million.
RECOVER = (1150 / 4 + 1150 / 4 + 515 / 4) / 3


def funding():
    """{category: mean $M a year FY2023-2025 on the current method}. Categories that start in FY2024 (Skin Cancer)
    use the years they have; at least two are needed."""
    out = {}
    for r in csv.DictReader(open(RCDC)):
        v = [float(x) for x in (r["fy2023_new_method"] or r["fy2023"], r["fy2024_new_method"] or r["fy2024"], r["fy2025"]) if x]
        if len(v) >= 2:
            out[r["category"]] = sum(v) / len(v)
    return out


def us_dalys():
    """{cause: (val, lo, hi)}: US DALYs, 2023, all ages, both sexes, from the national GBD files."""
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "gbd", "IHME-GBD_*.csv"))):
        for r in csv.DictReader(open(p)):
            if (r["location_name"] == US and r["measure_name"].startswith("DALYs") and r["metric_name"] == "Number"
                    and r["year"] == "2023" and r["age_name"] == "All ages" and r["sex_name"] == "Both"):
                v = (float(r["val"]), float(r["lower"]), float(r["upper"]))
                if r["cause_name"] in out and abs(out[r["cause_name"]][0] - v[0]) > 1e-6 * v[0]:
                    sys.exit(f"US rows differ between GBD files for {r['cause_name']}")
                out[r["cause_name"]] = v
    return out


def burden(causes, D):
    """Sum of causes ("-" subtracts). Ranges: summed bounds for sums; for a subtraction the bounds are scaled."""
    d = lo = hi = 0.0
    for c in causes:
        s, c = (-1, c[1:]) if c.startswith("-") else (1, c)
        v = D[c]
        d += s * v[0]
        if s > 0:
            lo += v[1]; hi += v[2]
    if any(c.startswith("-") for c in causes):   # scale the summed range of the positive causes to the net value
        pos = sum(D[c][0] for c in causes if not c.startswith("-"))
        lo, hi = lo * d / pos, hi * d / pos
    return d, lo, hi


CANCER = {"Brain cancer", "Breast cancer", "Cervical cancer", "Colorectal cancer", "Liver cancer", "Lung cancer", "Lymphoma",
          "Ovarian cancer", "Pancreatic cancer", "Prostate cancer", "Uterine cancer", "Esophageal cancer", "Stomach cancer",
          "Skin cancer"}
INFECTIOUS = {"HIV/AIDS", "Pneumonia", "Otitis media", "Sexually transmitted infections", "Tuberculosis", "COVID-19"}
MATNEO = {"Neonatal disorders", "Sudden infant death", "Maternal disorders"}
INJURY = {"Suicide and self-harm", "Interpersonal violence"}
# "mainly low-income regions": the same list as the 120-disease charts (expanded/README.md); of the matched diseases
# only these three are on it
LOW_INCOME = {"Tuberculosis", "Sickle cell disease", "Thalassemia"}


def cat_of(label):
    return ("Cancer" if label in CANCER else "Infectious" if label in INFECTIOUS else "Maternal/neonatal" if label in MATNEO
            else "Injuries" if label in INJURY else "NCD")


CANCER = {"Brain cancer", "Breast cancer", "Cervical cancer", "Colorectal cancer", "Liver cancer", "Lung cancer", "Lymphoma",
          "Ovarian cancer", "Pancreatic cancer", "Prostate cancer", "Uterine cancer", "Esophageal cancer", "Stomach cancer",
          "Skin cancer"}
INFECTIOUS = {"HIV/AIDS", "Pneumonia", "Otitis media", "Sexually transmitted infections", "Tuberculosis", "COVID-19"}
MATNEO = {"Neonatal disorders", "Sudden infant death", "Maternal disorders"}
INJURY = {"Suicide and self-harm", "Interpersonal violence"}
# "mainly low-income regions": the same list as the 120-disease charts (expanded/README.md); of the matched diseases
# only these three are on it
LOW_INCOME = {"Tuberculosis", "Sickle cell disease", "Thalassemia"}


def cat_of(label):
    return ("Cancer" if label in CANCER else "Infectious" if label in INFECTIOUS else "Maternal/neonatal" if label in MATNEO
            else "Injuries" if label in INJURY else "NCD")


def rows():
    F, D = funding(), us_dalys()
    out = []
    for label, cats, causes, src in MATCH:
        miss = [c for c in cats if c not in F] + [c.lstrip("-") for c in causes if c.lstrip("-") not in D]
        if miss:
            sys.exit(f"{label}: missing {miss}")
        d, lo, hi = burden(causes, D)
        kind = "h" if label == "HIV/AIDS" else "g" if label in LOW_INCOME else "c"
        out.append({"label": label, "short": label, "kind": kind, "cat": cat_of(label), "est": 0, "z": 1.96,
                    "funding": sum(F[c] for c in cats), "dalys": d, "lo": lo, "hi": hi, "rcdc": "; ".join(cats),
                    "gbd": "; ".join(causes), "match": src})
    m = json.load(open(MODEL))["criteria"]["CCC"]["nat"]["United States"]["2026"]
    me, lc = m["tot_daly"]["both"], m["lc_daly"]["both"]   # [p5, median, p95, mean]; CCC, both post-COVID routes
    grp = {"cat": "ME/CFS or long COVID", "z": 1.6449, "match": "model"}
    out.append({"label": "ME/CFS", "short": "ME/CFS", "kind": "m", "est": 0, "funding": F[MECFS_CAT], "dalys": me[1],
                "lo": me[0], "hi": me[2], "rcdc": MECFS_CAT, "gbd": "ME/CFS model, US, all ME/CFS (CCC)", **grp})
    out.append({"label": "Long COVID (NIH category, without RECOVER)", "short": "Long COVID", "kind": "l", "est": 0,
                "funding": F[LC_CAT], "dalys": lc[1], "lo": lc[0], "hi": lc[2], "rcdc": LC_CAT,
                "gbd": "ME/CFS model, US, long COVID incl. post-COVID ME", **grp})
    out.append({"label": "Long COVID with RECOVER (rough)", "short": "Long COVID + RECOVER", "kind": "l", "est": 1,
                "funding": F[LC_CAT] + RECOVER, "dalys": lc[1], "lo": lc[0], "hi": lc[2],
                "rcdc": LC_CAT + " + RECOVER spread evenly", "gbd": "ME/CFS model, US, long COVID incl. post-COVID ME", **grp})
    return out


def fit(x, y):
    mx, my = x.mean(-1, keepdims=True), y.mean(-1, keepdims=True)
    with np.errstate(invalid="ignore", divide="ignore"):
        b = ((x - mx) * (y - my)).sum(-1) / ((x - mx) ** 2).sum(-1)
    return my[..., 0] - b * mx[..., 0], b


def analyse(R):
    """As expanded/shortfalls.py, without counting noise (funding is not a count). For each trend (common worldwide,
    all comparators, low-income alone): trend, shortfall and 90% range for every row. Default reference: common
    worldwide for common diseases, ME/CFS and long COVID; all comparators for the low-income ones."""
    rng = np.random.default_rng(SEED)
    N = len(R)
    kind = np.array([r["kind"] for r in R])
    d = np.array([r["dalys"] for r in R]); f = np.array([r["funding"] for r in R])
    sig = np.log(np.array([r["hi"] for r in R]) / np.array([r["lo"] for r in R])) / (2 * np.array([r["z"] for r in R]))
    x, y = np.log10(d), np.log10(f)
    xs = np.log10(d[None, :] * np.exp(rng.normal(0, 1, (DRAWS, N)) * sig[None, :]))
    ys = np.broadcast_to(y, (DRAWS, N))
    fits = {}
    for name, m in {"common": kind == "c", "all": (kind == "c") | (kind == "g"), "own": kind == "g"}.items():
        idx = np.where(m)[0]
        a, b = fit(x[idx], y[idx])
        r2 = 1 - ((y[idx] - a - b * x[idx]) ** 2).sum() / ((y[idx] - y[idx].mean()) ** 2).sum()
        B = idx[rng.integers(0, len(idx), (DRAWS, len(idx)))]
        aa, bb = fit(np.take_along_axis(xs, B, 1), np.take_along_axis(ys, B, 1))
        with np.errstate(invalid="ignore", over="ignore"):
            s = 10 ** (aa[:, None] + bb[:, None] * xs) / f
        s = np.where(np.isfinite(s), s, np.nan)   # a resample of the 3 low-income diseases can repeat one: no slope
        t = 10 ** (a + b * x)
        fits[name] = {"a": float(a), "b": float(b), "r2": float(r2), "n": len(idx)}
        for i, r in enumerate(R):
            r[name] = (float(t[i]), float(t[i] / f[i]), float(np.nanpercentile(s[:, i], 5)), float(np.nanpercentile(s[:, i], 95)))
    for r in R:
        r["ref"] = "all" if r["kind"] == "g" else "common"
        r["trend"], r["shortfall"], r["p5"], r["p95"] = r[r["ref"]]
    # rank, each against its default trend: comparators and ME/CFS among those; the others among the comparators + itself
    comp = [r for r in R if r["kind"] in "cg"]
    pool = comp + [r for r in R if r["kind"] == "m"]
    for r in R:
        p = pool if r in pool else comp + [r]
        r["rank"] = 1 + sum(q["shortfall"] > r["shortfall"] for q in p if q is not r)
    return fits


def write(R):
    g = lambda v, n=4: float(f"{v:.{n}g}")
    cols = ["disease", "short", "kind", "group", "ringed", "nih_funding_musd_per_year", "us_dalys", "us_dalys_lo", "us_dalys_hi",
            "trend_funding_musd", "shortfall", "shortfall_p5", "shortfall_p95", "rank"]
    for k in ("common", "all", "own"):
        cols += [f"trend_{k}", f"shortfall_{k}", f"p5_{k}", f"p95_{k}"]
    cols += ["rcdc_categories", "gbd_causes", "match"]
    with open(OUT, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in sorted(R, key=lambda r: -r["shortfall"]):
            row = [r["label"], r["short"], r["kind"], r["cat"], r["est"], g(r["funding"]), g(r["dalys"]), g(r["lo"]), g(r["hi"]),
                   g(r["trend"]), g(r["shortfall"]), g(r["p5"]), g(r["p95"]), r["rank"]]
            for k in ("common", "all", "own"):
                row += [g(v) for v in r[k]]
            w.writerow(row + [r["rcdc"], r["gbd"], r["match"]])


if __name__ == "__main__":
    R = rows()
    fits = analyse(R)
    write(R)
    print(f"RCDC file: {os.path.relpath(RCDC, ROOT)}")
    for k, v in fits.items():
        print(f"trend {k} ({v['n']} diseases): log10($M) = {v['a']:.3f} + {v['b']:.3f} x log10(DALYs); R2 = {v['r2']:.3f}")
    for r in R:
        if r["kind"] in "hml":
            print(f"  {r['label']}: ${r['funding']:.1f}M, {r['dalys']:.3g} DALYs, trend ${r['trend']:.0f}M, "
                  f"{r['shortfall']:.2f}x below (90% {r['p5']:.1f}-{r['p95']:.1f}), rank {r['rank']}; vs all: {r['all'][1]:.1f}x ({r['all'][2]:.1f}-{r['all'][3]:.1f})")
    c = sorted([r for r in R if r["kind"] in "cg"], key=lambda r: -r["shortfall"])
    print("Furthest below / above:", [(r["label"], round(r["shortfall"], 1)) for r in c[:8]], [(r["label"], round(r["shortfall"], 2)) for r in c[-7:]])
