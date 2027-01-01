"""ME/CFS and long COVID global burden model, v11.8 (page v11.8; the numbers are those of v11.2, plus Japan, South Korea and Israel).
Monte Carlo, 300,000 draws, seed 20260821. Reads model_inputs_<date>.json (made by build_inputs.py) and
writes model_output_<date>.json, which global_burden/burden_interactive.html reads.
Run from the repo root: python3 -I global_burden/me_model.py   (about 1 minute; needs numpy and scipy)
2026-12-19: a second route for all long COVID (controlled cohorts), in out["lc"]["route2"]; its own random generator,
so every earlier number stays the same. Not yet on the page."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np
from scipy import stats

rng = np.random.default_rng(20260821)
N = 300_000

def logn(lo, hi, size=N, r=None):
    mu = (np.log(lo) + np.log(hi)) / 2
    sigma = (np.log(hi) - np.log(lo)) / (2 * 1.6448536)
    return (rng if r is None else r).lognormal(mu, sigma, size)

INPUTS = json.load(open(os.path.join(HERE, "model_inputs_2026-11-28.json")))
OUT = os.path.join(HERE, "model_output_2026-11-28.json")

def cl(x, lo=0, hi=1):
    return np.clip(x, lo, hi)

# ---------- population: UN WPP 2024 medium variant, bands 0-14,15-29,30-44,45-64,65+ ----------
W = INPUTS["wpp"]
BANDS = ["0–14", "15–29", "30–44", "45–64", "65+"]
POP = {y: W[str(y)]["total"] for y in (2026, 2040)}
UK = np.array(W["UK2024"]["shares"])
SH = {y: np.array(W[str(y)]["shares"]) for y in (2026, 2040)}
ADULT = np.array([0.0, 1, 1, 1, 1])  # bands that the adult anchors describe

# ---------- age profiles, relative to 30-44 ----------
profA = np.stack([logn(0.15, 0.55), logn(0.50, 1.00), np.ones(N), logn(0.80, 1.20), logn(0.25, 0.70)])
profB = np.stack([logn(0.12, 0.45), logn(0.60, 1.00), np.ones(N), logn(0.90, 1.30), logn(0.40, 0.90)])

def band_rates(prof, adult_rate, year):
    """Per-band prevalence so that the adult average equals adult_rate (2026 adult mix)."""
    w = SH[2026] * ADULT
    adult_mean = (prof * w[:, None]).sum(0) / w.sum()
    return prof * (adult_rate / adult_mean)  # shape (5, N)

# ---------- classic track ----------
p_fukuda = logn(0.0020, 0.0070)
secular = logn(0.95, 1.55)
drift40 = logn(0.90, 1.30)          # further change in classic prevalence 2026-2040

# ---------- geographic sub-model ----------
pathogen = logn(0.80, 2.50)
helm_prev = cl(logn(0.15, 0.35)); helm_rr = logn(0.40, 1.10)
helminth = helm_prev * helm_rr + (1 - helm_prev)
M_A = pathogen * helminth * logn(0.90, 0.995) * logn(0.55, 0.90)
base_health = logn(0.95, 1.35)      # poorer baseline health raises post-infection risk (Subramanian 2022: HR 1.1-1.2)
harv_dur_B = cl(logn(0.85, 0.99))
M_B = helminth * cl(logn(0.96, 0.999)) * harv_dur_B * base_health
tiers = [(0.15, 0.00), (0.32, 0.35), (0.42, 0.80), (0.09, 1.00)]
g_A = sum(s * M_A ** i for s, i in tiers)
g_B = sum(s * M_B ** i for s, i in tiers)

# ---------- post-COVID track ----------
ever_inf = cl(logn(0.85, 0.97))
exc_iom = logn(0.006, 0.025)        # RECOVER acute group: 1.6% vs 0.6% uninfected; widened upward for Tack 2026 (3.2% CCC, clinician-assessed)
s_recov = cl(logn(0.70, 1.00))      # acute group enrolled within 30 days: little self-selection
s_confrm = cl(logn(0.40, 0.90))
persist = cl(logn(0.55, 0.90))
q_r = cl(logn(0.05, 0.25))          # RECOVER acute group: index infection before Omicron (enrolment from late 2021)
# risk relative to an Omicron infection after vaccination (Xie 2024, VA: 10.4 pre-Delta, 7.7 Omicron unvaccinated, 3.5 vaccinated per 100)
R_pre = logn(1.6, 5.0)              # pre-Omicron, unvaccinated
R_ou = logn(1.3, 3.5)               # Omicron, unvaccinated
# world first infections, built from four groups (shares of world population, UN WPP)
REG = ["China", "India", "Rich countries", "Rest of the world"]
REG_W = np.array([0.169, 0.178, 0.150, 0.503])
q_reg = np.stack([cl(logn(0.003, 0.03)),   # China: almost no infection before the Dec 2022 Omicron wave (82% infected Dec-Feb, China CDC)
                  cl(logn(0.62, 0.90)),    # India: 67.6% had antibodies by July 2021 (ICMR), Delta wave
                  cl(logn(0.22, 0.38)),    # rich countries: 21.3% infected by mid-Nov 2021 (IHME), plus Delta to mid-Dec
                  cl(logn(0.55, 0.85))])   # rest: e.g. sub-Saharan Africa 79% by mid-Nov 2021 (IHME)
v_reg = np.stack([cl(logn(0.80, 0.92)), cl(logn(0.35, 0.70)), cl(logn(0.70, 0.88)), cl(logn(0.20, 0.60))])  # vaccinated before first (Omicron) infection
e_inact = cl(logn(0.30, 0.90))      # inactivated vaccines (China) vs mRNA, protection against long COVID: judgement
e_rest = cl(logn(0.60, 1.00))       # mixed vaccine types elsewhere
e_reg = np.stack([e_inact, e_rest, np.ones(N), e_rest])
q_g = (REG_W[:, None] * q_reg).sum(0)                      # world: first infection before Omicron
_om = REG_W[:, None] * (1 - q_reg)
v_w = (_om * v_reg * e_reg).sum(0) / _om.sum(0)            # world: mRNA-equivalent vaccinated share of Omicron-era first infections
v_r = cl(logn(0.80, 0.95))          # RECOVER: about 90% fully vaccinated in the Omicron era
risk_w = q_g * R_pre + (1 - q_g) * (v_w + (1 - v_w) * R_ou)
risk_r = q_r * R_pre + (1 - q_r) * (v_r + (1 - v_r) * R_ou)
era = risk_w / risk_r               # variant and vaccination mix, world vs RECOVER
first_w = risk_w

# ---------- national infection histories (rich countries) ----------
CTRY = INPUTS["countries"]
WEST = ["United States", "Germany", "United Kingdom", "France", "Italy", "Spain", "Canada", "Poland", "Australia",
        "Netherlands", "Belgium", "Sweden", "Greece", "Portugal", "Austria", "Switzerland", "Denmark", "Norway",
        "Finland", "Ireland", "New Zealand"]
# Added 2026-11-28. Their draws come from a separate generator, so every number of the 21-country run
# (v11.2) stays the same.
NEW = ["Japan", "South Korea", "Israel"]
rng_new = np.random.default_rng(20260821 + 1)
# table order: by population
NAT = ["United States", "Japan", "Germany", "United Kingdom", "France", "Italy", "South Korea", "Spain", "Canada",
       "Poland", "Australia", "Netherlands", "Belgium", "Sweden", "Greece", "Portugal", "Israel", "Austria",
       "Switzerland", "Denmark", "Norway", "Finland", "Ireland", "New Zealand"]
assert sorted(NAT) == sorted(WEST + NEW)
risk_of = lambda q, v: q * R_pre + (1 - q) * (v + (1 - v) * R_ou)
CH = {}
for nm in WEST + NEW:
    r = rng_new if nm in NEW else None
    o = CTRY[nm]; p = sum(o["2026"]); c15 = o["c15"] / p
    if o["ihme"]:                                   # infections per confirmed case from IHME (Barber 2022)
        mid, lo, hi = o["ihme"]; m0 = mid / 100 / (o["c14"] / p)
        mult = logn(m0 * lo / mid, m0 * max(hi, lo * 1.05) / mid, r=r)
    else:
        mult = logn(1.9, 3.0, r=r)                      # range implied by IHME for other western countries
    q = cl(c15 * mult / ever_inf, 0, 0.97)
    v0 = (o["vacc"] or 66.0) / 100                 # fully vaccinated, mid-Jan 2022 (Our World in Data)
    v = cl(logn(max(v0 - 0.08, 0.2), min(v0 + 0.08, 0.97), r=r))
    CH[nm] = (q, v, risk_of(q, v))
risk_uk = CH["United Kingdom"][2]
lc_hist = risk_w / risk_uk                         # world infection history vs the UK's (long COVID track)
g_LC = g_B * lc_hist
n26 = logn(2.2, 3.6)                # infections per ever-infected person by 2026
n_rec = cl(logn(1.0, 1.5), 1.0, 3)  # infections per RECOVER participant in the counted window
r_re = cl(logn(0.30, 0.85))         # second infection risk, relative to a first (ONS 2023: 2.4% vs 4.0%)
decay = cl(logn(0.50, 1.00), 0.3, 0.999)  # each further reinfection, relative to the one before

def geo_sum(m, d):
    return (1 - d ** m) / (1 - d)

m26 = n26 - 1
k_rec = risk_r + (n_rec - 1) * r_re
W26 = risk_w + r_re * geo_sum(m26, decay)
reinf = (W26 / risk_w) / (k_rec / risk_r)
# 2040 inputs
attack = logn(0.12, 0.33)           # infections per person per year from 2024 on, centred on 0.2
atten = logn(0.60, 1.10)            # variant changes and vaccine updates after 2026
surv14 = cl(logn(0.45, 0.85))       # 2026 cases still ill in 2040
persist_new = cl(logn(0.55, 0.85))  # new 2026-2040 cases still ill in 2040
yllr = logn(0.02, 0.25)
# another pandemic before 2040 (Marani 2021: ~2% a year for a COVID-scale event, possibly doubling)
a_pand = logn(0.01, 0.04)
p_pand = 1 - (1 - a_pand) ** 14
pand_on = rng.random(N) < p_pand
pand_inf = cl(logn(0.40, 0.90))     # share of people infected in that pandemic
pand_rel = logn(0.20, 2.00)         # its ME risk per infection relative to a first SARS-CoV-2 infection
pand_persist = cl(logn(0.60, 0.90))

# ---------- long COVID overall (ONS anchored) ----------
lc_uk = logn(0.019, 0.033)          # UK, self-reported long COVID for 12+ weeks, early 2024 (ONS; Pagel)
LC_SPLIT = np.array([0.192, 0.555, 0.253])   # limited a lot / a little / not at all (ONS winter 2023-24)
att = np.stack([cl(logn(0.60, 0.95)), cl(logn(0.30, 0.70)), cl(logn(0.15, 0.40))])  # share caused by infection
DW_LV = np.stack([cl(logn(0.30, 0.40)), cl(logn(0.10, 0.20)), cl(logn(0.02, 0.05))])  # limited a lot / a little / not limited
_parts0 = LC_SPLIT[:, None] * att; LV_SHARE = _parts0 / _parts0.sum(0)   # attributable cases by limitation
dw_lc = (LV_SHARE * DW_LV).sum(0)    # average weight across all long COVID
me_frac = cl(logn(0.15, 0.40))      # share of long COVID that is ME-like
surv_other = cl(logn(0.10, 0.35))   # other long COVID still ill after 14 years
surv_lc = me_frac * surv14 + (1 - me_frac) * surv_other
lc_re2 = logn(0.006, 0.020)         # attributable long COVID per second infection
lc_first = logn(0.015, 0.050)       # attributable long COVID per first infection (pandemic)
dur_lc = logn(0.7, 3.0)             # mean years a new case lasts
pand_persist_lc = cl(logn(0.15, 0.40))
# change from early 2024 to 2026, split in two
s24 = cl(logn(0.55, 0.90))          # early-2024 cases still ill in 2026 (UK roughly stable 2023-24)
att_avg0 = (LC_SPLIT[:, None] * att).sum(0)
m24 = np.clip(n26 - 1 - attack * 2, 0, None)          # reinfections already had by early 2024
new24_pp = lc_re2 * decay ** m24 * geo_sum(attack * 2, decay)   # attributable new cases per person, 2024-26
present = (dur_lc / 2) * (1 - np.exp(-2 / dur_lc))   # share of those still ill in 2026
new_ratio = new24_pp * present / (lc_uk * att_avg0)  # relative to attributable early-2024 cases
lc_trend = s24 + new_ratio

def lc_rates(year):
    uk_mean = (profB * UK[:, None]).sum(0)
    return profB * (lc_uk / uk_mean)          # per band, before attribution and trend

# ---------- disability weights: two routes ----------
TIER_AN = np.array([0.22, 0.35, 0.55, 0.71])           # matched to GBD 2010 health states
MIX = {"ICC": [22, 54, 18, 6], "CCC": [28, 54, 14, 4], "IOM": [32, 52, 12, 4], "Fukuda": [40, 48, 9, 3]}   # DecodeME + EMEA surveys, very severe raised for non-response, mild raised for undiagnosed
an_noise = logn(0.80, 1.25)                             # judgement error in the matched weights
sev_shift = logn(0.70, 1.40)                            # uncertainty in the share severe or worse

def dw_routes(name):
    m = np.array(MIX[name], float)[:, None] / 100 * np.ones(N)
    m[2:] *= sev_shift
    m /= m.sum(0)
    an = np.clip((m * TIER_AN[:, None]).sum(0) * an_noise, 0, 1)
    sev_share = m[2] + m[3]
    return an, sev_share

CRIT = {   # Fukuda first: its post-COVID ME (the broadest) sets the ME-like part of long COVID in 2040
    "Fukuda": dict(rA=(1.00, 1.00), sev=(1.00, 1.25), rB=(1.00, 1.60), dw=(0.25, 0.50)),
    "ICC":    dict(rA=(0.20, 0.60), sev=(1.00, 1.45), rB=(0.25, 0.60), dw=(0.32, 0.58)),
    "CCC":    dict(rA=(0.40, 0.80), sev=(1.00, 1.40), rB=(0.50, 0.90), dw=(0.30, 0.56)),
    "IOM":    dict(rA=(0.60, 1.10), sev=(1.00, 1.35), rB=(1.00, 1.00), dw=(0.28, 0.54)),
}

def rnd4(v):
    return [float(f"{x:.4g}") for x in v]

def summ(x):
    p = np.percentile(x, [5, 50, 95])
    return [float(p[0]), float(p[1]), float(p[2]), float(x.mean())]

def hist(x, nb=34):
    top = np.percentile(x, 98.5)
    edges = np.linspace(0, top, nb + 1)
    h, _ = np.histogram(x, bins=edges)
    return {"edges": [round(float(e), 4) for e in edges], "f": [round(float(v) / len(x), 5) for v in h]}

out = {"bands": BANDS, "pop": {str(y): POP[y] for y in POP},
       "band_pop": {str(y): (SH[y] * POP[y]).tolist() for y in POP}, "criteria": {}}
sub = rng.choice(N, 50_000, replace=False)

# ---------- second post-COVID ME route: from long COVID ----------
lc_band26 = lc_rates(2026) * att_avg0 * lc_trend * g_LC
LC26_all = (lc_band26 * (SH[2026] * POP[2026])[:, None]).sum(0)
lc_lot26 = LC26_all * LC_SPLIT[0] * att[0] / att_avg0
lc_lit26 = LC26_all * LC_SPLIT[1] * att[1] / att_avg0
p_lot = cl(logn(0.52, 0.94))        # 'limited a lot' long COVID meeting IOM criteria, centred on 0.70
p_lit = cl(logn(0.03, 0.15))        # 'limited a little' long COVID meeting IOM criteria
me_lc_iom = lc_lot26 * p_lot + lc_lit26 * p_lit
route_mix = rng.random(N) < 0.5

# ---------- sensitivity analyses (v12): one method for every part of the model ----------
# Each part is written as a function of its steps. For every step: the result with that step held at the
# low (5th percentile) or high (95th percentile) end of its range while all other steps vary as usual; the
# result with the step left out (set to "no adjustment"), where that means something; and the step's share
# of the uncertainty (Spearman r squared, scaled to add up to 100%). Results are simulation medians.
# Steps that share an underlying number (e.g. reinfection risk in two routes) are each treated as one input.
age_lc_s = ((lc_rates(2026) * (SH[2026] * POP[2026])[:, None]).sum(0) / POP[2026]) / lc_uk
new_abs = new24_pp * present                    # new attributable long COVID per person since early 2024, still ill
def f_classic(e): return POP[2026] * e["p_fukuda"] * e["f_ageA"] * e["rA"] * e["sev"] * e["secular"] * e["g_A"]
def f_route1(e): return (POP[2026] * e["f_ageB"] * e["ever_inf"] * e["exc_iom"] * e["s_recov"] * e["s_confrm"] * e["rB"]
                         * e["era"] * e["reinf"] * e["persist"] * e["g_B"])
def att_avg_of(e): return (LC_SPLIT[:, None] * e["att"]).sum(0)
def g_lc_of(e): return e["g_LC"] if "g_LC" in e else e["g_B"] * e["lc_hist"]
def f_lc(e): return POP[2026] * e["age_lc"] * g_lc_of(e) * (e["lc_uk"] * att_avg_of(e) * e["s24"] + e["new_abs"])
def f_route2(e):
    me_share = (LC_SPLIT[0] * e["att"][0] * e["p_lot"] + LC_SPLIT[1] * e["att"][1] * e["p_lit"]) / att_avg_of(e)
    return f_lc(e) * me_share * e["rB"]
def f_both(e): return np.sqrt(f_route1(e) * f_route2(e))
POST = {"rec": f_route1, "lc": f_route2, "both": f_both}
# step -> (key on the page, value when left out or None)
STEP = {"p_fukuda": ("A:prev", None), "f_ageA": ("A:age", 1.0), "rA": ("A:crit", None), "sev": ("A:missed", 1.0),
        "secular": ("A:trend", 1.0), "g_A": ("A:world", 1.0),
        "f_ageB": ("B:age", 1.0), "ever_inf": ("B:inf", None), "exc_iom": ("B:recover", None), "s_recov": ("B:volunteers", 1.0),
        "s_confrm": ("B:confirm", 1.0), "rB": ("B:crit", None), "era": ("B:variant", 1.0), "reinf": ("B:reinf", 1.0),
        "persist": ("B:persist", 1.0), "g_B": ("B:world", 1.0),
        "lc_uk": ("LC:uk", None), "age_lc": ("LC:age", 1.0), "att": ("LC:att", np.ones((3, 1))), "s24": ("LC:recov", 1.0),
        "new_abs": ("LC:newinf", 0.0), "g_LC": ("LC:world", 1.0), "lc_hist": ("G:lchist", 1.0),
        "p_lot": ("LR:plot", None), "p_lit": ("LR:lit", 0.0), "dw": ("W:dw", None), "yllr": ("W:yll", 0.0)}

def sens(f, env, names):
    """Rows [page key, low, high, left out or None, share %] for the steps in names, and the middle value."""
    base = f(env); mid = float(np.median(base)); rows = []
    for nm in names:
        v = env[nm]
        if np.ptp(v) == 0: continue
        lo, hi = np.percentile(v, [5, 95], axis=-1, keepdims=v.ndim > 1) if v.ndim > 1 else np.percentile(v, [5, 95])
        r_lo = float(np.median(f({**env, nm: lo}))); r_hi = float(np.median(f({**env, nm: hi})))
        key, neutral = STEP[nm]
        left = float(np.median(f({**env, nm: neutral}))) if neutral is not None else None
        idx = (LC_SPLIT[:, None] * v).sum(0) if nm == "att" else v
        rows.append([key, r_lo, r_hi, left, stats.spearmanr(idx[sub], base[sub]).statistic ** 2])
    tot = sum(r[4] for r in rows)
    return {"mid": float(f"{mid:.7g}"), "rows": [[r[0], *rnd4([r[1], r[2]]), None if r[3] is None else float(f"{r[3]:.4g}"),
                                                round(100 * r[4] / tot, 1)] for r in rows]}

KEEP_A = {}
KEEP_PU, KEEP_RATIO, NAT_LC40 = {}, {}, {}
NAT_LC = {}
for nm in NAT:
    o = CTRY[nm]; bp26 = np.array(o["2026"]); bp40 = np.array(o["2040"]); rk = CH[nm][2]
    L26 = (lc_rates(2026) * att_avg0 * lc_trend * (rk / risk_uk) * bp26[:, None]).sum(0)
    pop_avg = (bp26.sum() + bp40.sum()) / 2
    newL = pop_avg * lc_re2 * decay ** m26 * geo_sum(attack * 14, decay) * atten / 14 * cl(dur_lc, 0, 14)
    pandL = pand_on * bp40.sum() * pand_inf * lc_first * pand_rel * pand_persist_lc
    NAT_LC[nm] = {2026: L26, 2040: L26 * surv_lc + newL + pandL,
                  "u15": lc_rates(2026)[0] * att_avg0 * lc_trend * (rk / risk_uk) * bp26[0]}   # children under 15, 2026
KEEP_B = {}
me_lot_share = lc_lot26 * p_lot / me_lc_iom      # share of post-COVID ME among 'limited a lot'

def lc_2040(L26, BF26, BF40, pu_rate, pop_avg, pop40, g):
    """Long COVID in 2040 = post-COVID ME (broadest, Fukuda) + the rest.
    The rest: other 2026 long COVID still ill, new non-ME long COVID from reinfections, and a possible pandemic."""
    other26 = L26 - np.minimum(BF26, L26)
    new_rate = np.clip(lc_re2 - pu_rate * r_re, 0, None)               # non-ME long COVID per reinfection
    new = pop_avg * new_rate * decay ** m26 * geo_sum(attack * 14, decay) * atten / 14 * cl(dur_lc, 0, 14) * g
    pand = pand_on * pop40 * pand_inf * pand_rel * np.clip(lc_first - pu_rate * first_w, 0, None) * pand_persist_lc * g
    return BF40 + other26 * surv_other + new + pand, (BF40, other26 * surv_other, new, pand)

def lc_burden(L, B, k_me):
    """Long COVID DALYs: post-COVID ME inside it at the ME/CFS weight, the rest by limitation level."""
    lv = LV_SHARE * L
    me_lot = np.minimum(np.minimum(B, L) * me_lot_share, lv[0])
    me_lit = np.minimum(np.minimum(B, L) - me_lot, lv[1])
    left = np.stack([lv[0] - me_lot, lv[1] - me_lit, lv[2]])
    rest = (left * DW_LV).sum(0) * (1 + yllr)
    return (me_lot + me_lit) * k_me + rest, rest
# PAIS burden page (pais/burden_me.html): linked draws of the Canadian Consensus Criteria figures for 2026 (both routes
# averaged), for the Netherlands and summed over the 24 countries in NAT. Uses no random numbers, so nothing else moves.
PAIS = {}
for name, c in CRIT.items():
    rA = cl(logn(*c["rA"])) if c["rA"][0] != c["rA"][1] else np.ones(N)
    sev = logn(*c["sev"])
    rB = cl(logn(*c["rB"]), 0, 2) if c["rB"][0] != c["rB"][1] else np.ones(N)
    dw, sev_share = dw_routes(name)

    # per-infected-adult risk of criteria-level illness, RECOVER-equivalent exposure
    base = exc_iom * s_recov * s_confrm * rB                 # per RECOVER participant
    per_unit = base / k_rec                                  # per Omicron first infection
    rateA = band_rates(profA, p_fukuda, 2026) * rA * sev * g_A * secular
    rateB26 = band_rates(profB, ever_inf * base * era * reinf * persist, 2026) * g_B

    res = {}
    keep = {}
    for y in (2026, 2040):
        bp = SH[y] * POP[y]
        if y == 2026:
            A_b = rateA * bp[:, None]
            B_b = rateB26 * bp[:, None]
        else:
            A_b = rateA * drift40 * bp[:, None]
            surv = (rateB26 * (SH[2026] * POP[2026])[:, None]).sum(0) * surv14
            pop_avg = (POP[2026] + POP[2040]) / 2
            new = pop_avg * per_unit * r_re * decay ** m26 * geo_sum(attack * 14, decay) * atten * persist_new * g_B
            profile_share = band_rates(profB, 1.0, 2040) * bp[:, None]
            profile_share = profile_share / profile_share.sum(0)
            pand = pand_on * POP[2040] * pand_inf * pand_rel * per_unit * first_w * pand_persist * g_B
            B_b = profile_share * (surv + new + pand)
            keep["parts"] = (surv, new, pand)
            res["B_surv"] = summ(surv); res["B_new"] = summ(new); res["B_pand"] = summ(pand)
            res["pand_if"] = summ(pand[pand_on])
            nopand = A_b.sum(0) + surv + new
            res["nopand"] = summ(nopand[~pand_on]); res["withpand"] = summ((nopand + pand)[pand_on])
        keep[y] = (A_b, B_b)
        A, B = A_b.sum(0), B_b.sum(0)
        cases_b = A_b + B_b
        cases = A + B
        k = dw * (1 + yllr)
        daly_b = cases_b * k
        daly = cases * k
        res[str(y)] = {
            "cases": summ(cases), "daly": summ(daly), "A": summ(A), "B": summ(B),
            "A_daly": summ(A * k), "B_daly": summ(B * k),
            "yld": summ(cases * dw), "yll": summ(cases * dw * yllr),
            "share_B": float(np.median(B / cases)),
            "h_cases": hist(cases / 1e6), "h_daly": hist(daly / 1e6),
            "band_cases": [summ(cases_b[i]) for i in range(5)],
            "band_daly": [summ(daly_b[i]) for i in range(5)],
        }
        KEEP_B.setdefault(name, {}).setdefault("rec", {})[str(y)] = B
        if y == 2026:
            B26, cases26, daly26 = B, cases, daly
    # ---- the two other routes: scale the RECOVER route per draw ----
    B_lc26 = me_lc_iom * rB
    ratio_lc = B_lc26 / B26
    KEEP_PU[name], KEEP_RATIO[name] = per_unit, ratio_lc
    k = dw * (1 + yllr)
    def route_res(ratio, rname):
        rr = {}
        for y in (2026, 2040):
            A_b, B_b = keep[y]
            B_b = B_b * ratio
            A, B = A_b.sum(0), B_b.sum(0)
            KEEP_B.setdefault(name, {}).setdefault(rname, {})[str(y)] = B
            cases_b = A_b + B_b; cases = A + B
            rr[str(y)] = {"cases": summ(cases), "daly": summ(cases * k), "A": summ(A), "B": summ(B), "A_daly": summ(A * k), "B_daly": summ(B * k),
                          "yld": summ(cases * dw), "yll": summ(cases * dw * yllr),
                          "share_B": float(np.median(B / cases)), "h_cases": hist(cases / 1e6), "h_daly": hist(cases * k / 1e6),
                          "band_cases": [summ(cases_b[i]) for i in range(5)], "band_daly": [summ(cases_b[i] * k) for i in range(5)]}
        sv, nw, pd = keep["parts"]
        rr["B_surv"] = summ(sv * ratio); rr["B_new"] = summ(nw * ratio); rr["B_pand"] = summ(pd * ratio)
        rr["pand_if"] = summ((pd * ratio)[pand_on])
        return rr
    res["lcroute"] = route_res(ratio_lc, "lc")
    res["both"] = route_res(np.sqrt(ratio_lc), "both")          # geometric mean of the two routes, per draw
    res["lc_ratio"] = summ(ratio_lc)
    # step-by-step for the long COVID route
    lot_m, lit_m = float(np.median(lc_lot26)), float(np.median(lc_lit26))
    pl, pt, rb = float(np.median(p_lot)), float(np.median(p_lit)), float(np.median(rB))
    iom_m = lot_m * pl + lit_m * pt
    res["chainLR"] = [["lot", None, lot_m], ["plot", pl, lot_m * pl, [float(x) for x in np.percentile(p_lot, [5, 95])]],
                      ["lit", pt, iom_m, [float(x) for x in np.percentile(p_lit, [5, 95])], lit_m * pt],
                      ["crit", rb, iom_m * rb, [float(x) for x in np.percentile(rB, [5, 95])]]]
    res["lit_m"] = lit_m
    # ---- 2026 post-COVID sensitivity ----
    f_ageB = (rateB26 * (SH[2026] * POP[2026])[:, None]).sum(0) / (POP[2026] * ever_inf * base * era * reinf * persist * g_B)
    steps = [
        ("World population", None),
        ("Children and older people less affected", f_ageB),
        ("People who have had COVID", ever_inf),
        ("Extra cases after infection (RECOVER)", exc_iom),
        ("RECOVER volunteers vs all infected", s_recov),
        ("Self-report vs clinician-confirmed", s_confrm),
        ("Share meeting the chosen criteria", rB),
        ("Variant and vaccination mix", era),
        ("Second and later infections", reinf),
        ("Still ill in 2026", persist),
        ("Rich countries to the world", g_B),
    ]
    # classic chain
    A26 = (rateA * (SH[2026] * POP[2026])[:, None]).sum(0)
    f_ageA = A26 / (POP[2026] * p_fukuda * rA * sev * secular * g_A)
    stepsA = [("pop", None), ("prev", p_fukuda), ("age", f_ageA), ("crit", rA), ("missed", sev),
              ("trend", secular), ("world", g_A)]
    chainA, runA = [], POP[2026]
    for k_, v in stepsA:
        if v is None: chainA.append([k_, None, runA]); continue
        mv = float(np.median(v)); runA *= mv
        chainA.append([k_, mv, runA, [float(x) for x in np.percentile(v, [5, 95])]])
    KEYS = ["pop", "age", "inf", "recover", "volunteers", "confirm", "crit", "variant", "reinf", "persist", "world"]
    chain, run = [], POP[2026]
    for lbl, v in steps:
        if v is None:
            chain.append([KEYS[len(chain)], None, run]); continue
        mv = float(np.median(v)); run *= mv
        chain.append([KEYS[len(chain)], mv, run, [float(x) for x in np.percentile(v, [5, 95])]])
    # sensitivity analyses for each part and for the whole model
    env = {"p_fukuda": p_fukuda, "f_ageA": f_ageA, "rA": rA, "sev": sev, "secular": secular, "g_A": g_A,
           "f_ageB": f_ageB, "ever_inf": ever_inf, "exc_iom": exc_iom, "s_recov": s_recov, "s_confrm": s_confrm, "rB": rB,
           "era": era, "reinf": reinf, "persist": persist, "g_B": g_B,
           "lc_uk": lc_uk, "age_lc": age_lc_s, "att": att, "s24": s24, "new_abs": new_abs, "lc_hist": lc_hist,
           "p_lot": p_lot, "p_lit": p_lit, "dw": dw, "yllr": yllr}
    envLC = {**{k_: v for k_, v in env.items() if k_ not in ("g_B", "lc_hist")}, "g_LC": g_LC}
    assert np.allclose(f_classic(env), A26) and np.allclose(f_route1(env), B26) and np.allclose(f_route2(env), B_lc26)
    nA = ["p_fukuda", "f_ageA", "rA", "sev", "secular", "g_A"]
    nB = ["f_ageB", "ever_inf", "exc_iom", "s_recov", "s_confrm", "rB", "era", "reinf", "persist", "g_B"]
    nLR = ["lc_uk", "age_lc", "att", "s24", "new_abs", "g_LC", "p_lot", "p_lit", "rB"]
    nL2 = ["lc_uk", "age_lc", "att", "s24", "new_abs", "lc_hist", "p_lot", "p_lit"]
    nPost = {"rec": nB, "lc": [n if n != "g_LC" else "g_B" for n in nLR] + ["lc_hist"], "both": nB + nL2}
    sn = {"A": sens(f_classic, env, nA), "B": sens(f_route1, env, nB), "LR": sens(f_route2, envLC, nLR),
          "both": sens(f_both, env, nB + nL2), "whole": {}}
    for rname, fp in POST.items():
        def f_cases(e, fp=fp): return f_classic(e) + fp(e)
        def f_daly(e, fp=fp): return f_cases(e) * e["dw"] * (1 + e["yllr"])
        sn["whole"][rname] = {"cases": sens(f_cases, env, nA + nPost[rname]), "daly": sens(f_daly, env, nA + nPost[rname] + ["dw", "yllr"])}
    assert abs(sn["whole"]["both"]["cases"]["mid"] / res["both"]["2026"]["cases"][1] - 1) < 1e-3

    first_risk = per_unit * first_w            # per first infection, world mix
    res.update({
        "chain": chain, "chainA": chainA, "sens": sn,
        "per_inf": summ(first_risk), "hic_B": float(np.median(B26 / (POP[2026] * g_B))),
        "rA": summ(rA), "rB": summ(rB), "dw": summ(dw), "sev_share": summ(sev_share), "sev": summ(sev),
        "ms_ratio": float(np.median(cases26) / 1.89e6),
    })
    res["_B26"] = B26; res["_Blc26"] = B_lc26
    # national figures
    k_me = dw * (1 + yllr)
    nat = {}
    rA_rich = band_rates(profA, p_fukuda, 2026) * rA * sev * secular
    for nm in NAT:
        o = CTRY[nm]; bp26 = np.array(o["2026"]); bp40 = np.array(o["2040"]); rk = CH[nm][2]
        Wc = rk + r_re * geo_sum(m26, decay)
        A_ = {2026: (rA_rich * bp26[:, None]).sum(0), 2040: (rA_rich * drift40 * bp40[:, None]).sum(0)}
        B26c = (band_rates(profB, ever_inf * base * Wc / k_rec * persist, 2026) * bp26[:, None]).sum(0)
        pop_avg = (bp26.sum() + bp40.sum()) / 2
        newc = pop_avg * per_unit * r_re * decay ** m26 * geo_sum(attack * 14, decay) * atten * persist_new
        pandc = pand_on * bp40.sum() * pand_inf * pand_rel * per_unit * first_w * pand_persist
        L26 = NAT_LC[nm][2026]
        Blc26c = (L26 * LC_SPLIT[0] * att[0] / att_avg0 * p_lot + L26 * LC_SPLIT[1] * att[1] / att_avg0 * p_lit) * rB
        ratio_c = Blc26c / B26c
        rec = {2026: B26c, 2040: B26c * surv14 + newc + pandc}
        FR = {"rec": 1.0, "lc": ratio_c, "both": np.sqrt(ratio_c)}
        if name == "Fukuda":
            NAT_LC40[nm] = {r: lc_2040(L26, B26c * f, rec[2040] * f, per_unit * f, pop_avg, bp40.sum(), 1.0)[0] for r, f in FR.items()}
        LCy = {2026: {r: L26 for r in FR}, 2040: NAT_LC40[nm]}
        nat[nm] = {}
        # children under 15 in 2026 (first age band): classic, post-COVID (both routes averaged), all
        A0 = rA_rich[0] * bp26[0]
        B0 = band_rates(profB, ever_inf * base * Wc / k_rec * persist, 2026)[0] * bp26[0] * FR["both"]
        nat[nm]["u15"] = {"pop": float(bp26[0]), "A": rnd4(summ(A0)), "B": rnd4(summ(B0)), "tot": rnd4(summ(A0 + B0))}
        for y in (2026, 2040):
            Bs = {r: rec[y] * f for r, f in FR.items()}
            nat[nm][str(y)] = {"A": rnd4(summ(A_[y])), "A_daly": rnd4(summ(A_[y] * k_me)),
                               "B": {r: rnd4(summ(b)) for r, b in Bs.items()},
                               "B_daly": {r: rnd4(summ(b * k_me)) for r, b in Bs.items()},
                               "tot": {r: rnd4(summ(A_[y] + b)) for r, b in Bs.items()},
                               "tot_daly": {r: rnd4(summ((A_[y] + b) * k_me)) for r, b in Bs.items()},
                               "mix": {r: rnd4(summ(A_[y] + LCy[y][r])) for r in Bs}}
            lcd = {r: lc_burden(LCy[y][r], b, k_me)[0] for r, b in Bs.items()}
            nat[nm][str(y)]["lc_daly"] = {r: rnd4(summ(v)) for r, v in lcd.items()}
            nat[nm][str(y)]["mix_daly"] = {r: rnd4(summ(A_[y] * k_me + v)) for r, v in lcd.items()}
            if name == "CCC" and y == 2026:
                Bb, Lb = Bs["both"], LCy[y]["both"]
                part = {"A": A_[y], "B": Bb, "Lno": np.maximum(Lb - Bb, 0), "Ad": A_[y] * k_me, "Bd": Bb * k_me,
                        "Lnod": lc_burden(Lb, Bb, k_me)[1]}
                for reg in (["NL"] if nm == "Netherlands" else []) + ["HIC"]:
                    acc = PAIS.setdefault(reg, {"pop": 0.0})
                    for k, v in part.items():
                        acc[k] = acc.get(k, 0) + v
                acc_pop = float(bp26.sum())
                PAIS["HIC"]["pop"] += acc_pop
                if nm == "Netherlands":
                    PAIS["NL"]["pop"] = acc_pop
    res["nat"] = nat
    KEEP_A[name] = ({y: keep[y][0] for y in (2026, 2040)}, dw)
    out["criteria"][name] = res
    r6, r4 = res["2026"], res["2040"]
    print(f"{name:7s} DW {np.median(dw):.2f} ({np.percentile(dw,5):.2f}-{np.percentile(dw,95):.2f}) severe+ {np.median(sev_share)*100:.0f}% 2026 {r6['cases'][1]/1e6:5.1f}M (mean {r6['cases'][3]/1e6:5.1f})  DALY {r6['daly'][1]/1e6:5.1f}M  "
          f"postCOVID {r6['share_B']*100:.0f}%  | 2040 {r4['cases'][1]/1e6:5.1f}M ({r4['cases'][0]/1e6:.0f}-{r4['cases'][2]/1e6:.0f})"
          f" surv {res['B_surv'][1]/1e6:.1f} new {res['B_new'][1]/1e6:.1f} pandIf {res['pand_if'][1]/1e6:.1f} mean2040 {r4['cases'][3]/1e6:.1f}  UKcheck {res['hic_B']*100:.2f}%  perinf {res['per_inf'][1]*100:.2f}%")

# ================= LONG COVID OVERALL =================
att_avg = (LC_SPLIT[:, None] * att).sum(0)
lc_res = {}
LC_KEEP = {}
for y in (2026, 2040):
    bp = SH[y] * POP[y]
    base26 = lc_rates(2026) * att_avg * lc_trend * g_LC          # per band, 2026
    if y == 2026:
        LC_b = base26 * bp[:, None]
    else:
        L26 = (base26 * (SH[2026] * POP[2026])[:, None]).sum(0)
        pop_avg = (POP[2026] + POP[2040]) / 2
        share = band_rates(profB, 1.0, 2040) * bp[:, None]; share = share / share.sum(0)
        FRg = {"rec": 1.0, "lc": KEEP_RATIO["Fukuda"], "both": np.sqrt(KEEP_RATIO["Fukuda"])}
        LC40R, PARTS = {}, {}
        for r, f in FRg.items():
            tot, parts = lc_2040(L26, KEEP_B["Fukuda"][r]["2026"], KEEP_B["Fukuda"][r]["2040"], KEEP_PU["Fukuda"] * f, pop_avg, POP[2040], g_B)
            LC40R[r] = share * tot; PARTS[r] = parts
        LC_b = LC40R["both"]
        meF, oth, new, pand = PARTS["both"]
        lc_res["surv_me"] = summ(meF); lc_res["surv"] = summ(oth); lc_res["new"] = summ(new); lc_res["pand"] = summ(pand)
        lc_res["pand_if"] = summ(pand[pand_on])
        k_ = dw_lc * (1 + yllr)
        lc_res["parts40"] = {r: {"me": summ(p[0]), "oth": summ(p[1]), "new": summ(p[2]), "pand": summ(p[3]), "pand_if": summ(p[3][pand_on])} for r, p in PARTS.items()}
        lc_res["2040r"] = {r: {"cases": summ(v.sum(0)), "h_cases": hist(v.sum(0) / 1e6), "band_cases": [summ(v[i]) for i in range(5)]} for r, v in LC40R.items()}
    LC_KEEP[y] = LC_b
    LC = LC_b.sum(0)
    k = dw_lc * (1 + yllr)
    lc_res[str(y)] = {"cases": summ(LC), "daly": summ(LC * k), "yld": summ(LC * dw_lc), "yll": summ(LC * dw_lc * yllr),
                      "h_cases": hist(LC / 1e6), "h_daly": hist(LC * k / 1e6),
                      "band_cases": [summ(LC_b[i]) for i in range(5)], "band_daly": [summ(LC_b[i] * k) for i in range(5)]}
    if y == 2026:
        LC26 = LC
        sev_parts = (LC_SPLIT[:, None] * att) / att_avg            # share of attributable cases by limitation
        lc_res["parts"] = [summ(LC26 * sev_parts[i]) for i in range(3)]
age_lc = ((lc_rates(2026) * (SH[2026] * POP[2026])[:, None]).sum(0) / POP[2026]) / lc_uk
stepsLC = [("pop", None), ("uk", lc_uk), ("age", age_lc), ("att", att_avg), ("recov", s24), ("newinf", new_ratio), ("world", g_LC)]
chainLC, run, run_att = [], POP[2026], None
for k_, v in stepsLC:
    if v is None: chainLC.append([k_, None, run]); continue
    mv = float(np.median(v)); rr = [float(x) for x in np.percentile(v, [5, 95])]
    if k_ == "recov": run_att = run
    if k_ == "newinf":
        add = run_att * mv; run += add
        chainLC.append([k_, mv, run, rr, add]); continue
    run *= mv
    chainLC.append([k_, mv, run, rr])
lc_res["chain"] = chainLC
envLC0 = {"lc_uk": lc_uk, "age_lc": age_lc_s, "att": att, "s24": s24, "new_abs": new_abs, "g_LC": g_LC}
assert np.allclose(f_lc(envLC0), LC26)
lc_res["sens"] = sens(f_lc, envLC0, ["lc_uk", "age_lc", "att", "s24", "new_abs", "g_LC"])
lc_res["dw"] = summ(dw_lc); lc_res["surv_other"] = summ(surv_other)
lc_res["lc_uk"] = summ(lc_uk); lc_res["lc_trend"] = summ(lc_trend); lc_res["s24"] = summ(s24); lc_res["new_ratio"] = summ(new_ratio); lc_res["new24_pp"] = summ(new24_pp); lc_res["present"] = summ(present); lc_res["lc_re2"] = summ(lc_re2); lc_res["dur_lc"] = summ(dur_lc); lc_res["att_avg"] = summ(att_avg)
lc_res["att"] = [summ(att[i]) for i in range(3)]
lc_res["me_share"] = {c: float(np.median(out["criteria"][c]["_B26"] / LC26)) for c in CRIT}
lc_res["me_share_lc"] = {c: float(np.median(out["criteria"][c]["_Blc26"] / LC26)) for c in CRIT}
lc_res["me_share_route"] = {c: {r: float(np.median(KEEP_B[c][r]["2026"] / LC26)) for r in ("rec", "lc", "both")} for c in CRIT}
for c in CRIT:
    del out["criteria"][c]["_B26"]; del out["criteria"][c]["_Blc26"]
out["lc"] = lc_res
lc_res["nat"] = {nm: {"pop": [float(sum(CTRY[nm]["2026"])), float(sum(CTRY[nm]["2040"]))],
                      "q": rnd4(summ(CH[nm][0])), "v": rnd4(summ(CH[nm][1])), "rel": rnd4(summ(CH[nm][2] / risk_uk)),
                      "2026": {"cases": rnd4(summ(NAT_LC[nm][2026]))}, "u15": rnd4(summ(NAT_LC[nm]["u15"])),
                      "2040r": {r: rnd4(summ(v)) for r, v in NAT_LC40[nm].items()}}
                 for nm in NAT}
lc_res["reg"] = {"names": REG, "w": REG_W.tolist(), "q": [rnd4(summ(q_reg[i])) for i in range(4)], "v": [rnd4(summ(v_reg[i])) for i in range(4)]}
lc_res["dw_lv"] = [summ(DW_LV[i]) for i in range(3)]
lc_res["lv_share"] = [summ(LV_SHARE[i]) for i in range(3)]
for c in CRIT:
    rest = {}
    for rname, by in KEEP_B[c].items():
        rest[rname] = {}
        for y in ("2026", "2040"):
            LC = (LC_KEEP[2026] if y == "2026" else LC40R[rname]).sum(0); B = by[y]
            lv = LV_SHARE * LC                                   # long COVID by limitation level
            me_lot = np.minimum(B * me_lot_share, lv[0]); me_lit = np.minimum(B - me_lot, lv[1])
            left = np.stack([lv[0] - me_lot, lv[1] - me_lit, lv[2]])
            rest[rname][y] = {"cases": summ(np.clip(LC - B, 0, None)), "daly": summ((left * DW_LV).sum(0) * (1 + yllr)),
                              "over": float(np.mean(B > LC))}
    out["criteria"][c]["lcrest"] = rest
    # all long COVID burden, with post-COVID ME at the ME/CFS weight; and long COVID + classic ME
    A_keep, dw_c = KEEP_A[c]; k_me = dw_c * (1 + yllr)
    lcx, combox = {}, {}
    for rname, by in KEEP_B[c].items():
        lcx[rname], combox[rname] = {}, {}
        for y in (2026, 2040):
            L_b = LC_KEEP[2026] if y == 2026 else LC40R[rname]; LC = L_b.sum(0); A_b = A_keep[y]; A = A_b.sum(0)
            ld, _ = lc_burden(LC, by[str(y)], k_me)
            ld_b = L_b / LC * ld                                  # by age, in proportion to long COVID cases
            lcx[rname][str(y)] = {"daly": summ(ld), "h_daly": hist(ld / 1e6), "band_daly": [summ(ld_b[i]) for i in range(5)],
                                  "per_case": summ(ld / LC / (1 + yllr))}
            cases_b = A_b + L_b; daly_b = A_b * k_me + ld_b
            cases, daly = cases_b.sum(0), daly_b.sum(0)
            combox[rname][str(y)] = {"cases": summ(cases), "daly": summ(daly), "A": summ(A), "B": summ(LC),
                                     "share_B": float(np.median(LC / cases)), "h_cases": hist(cases / 1e6), "h_daly": hist(daly / 1e6),
                                     "band_cases": [summ(cases_b[i]) for i in range(5)], "band_daly": [summ(daly_b[i]) for i in range(5)]}
    out["criteria"][c]["lcx"] = lcx
    out["criteria"][c]["combox"] = combox
# ================= ALL LONG COVID + CLASSIC ME =================
for c in CRIT:
    A_keep, dw_c = KEEP_A[c]
    combo = {}
    for y in (2026, 2040):
        A_b, L_b = A_keep[y], LC_KEEP[y]
        kA, kL = dw_c * (1 + yllr), dw_lc * (1 + yllr)
        cases_b = A_b + L_b; daly_b = A_b * kA + L_b * kL
        cases, daly = cases_b.sum(0), daly_b.sum(0)
        A, L = A_b.sum(0), L_b.sum(0)
        combo[str(y)] = {"cases": summ(cases), "daly": summ(daly), "A": summ(A), "B": summ(L),
                         "share_B": float(np.median(L / cases)), "h_cases": hist(cases / 1e6), "h_daly": hist(daly / 1e6),
                         "band_cases": [summ(cases_b[i]) for i in range(5)], "band_daly": [summ(daly_b[i]) for i in range(5)]}
    out["criteria"][c]["combo"] = combo
    print(f"COMBO {c:7s} 2026 {combo['2026']['cases'][1]/1e6:.1f}M DALY {combo['2026']['daly'][1]/1e6:.1f}M  2040 {combo['2040']['cases'][1]/1e6:.1f}M")
for c in CRIT:
    r = out["criteria"][c]
    print(f"{c:7s} postCOVID ME: RECOVER {r['2026']['B'][1]/1e6:5.1f}M | from LC {r['lcroute']['2026']['B'][1]/1e6:5.1f}M ({r['lcroute']['2026']['B'][0]/1e6:.1f}-{r['lcroute']['2026']['B'][2]/1e6:.1f}) | both {r['both']['2026']['B'][1]/1e6:5.1f}M  total both {r['both']['2026']['cases'][1]/1e6:.1f}M  2040 rec {r['2040']['cases'][1]/1e6:.1f} lc {r['lcroute']['2040']['cases'][1]/1e6:.1f}")
print(f"LONG COVID 2026 {lc_res['2026']['cases'][1]/1e6:.1f}M ({lc_res['2026']['cases'][0]/1e6:.0f}-{lc_res['2026']['cases'][2]/1e6:.0f})  DALY {lc_res['2026']['daly'][1]/1e6:.1f}M  "
      f"2040 {lc_res['2040']['cases'][1]/1e6:.1f}M  surv {lc_res['surv'][1]/1e6:.1f} new {lc_res['new'][1]/1e6:.1f}  ME share {lc_res['me_share']}")
print("chainLC", [(c[0], round(c[1], 3) if c[1] else None, round(c[2] / 1e6, 1)) for c in chainLC])

# ================= ALL LONG COVID, ROUTE 2: CONTROLLED COHORTS =================
# Infections x share still ill. Each infection carries a risk of long COVID that is measured against people
# without infection (controlled cohorts), and each case has a chance of still being ill now. No self-reported
# long COVID and no judgement about which symptoms infection caused: the uninfected comparison groups do that.
# Its draws come from their own generator, so every number above stays the same.
rng_lc2 = np.random.default_rng(20260821 + 2)
def L2(lo, hi): return logn(lo, hi, r=rng_lc2)
# risk 6 months after a first Omicron infection in a vaccinated adult with a confirmed infection, above the
# uninfected: RIVM 10.4% at 3 months (de Bruijn 2024), Scotland 7.9% at 6 months (Hastie 2023), Japan 6.3% (Iba
# 2024), RECOVER-Adult 5.4% at 3 and 5.7% at 15 months with a stricter index (Thaweethai 2025)
a6 = L2(0.045, 0.10)
# who answers: people still ill after a positive test are more likely to fill in a long COVID survey (Scotland 9%
# response, the Dutch study by invitation); Lifelines and RECOVER-Adult enrolled people before the outcome was known
resp = cl(L2(0.65, 1.0))
# infections that were never confirmed: the cohorts counted tested (mostly symptomatic) infections; the model counts all
asym = cl(L2(0.25, 0.45)); asym_rr = cl(L2(0.10, 0.50))
c_asym = (1 - asym) + asym * asym_rr
# relative risks, controlled cohorts: pre-Omicron unvaccinated vs Omicron vaccinated (RIVM Delta/Omicron 1.7,
# EPILOC 2.0, Zurich OR 0.42, Scotland the other way 0.5-0.85; VA records 3.0); Omicron unvaccinated vs vaccinated
# (meta-analysis OR 0.77 for any dose, Green 2025)
r_pre2 = L2(1.0, 2.6)
r_ou2 = L2(1.0, 1.8)
# still ill: two courses from 6 months on. Controlled excess was flat from 6 to 12-18 months in Scotland and
# RECOVER, fell 40% from 4-8 to 9-12 months in CHASING COVID; of RECOVER's likely long COVID at 12 months about half
# crossed below the threshold by 36 months (Reeder 2026, an upper bound); Zurich work ability flat to 3 years.
f_slow = cl(L2(0.40, 0.85))    # share of 6-month cases on the slow course
h_fast = L2(0.5, 1.8)          # recovery rate per year, fast course
h_slow = L2(0.05, 0.25)        # recovery rate per year, slow course
s3 = L2(1.0, 1.5)              # cases at 3-6 months relative to 6 months
# severity of cases now (limited a lot / a little / not limited). The cohorts count anyone with one or more symptoms
# above the uninfected, so many cases are mild: Swiss health workers, only 38% of those with such symptoms said they
# had long COVID, and 71% of those had no or minor limits (Saurer 2026); Zurich, of those not recovered at 12 months,
# 14% moderate and 9% severe impairment (Ballouz 2026); RECOVER-Adult, persistently high symptoms in 37% of the excess
# still above its threshold at 15 months (a stricter definition)
s_lot = cl(L2(0.08, 0.30)); s_not = cl(L2(0.25, 0.55))
s_lit = np.clip(1 - s_lot - s_not, 0.10, 1)
SEV2 = np.stack([s_lot, s_lit, s_not]); SEV2 = SEV2 / SEV2.sum(0)

def S_avg(a, b):
    """Share of 6-month cases still ill, averaged over infections spread evenly from a to b years ago."""
    a = np.broadcast_to(a, (N,)) if np.ndim(a) == 0 else a
    b = np.broadcast_to(b, (N,)) if np.ndim(b) == 0 else b
    lo1, hi1 = np.clip(a, 0.25, 0.5), np.clip(b, 0.25, 0.5)
    part = s3 * (hi1 - lo1)
    lo2, hi2 = np.maximum(a, 0.5), np.maximum(b, 0.5)
    def ex(h): return (np.exp(-h * (lo2 - 0.5)) - np.exp(-h * (hi2 - 0.5))) / h
    part = part + f_slow * ex(h_slow) + (1 - f_slow) * ex(h_fast)
    return part / (b - a)

def S_at(t):
    return np.where(t < 0.25, 0.0, np.where(t < 0.5, s3, f_slow * np.exp(-h_slow * (t - 0.5)) + (1 - f_slow) * np.exp(-h_fast * (t - 0.5))))

def reinf_units(m_old, m_new, t_start, t_mid):
    """Reinfections per ever-infected person, weighted by risk (r_re, decay) and by the share still ill:
    m_old of them evenly from t_start to t_mid years ago, then m_new from t_mid years ago to now."""
    tot = 0.0; K = 24
    for seg, (m0, m1, ta, tb) in enumerate([(0, m_old, t_start, t_mid), (m_old, m_old + m_new, t_mid, 0.0)]):
        width = (m1 - m0) / K
        for k in range(K):
            x = m0 + (k + 0.5) * width
            t = ta + (tb - ta) * (k + 0.5) / K
            tot = tot + r_re * decay ** x * S_at(t) * width
    return tot

def units(q, v, t_pre, t_om, m_old, m_new, t_start, t_mid):
    first = q * r_pre2 * S_avg(*t_pre) + (1 - q) * (v + (1 - v) * r_ou2) * S_avg(*t_om)
    return first, reinf_units(m_old, m_new, t_start, t_mid)

# world, mid-2026: first infections before Omicron mostly mid-2020 to end 2021, Omicron first infections Dec 2021 to
# early 2023 (China); reinfections from early 2022, the later ones at the model's attack rate since early 2024
m_new26 = np.minimum(attack * 2.4, m26); m_old26 = m26 - m_new26
U1_w, Ur_w = units(q_g, v_w, (4.5, 6.0), (3.3, 4.5), m_old26, m_new26, 4.3, 2.4)
U_w = U1_w + Ur_w
p_ad2 = ever_inf * a6 * resp * c_asym * U_w * g_B               # adults, now
LC2_b = band_rates(profB, p_ad2, 2026) * (SH[2026] * POP[2026])[:, None]
LC2 = LC2_b.sum(0)
dw2 = (SEV2 * DW_LV).sum(0)

def f_r2(e):
    """Route 2, world 2026, as a product of its steps (for the sensitivity analysis)."""
    return POP[2026] * e["age"] * e["ever_inf"] * e["a6"] * e["resp"] * e["c_asym"] * e["U"] * e["g_B"]
age2 = LC2 / (POP[2026] * p_ad2)
env2 = {"age": age2, "ever_inf": ever_inf, "a6": a6, "resp": resp, "c_asym": c_asym, "U": U_w, "g_B": g_B}
assert np.allclose(f_r2(env2), LC2)

# UK, early 2024 (when the ONS survey of route 1 was taken): first infections before Omicron Mar 2020 to Dec 2021,
# Omicron first infections Dec 2021 to 2023, reinfections from March 2022
q_uk, v_uk = CH["United Kingdom"][0], CH["United Kingdom"][1]
m24b = np.clip(m26 - attack * 2.4, 0, None)
U1_uk, Ur_uk = units(q_uk, v_uk, (2.2, 3.9), (1.0, 2.2), m24b, np.zeros(N), 1.9, 0.0)
uk_adult = ever_inf * a6 * resp * c_asym * (U1_uk + Ur_uk)
uk_all = (band_rates(profB, uk_adult, 2026) * UK[:, None]).sum(0)
uk_r1 = lc_uk * att_avg0                                   # route 1, UK early 2024, caused by infection
# US adults, 2024 (NHIS: self-reported, no comparison group)
q_us, v_us = CH["United States"][0], CH["United States"][1]
U1_us, Ur_us = units(q_us, v_us, (2.5, 4.3), (1.4, 2.6), m24b, np.zeros(N), 2.3, 0.0)
us_adult = ever_inf * a6 * resp * c_asym * (U1_us + Ur_us)

both_lc = np.sqrt(LC26 * LC2)                               # geometric mean of the two routes, per draw
r2 = {
    "2026": {"cases": summ(LC2), "daly": summ(LC2 * dw2 * (1 + yllr)), "yld": summ(LC2 * dw2),
             "band_cases": [summ(LC2_b[i]) for i in range(5)], "parts": [summ(LC2 * SEV2[i]) for i in range(3)]},
    "both": {"cases": summ(both_lc), "daly": summ(np.sqrt(LC26 * dw_lc * LC2 * dw2) * (1 + yllr)), "ratio": summ(LC2 / LC26),
             "parts": [summ(np.sqrt(LC26 * sev_parts[i] * LC2 * SEV2[i])) for i in range(3)]},
    "inputs": {k: summ(v) for k, v in {"a6": a6, "resp": resp, "c_asym": c_asym, "r_pre2": r_pre2, "r_ou2": r_ou2, "f_slow": f_slow,
               "h_fast": h_fast, "h_slow": h_slow, "s3": s3, "dw2": dw2, "U_w": U_w, "U1_w": U1_w, "Ur_w": Ur_w,
               "S1": S_at(np.full(N, 1.0)), "S1_5": S_at(np.full(N, 1.5)), "S3": S_at(np.full(N, 3.0)), "S5": S_at(np.full(N, 5.0))}.items()},
    "sev": [summ(SEV2[i]) for i in range(3)],
    "uk2024": {"route2": summ(uk_all), "route1": summ(uk_r1), "route1_selfrep": summ(lc_uk),
               "route2_lot": summ(uk_all * SEV2[0]), "route1_lot": summ(lc_uk * LC_SPLIT[0] * att[0]), "selfrep_lot": summ(lc_uk * LC_SPLIT[0]),
               "route2_lim": summ(uk_all * (SEV2[0] + SEV2[1])), "route1_lim": summ(lc_uk * (LC_SPLIT[0] * att[0] + LC_SPLIT[1] * att[1]))},
    "us2024_adult": summ(us_adult),
}
# sensitivity: each step at its 5th / 95th percentile, others varying; share of the spread (Spearman r^2)
rows = []
base = LC2; mid = float(np.median(base))
for nm in ["age", "ever_inf", "a6", "resp", "c_asym", "U", "g_B"]:
    v = env2[nm]; lo, hi = np.percentile(v, [5, 95])
    rows.append([nm, float(np.median(f_r2({**env2, nm: lo}))), float(np.median(f_r2({**env2, nm: hi}))),
                 stats.spearmanr(v[sub], base[sub]).statistic ** 2])
# inside U: which inputs drive it
for nm, v in {"r_pre2": r_pre2, "r_ou2": r_ou2, "r_re": r_re, "decay": decay, "n26": n26, "f_slow": f_slow,
              "h_fast": h_fast, "h_slow": h_slow, "s3": s3, "q_g": q_g, "v_w": v_w, "attack": attack}.items():
    rows.append(["U:" + nm, None, None, stats.spearmanr(v[sub], base[sub]).statistic ** 2])
tot2 = sum(r[3] for r in rows[:7])
r2["sens"] = [[r[0], None if r[1] is None else float(f"{r[1]:.4g}"), None if r[2] is None else float(f"{r[2]:.4g}"),
               round(100 * r[3] / tot2, 1)] for r in rows]       # shares of the inputs inside U are of the same total
lc_res["route2"] = r2
print(f"LC ROUTE 2 2026 {np.median(LC2)/1e6:.1f}M ({np.percentile(LC2,5)/1e6:.0f}-{np.percentile(LC2,95)/1e6:.0f})"
      f"  DALY {np.median(LC2*dw2*(1+yllr))/1e6:.1f}M  both {np.median(both_lc)/1e6:.1f}M  UK2024 r2 {np.median(uk_all):.2%} r1 {np.median(uk_r1):.2%}")

out["shared"] = {k: summ(v) for k, v in {
    "p_fukuda": p_fukuda, "secular": secular, "drift40": drift40, "ever_inf": ever_inf, "exc_iom": exc_iom,
    "s_recov": s_recov, "s_confrm": s_confrm, "persist": persist, "q_g": q_g, "q_r": q_r,
    "n26": n26, "n_rec": n_rec, "r_re": r_re, "era": era, "decay": decay, "R_pre": R_pre, "R_ou": R_ou, "v_w": v_w, "v_r": v_r, "base_health": base_health, "lc_hist": lc_hist, "gLC": g_LC, "e_inact": e_inact, "e_rest": e_rest, "reinf": reinf, "attack": attack, "atten": atten,
    "surv14": surv14, "p_lot": p_lot, "p_lit": p_lit, "p_pand": p_pand, "a_pand": a_pand, "pand_inf": pand_inf, "pand_rel": pand_rel, "persist_new": persist_new, "yllr": yllr, "gA": g_A, "gB": g_B,
    "pathogen": pathogen, "helminth": helminth,
}.items()}
out["shared"]["profA"] = [summ(profA[i]) for i in range(5)]
out["shared"]["profB"] = [summ(profB[i]) for i in range(5)]
json.dump(out, open(OUT, "w"))

# PAIS burden page: medians of each part, and 2,000 linked draws (every 150th) rounded to 3 significant figures.
def sig3(v):
    return [float(f"{x:.3g}") for x in v]
pais_out = {"model": os.path.basename(OUT), "criteria": "CCC", "route": "both", "year": 2026, "countries": NAT}
for reg, acc in PAIS.items():
    keys = ["A", "B", "Lno", "Ad", "Bd", "Lnod"]
    pais_out[reg] = {"pop": acc["pop"], "med": {k: float(f"{np.median(acc[k]):.4g}") for k in keys},
                     "d": {k: sig3(acc[k][::N // 2000][:2000]) for k in keys}}
json.dump(pais_out, open(OUT.replace("model_output_", "pais_draws_"), "w"), separators=(",", ":"))  # same date as OUT; the PAIS page reads the newest
print("era", [round(v, 2) for v in out["shared"]["era"]], "reinf", [round(v, 2) for v in out["shared"]["reinf"]])
