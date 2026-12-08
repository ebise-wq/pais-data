"""Early death (YLL) in ME/CFS and long COVID: an estimate from the literature, for the burden model.

Years of life lost per person per year = excess deaths per person per year x standard life expectancy at the
age of death (GBD reference life table). Excess deaths come in three parts, each from its own evidence:
  1. suicide: background suicide rate x (relative risk - 1); relative risk pooled from cohort studies;
  2. deaths from ME/CFS itself (malnutrition, complications of very severe illness): death certificates that
     mention ME/CFS in England and Wales (ONS), corrected for under-recording, per person with ME/CFS there;
  3. all other deaths: background rate minus suicide x (relative risk - 1); relative risk close to 1, from
     cohort studies of all-cause mortality.
Long COVID without ME: parts 1 and 3 only, with its own ranges. Ages and sexes follow the model's age
profiles and the world population. The README ("Early death") gives the evidence for every range.

Inputs:
  UN WPP 2024 R package data (mx1dt, popAge1dt):
    git clone --depth 1 --filter=blob:none --sparse https://github.com/PPgp/wpp2024 wpp2024
    cd wpp2024 && git sparse-checkout set --no-cone data/mx1dt.rda data/popAge1dt.rda
  WHO Global Health Estimates 2021, suicide rates by country, age and sex (GHO API, indicator SDGSUICIDE),
  and ISO 3166 codes (github.com/lukes/ISO-3166-Countries-with-Regional-Codes); both fetched into cache/.
Usage (from the repo root): python3 -I global_burden/mortality.py path/to/wpp2024
Prints the results; nothing is written except the cache.
"""
import csv, json, os, sys, urllib.request
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rda_reader

CACHE = os.path.join(HERE, "cache"); os.makedirs(CACHE, exist_ok=True)
N = 200_000
rng = np.random.default_rng(85258070)          # drawn with a random number generator on 2026-12-08

def logn(lo, hi):
    """Lognormal with lo and hi as its 5th and 95th percentiles (as in me_model.py)."""
    mu = (np.log(lo) + np.log(hi)) / 2; sd = (np.log(hi) - np.log(lo)) / (2 * 1.6448536)
    return rng.lognormal(mu, sd, N)

def cached(name, url):
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        urllib.request.urlretrieve(url, path)
    return path

# ---------- background rates, world, by single year of age and sex ----------
wpp = sys.argv[1]
mx = rda_reader.load(os.path.join(wpp, "data", "mx1dt.rda"))["mx1dt"]
pp = rda_reader.load(os.path.join(wpp, "data", "popAge1dt.rda"))["popAge1dt"]
cc, yr, ag = (np.array(mx[k]).astype(int) for k in ("country_code", "year", "age"))
w = (cc == 900) & (yr == 2023)
o = np.argsort(ag[w]); ages = ag[w][o]
MX = {"F": np.array(mx["mxF"])[w][o], "M": np.array(mx["mxM"])[w][o]}          # all-cause deaths per person-year
pc, py, pa = (np.array(pp[k]).astype(int) for k in ("country_code", "year", "age"))
POPS = {"F": np.array(pp["popF"]), "M": np.array(pp["popM"])}
POP = {s: np.array([POPS[s][(pc == 900) & (py == 2023) & (pa == a)].sum() for a in ages]) for s in "FM"}

iso = {r["alpha-3"]: int(r["country-code"]) for r in csv.DictReader(open(cached(
    "iso3166.csv", "https://raw.githubusercontent.com/lukes/ISO-3166-Countries-with-Regional-Codes/master/all/all.csv")))}
GROUPS = {"15-19": (15, 19), "20-29": (20, 29), "30-39": (30, 39), "40-49": (40, 49), "50-59": (50, 59),
          "60-69": (60, 69), "70PLUS": (70, 200)}
sui_rate = {}
for g, (a, b) in GROUPS.items():
    url = ("https://ghoapi.azureedge.net/api/SDGSUICIDE?$filter=TimeDim%20eq%202021%20and%20Dim2%20eq%20"
           f"'AGEGROUP_YEARS{g}'")
    rows = json.load(open(cached(f"who_suicide_2021_{g}.json", url)))["value"]
    for s, code in (("F", "SEX_FMLE"), ("M", "SEX_MLE")):
        num = den = 0.0
        for x in rows:
            if x["Dim1"] != code or x["SpatialDim"] not in iso: continue
            n = POPS[s][(pc == iso[x["SpatialDim"]]) & (py == 2021) & (pa >= a) & (pa <= b)].sum()
            num += x["NumericValue"] / 1e5 * n; den += n
        sui_rate[(g, s)] = num / den          # population-weighted world rate
def sui(age, s):
    for g, (a, b) in GROUPS.items():
        if a <= age <= b: return sui_rate[(g, s)]
    return 0.4 * sui_rate[("15-19", s)] if age >= 10 else 0.0
SUI = {s: np.array([sui(a, s) for a in ages]) for s in "FM"}

# GBD reference life table (standard life expectancy at each age; 88.9 years at birth)
LT_AGE = [0, 1, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95]
LT_E = [88.87, 88.00, 84.03, 79.04, 74.07, 69.09, 64.13, 59.17, 54.23, 49.30, 44.40, 39.59, 34.84, 30.19,
        25.65, 21.29, 17.17, 13.40, 10.12, 7.48, 5.55]
LE = np.interp(ages + 0.5, LT_AGE, LT_E)

# ---------- who has it: the model's age profiles (medians, relative to 30-44) on the world population ----------
EDGES = [(0, 14), (15, 29), (30, 44), (45, 64), (65, 200)]
PROF_A = np.sqrt(np.array([[0.15, 0.55], [0.50, 1.00], [1, 1], [0.80, 1.20], [0.25, 0.70]])).prod(1)   # classic ME
PROF_B = np.sqrt(np.array([[0.12, 0.45], [0.60, 1.00], [1, 1], [0.90, 1.30], [0.40, 0.90]])).prod(1)   # post-COVID
def weights(prof, female):
    pr = np.zeros(len(ages))
    for (a, b), p in zip(EDGES, prof): pr[(ages >= a) & (ages <= b)] = p
    pr[ages < 5] = 0
    return {s: sh * pr * POP[s] / (pr * POP[s]).sum() for s, sh in (("F", female), ("M", 1 - female))}

def yll(wt, rr_s, rr_n, d_me):
    """Per person per year: (YLL suicide, YLL other causes, YLL from ME/CFS itself, excess deaths)."""
    S = sum((wt[s] * SUI[s] * LE).sum() for s in "FM")
    O = sum((wt[s] * (MX[s] - SUI[s]) * LE).sum() for s in "FM")
    L = sum((wt[s] * LE).sum() for s in "FM")
    dS = sum((wt[s] * SUI[s]).sum() for s in "FM"); dO = sum((wt[s] * (MX[s] - SUI[s])).sum() for s in "FM")
    return S * (rr_s - 1), O * (rr_n - 1), d_me * L, dS * (rr_s - 1) + dO * (rr_n - 1) + d_me

def q(x, f=1): return "  ".join(f"{v * f:.3g}" for v in np.percentile(x, [5, 50, 95]))

# ---------- ME/CFS (classic and post-COVID ME together) ----------
wt = weights(0.46 * PROF_A + 0.54 * PROF_B, 0.70)        # CCC: classic 19.7M, post-COVID 23.4M; about 70% women
bg_all = sum((wt[s] * MX[s]).sum() for s in "FM"); bg_sui = sum((wt[s] * SUI[s]).sum() for s in "FM")
rr_s = logn(1.4, 5.0)                    # suicide: pooled O/E 14/5.45 = 2.6 (1.4-4.3); fibromyalgia 3.4
rr_n = logn(0.95, 1.10)                  # other deaths: cohorts near 1 (CPRD 0.99, 0.91-1.09)
uk_cases = logn(90e3, 330e3)             # England and Wales, classic ME (CCC): model's UK figure x 0.88
under = logn(1.0, 5.0)                   # certificates that miss ME/CFS, net of incidental mentions
d_me = 62 / 5 * under / uk_cases         # ONS: 62 certificates mentioning ME/CFS in 2017-2021
yS, yO, yD, dth = yll(wt, rr_s, rr_n, d_me)
tot = yS + yO + yD
dw = logn(0.28, 0.45)                    # model's CCC average disability weight (0.36, 0.28-0.45)
print(f"ME/CFS cases: mean age {sum((wt[s] * (ages + .5)).sum() for s in 'FM'):.1f}, background deaths "
      f"{bg_all * 1e3:.2f}/1000, suicide {bg_sui * 1e5:.2f}/100,000 per year")
print("                                     5%   median   95%")
print("YLL per case-year, suicide         ", q(yS))
print("YLL per case-year, ME/CFS itself   ", q(yD))
print("YLL per case-year, other causes    ", q(yO))
print("YLL per case-year, total           ", q(tot))
print("excess deaths per 100,000 cases    ", q(dth, 1e5))
print("implied all-cause SMR              ", q(1 + dth / bg_all))
print("YLL as a share of YLD (CCC)        ", q(tot / dw, 100), "%")
print("  without 'other causes'           ", q((yS + yD) / dw, 100), "%")
print("  only deaths from ME/CFS itself   ", q(yD / dw, 100), "%  (GBD convention: suicide counts as self-harm)")
rk = lambda x: np.argsort(np.argsort(x))
r2 = {k: np.corrcoef(rk(v), rk(tot / dw))[0, 1] ** 2 for k, v in
      {"suicide risk": rr_s, "other-cause risk": rr_n, "ME/CFS deaths": d_me, "disability weight": dw}.items()}
print("share of uncertainty               ", {k: f"{100 * v / sum(r2.values()):.0f}%" for k, v in r2.items()})

# ---------- long COVID without ME ----------
wt2 = weights(PROF_B, 0.62)
rs2 = logn(1.0, 2.5)                     # suicide: no data on deaths; ideation and self-harm raised
rn2 = logn(0.96, 1.09)                   # other deaths: VA non-hospitalised years 2-3, IRR 0.97 and 1.01
yS2, yO2, _, dth2 = yll(wt2, rs2, rn2, 0.0)
tot2 = yS2 + yO2
dw2 = logn(0.12, 0.25)                   # long COVID without ME, by limitation level
print("\nLong COVID without ME")
print("YLL per case-year, total           ", q(tot2))
print("excess deaths per 100,000 cases    ", q(dth2, 1e5))
print("YLL as a share of YLD              ", q(tot2 / dw2, 100), "%", f" (below zero in {100 * (tot2 < 0).mean():.0f}% of draws)")
