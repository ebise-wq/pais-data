"""Is research volume (papers, trials) linked to whether a disease mostly affects women or men?

Run from the repo root: python3 -I sex/analyse_sex.py
Inputs: expanded/burden_interactive_2021-2025.json (the site's 173 diseases: DALYs, papers and weighted
trials per year, shortfalls against the site's default trend), expanded/counts_all_2026-12-17.csv (number of
trials found, for the unweighted check), sex/sex_labels.csv (approximate female share of cases, coded by hand).
Outputs (sex/): sex_results_2021-2025.csv (all models, robustness checks and sex-class averages, one
table; the `table` column says which), sex_by_disease_2021-2025.csv, sex_interactive.json (the chart's data).

Research volume tracks burden, so every model adjusts for log10 DALYs. Main outcome: log10 papers or
trials per year. Main exposure: female share of cases (0-1), reported per +10 percentage points.
Measles has no trials figure (its trial search failed the check), so trials models use 175 diseases.
"""
import json
import os
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
import statsmodels.api as sm

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.join(HERE, "..", "expanded")
SEED = 88774815  # drawn from a random number generator
rng = np.random.default_rng(SEED)
N_PERM = 10000
N_NOISE = 2000

J = json.load(open(os.path.join(EXP, "burden_interactive_2021-2025.json")))
FIRST120 = set(pd.read_csv(os.path.join(EXP, "burden_vs_research_expanded_2021-2025.csv"))["label"])
cnt = pd.read_csv(os.path.join(EXP, "counts_all_2026-12-17.csv")).set_index("disease")["trials_counted"]
recs = []
for r in J["rows"]:
    if r["kind"] != "c":
        continue
    recs.append({"label": r["label"], "short": r["short"], "group": r["cat"], "low_income": bool(r["gh"]),
                 "original_13": bool(r["o13"]), "first_120": r["label"] in FIRST120, "dalys": r["d"],
                 "papers_per_year": r["papers"]["n"], "trials_per_year": r["trials"].get("n"),
                 "trials_unweighted_per_year": cnt[r["label"]] / 5 if r["trials"].get("n") is not None else None,
                 # actual / trend against the site's default trend (common worldwide; all 173 for low-income)
                 "papers_vs_trend": 1 / r["papers"]["sf"],
                 "trials_vs_trend": (1 / r["trials"]["sf"]) if r["trials"].get("n") is not None else None})
d = pd.DataFrame(recs)
lab = pd.read_csv(os.path.join(HERE, "sex_labels.csv"))
d = d.merge(lab, on="label", how="left", validate="1:1")
assert d["female_share"].notna().all() and len(d) == J["ncomp"]
N = len(d)


def sex_class(f):
    if f >= 0.95: return "female-specific"
    if f <= 0.05: return "male-specific"
    if f >= 0.60: return "female-dominant"
    if f <= 0.40: return "male-dominant"
    return "balanced"


d["sex_class"] = d["female_share"].map(sex_class)
d["log_dalys"] = np.log10(d["dalys"])
d["log_papers"] = np.log10(d["papers_per_year"])
d["log_trials"] = np.log10(d["trials_per_year"])
d["log_trials_unw"] = np.log10(d["trials_unweighted_per_year"].astype(float))
d["f10"] = d["female_share"] * 10  # coefficient = change per +10 percentage points
d["group"] = d["group"].replace({"Maternal/neonatal": "MatNeo"})
d["papers_5y"] = (d["papers_per_year"] * 5).round().astype(int)
d["trials_5y"] = (d["trials_per_year"].astype(float) * 5).round()
d["female_dom"] = (d["sex_class"] == "female-dominant").astype(int)
d["male_dom"] = (d["sex_class"] == "male-dominant").astype(int)

nonspec = d[~d["sex_class"].isin(["female-specific", "male-specific"])].copy()
OUT = {"papers": "log_papers", "trials": "log_trials"}
rows = []


def fold(b):  # log10 coefficient -> multiplier
    return 10 ** b


def add(metric, sample, model, term, fit, n, logscale=True, note=""):
    b, se, p = fit.params[term], fit.bse[term], fit.pvalues[term]
    lo, hi = fit.conf_int().loc[term]
    f = fold if logscale else np.exp
    rows.append({"metric": metric, "sample": sample, "model": model, "term": term, "n": n,
                 "coef": round(b, 4), "se": round(se, 4), "p": round(p, 4),
                 "multiplier": round(f(b), 3), "mult_ci_low": round(f(lo), 3), "mult_ci_high": round(f(hi), 3),
                 "note": note})


def ols(formula, data):
    return smf.ols(formula, data).fit(cov_type="HC3")


def perm_p(formula, data, term, strata=None):
    """Permutation p for one term: shuffle female share (within strata if given), refit by least squares."""
    import patsy
    yv, X = patsy.dmatrices(formula, data, return_type="dataframe")
    j = list(X.columns).index(term)
    Xm, yv = X.to_numpy().copy(), yv.to_numpy().ravel()
    obs = np.linalg.lstsq(Xm, yv, rcond=None)[0][j]
    x = Xm[:, j].copy()
    groups = None if strata is None else [np.where(data[strata].to_numpy() == g)[0] for g in data[strata].unique()]
    hits = 0
    for _ in range(N_PERM):
        if groups is None:
            xs = rng.permutation(x)
        else:
            xs = x.copy()
            for idx in groups:
                xs[idx] = rng.permutation(x[idx])
        Xm[:, j] = xs
        if abs(np.linalg.lstsq(Xm, yv, rcond=None)[0][j]) >= abs(obs):
            hits += 1
    return (hits + 1) / (N_PERM + 1)


perms = {}
for metric, y in OUT.items():
    ns, dd = nonspec.dropna(subset=[y]), d.dropna(subset=[y])  # measles has no trials figure
    # 1. Main: continuous female share, non-sex-specific diseases
    for name, form in [("DALYs", f"{y} ~ log_dalys + f10"), ("DALYs + group", f"{y} ~ log_dalys + f10 + C(group)"),
                       ("DALYs + low-income", f"{y} ~ log_dalys + f10 + low_income")]:
        fit = ols(form, ns)
        add(metric, "non-sex-specific", name, "f10", fit, len(ns), note="per +10 pp female")
    perms[(metric, "DALYs")] = perm_p(f"{y} ~ log_dalys + f10", ns, "f10")
    perms[(metric, "DALYs + group")] = perm_p(f"{y} ~ log_dalys + f10 + C(group)", ns, "f10", strata="group")

    # 2. Unadjusted (no DALYs), for reference
    fit = ols(f"{y} ~ f10", ns)
    add(metric, "non-sex-specific", "unadjusted", "f10", fit, len(ns), note="no burden adjustment")

    # 3. Categories, all diseases, balanced = reference
    cat = "C(sex_class, Treatment(reference='balanced'))"
    for name, form in [("DALYs", f"{y} ~ log_dalys + {cat}"), ("DALYs + group", f"{y} ~ log_dalys + {cat} + C(group)")]:
        fit = ols(form, dd)
        for t in fit.params.index:
            if t.startswith("C(sex_class"):
                add(metric, f"all {len(dd)}", name, t, fit, len(dd), note="vs balanced")
    # female-dominant vs male-dominant directly
    fit = ols(f"{y} ~ log_dalys + female_dom + male_dom", ns)
    t = fit.t_test("female_dom - male_dom")
    b = float(np.ravel(t.effect)[0]); se = float(np.ravel(t.sd)[0]); p = float(np.ravel(t.pvalue)[0])
    rows.append({"metric": metric, "sample": "non-sex-specific", "model": "DALYs", "term": "female-dominant minus male-dominant",
                 "n": len(ns), "coef": round(b, 4), "se": round(se, 4), "p": round(p, 4),
                 "multiplier": round(10 ** b, 3), "mult_ci_low": round(10 ** (b - 1.96 * se), 3),
                 "mult_ci_high": round(10 ** (b + 1.96 * se), 3), "note": "contrast"})

    # 4. Negative binomial on 5-year counts (log link, so exp(coef))
    cnt = f"{metric}_5y"
    for name, form in [("NB, DALYs", f"{cnt} ~ np.log(dalys) + f10"), ("NB, DALYs + group", f"{cnt} ~ np.log(dalys) + f10 + C(group)")]:
        fit = smf.negativebinomial(form, ns).fit(disp=0, maxiter=500)
        add(metric, "non-sex-specific", name, "f10", fit, len(ns), logscale=False, note="per +10 pp female")

models = pd.DataFrame(rows)
models["perm_p"] = [perms.get((r.metric, r.model), np.nan) if (r.term == "f10" and r.model in ("DALYs", "DALYs + group"))
                    else np.nan for r in models.itertuples()]

# Robustness: main model (DALYs + f10, non-sex-specific) under variations
rob = []


def rob_fit(metric, label, data, y, extra=""):
    fit = ols(f"{y} ~ log_dalys + f10{extra}", data)
    lo, hi = fit.conf_int().loc["f10"]
    rob.append({"metric": metric, "variant": label, "n": len(data), "multiplier": round(10 ** fit.params["f10"], 3),
                "ci_low": round(10 ** lo, 3), "ci_high": round(10 ** hi, 3), "p": round(fit.pvalues["f10"], 4)})


for metric, y in OUT.items():
    ns, dd = nonspec.dropna(subset=[y]), d.dropna(subset=[y])
    rob_fit(metric, "main", ns, y)
    if metric == "trials":
        rob_fit(metric, "unweighted trial counts", ns, "log_trials_unw")
    rob_fit(metric, "only the first 120 diseases", ns[ns["first_120"]], y)
    rob_fit(metric, "only the 56 added diseases", ns[~ns["first_120"]], y)
    rob_fit(metric, "only common worldwide diseases", ns[~ns["low_income"]], y)
    rob_fit(metric, "adjusted for low-income", ns, y, " + low_income")
    rob_fit(metric, "without original 13", ns[~ns["original_13"]], y)
    rob_fit(metric, "only high/medium-confidence labels", ns[ns["confidence"] != "low"], y)
    rob_fit(metric, "only high-confidence labels", ns[ns["confidence"] == "high"], y)
    rob_fit(metric, "breast cancer included (share 0.99)", dd[~dd["sex_class"].isin(["male-specific"]) &
                                                          ((dd["female_share"] < 0.95) | (dd["label"] == "Breast cancer"))], y)
    for g in sorted(ns["group"].unique()):
        rob_fit(metric, f"without {g}", ns[ns["group"] != g], y)
    rob_fit(metric, "NCDs only", ns[ns["group"] == "NCD"], y)
    rob_fit(metric, "cancers only", ns[ns["group"] == "Cancer"], y)
    rob_fit(metric, "infectious + NTD only", ns[ns["group"].isin(["Infectious", "NTD"])], y)
    # robust regression (Huber) to downweight outliers
    hub = smf.rlm(f"{y} ~ log_dalys + f10", ns, M=sm.robust.norms.HuberT()).fit()
    lo, hi = hub.conf_int().loc["f10"]
    rob.append({"metric": metric, "variant": "Huber robust regression", "n": len(ns),
                "multiplier": round(10 ** hub.params["f10"], 3), "ci_low": round(10 ** lo, 3),
                "ci_high": round(10 ** hi, 3), "p": round(hub.pvalues["f10"], 4)})
    # label error: perturb each female share by noise scaled to label confidence
    sd = ns["confidence"].map({"high": 0.03, "medium": 0.07, "low": 0.12}).to_numpy()
    bs, ps = [], []
    work = ns.copy()
    for _ in range(N_NOISE):
        work["f10"] = 10 * np.clip(ns["female_share"].to_numpy() + rng.normal(0, sd), 0.05, 0.95)
        fit = ols(f"{y} ~ log_dalys + f10", work)
        bs.append(fit.params["f10"]); ps.append(fit.pvalues["f10"])
    bs = np.array(bs)
    rob.append({"metric": metric, "variant": "label noise (2,000 draws): median, 5-95% of estimates", "n": len(ns),
                "multiplier": round(10 ** np.median(bs), 3), "ci_low": round(10 ** np.percentile(bs, 5), 3),
                "ci_high": round(10 ** np.percentile(bs, 95), 3), "p": round(float(np.mean(np.array(ps) < 0.05)), 3)})

# Per disease: actual / trend against the site's default trend (as on the 173-disease page), so the reader
# can see which diseases drive the result. Taken from the interactive's JSON, not refitted here.
cols = ["label", "group", "low_income", "sex_class", "female_share", "confidence", "basis", "dalys", "papers_per_year",
        "trials_per_year", "papers_vs_trend", "trials_vs_trend"]
out = d[cols].copy()
for c in ("papers_vs_trend", "trials_vs_trend", "trials_per_year"):
    out[c] = out[c].astype(float).round(3)
out.sort_values(["female_share", "label"]).to_csv(os.path.join(HERE, "sex_by_disease_2021-2025.csv"), index=False)


def gmean_ci(v):
    """Geometric mean of actual / trend with a 95% t interval on the log scale."""
    from scipy import stats
    l = np.log10(np.asarray(v, float)); l = l[~np.isnan(l)]
    m = l.mean()
    if len(l) < 2:
        return len(l), 10 ** m, None, None
    h = stats.t.ppf(0.975, len(l) - 1) * l.std(ddof=1) / np.sqrt(len(l))
    return len(l), 10 ** m, 10 ** (m - h), 10 ** (m + h)


CLASSES = ["female-specific", "female-dominant", "balanced", "male-dominant", "male-specific"]
summ = pd.DataFrame([{"sex_class": c, **{f"{m}_{k}": v for m in ("papers", "trials") for k, v in
                      zip(("n", "vs_trend", "lo", "hi"), gmean_ci(d.loc[d["sex_class"] == c, f"{m}_vs_trend"]))}}
                     for c in CLASSES]).set_index("sex_class")
print(summ.to_string())
print()
print(models[["metric", "sample", "model", "term", "n", "multiplier", "mult_ci_low", "mult_ci_high", "p", "perm_p"]].to_string())
print()
print(pd.DataFrame(rob).to_string())

# One results file: regression models, robustness checks, and sex-class averages (actual / trend).
res_models = models.rename(columns={"mult_ci_low": "ci_low", "mult_ci_high": "ci_high"}).assign(table="model")
res_rob = pd.DataFrame(rob).rename(columns={"variant": "model"}).assign(table="robustness", sample="non-sex-specific",
                                                                       term="f10")
res_rob.loc[res_rob["model"].str.startswith("label noise"), "note"] = "p = share of draws with p < 0.05"
res_cls = pd.concat([pd.DataFrame({"table": "sex class", "metric": m, "sample": f"all {N}", "model": "site's default trend",
                                   "term": summ.index, "n": summ[f"{m}_n"].to_numpy(),
                                   "multiplier": summ[f"{m}_vs_trend"].round(3).to_numpy(),
                                   "ci_low": summ[f"{m}_lo"].astype(float).round(3).to_numpy(),
                                   "ci_high": summ[f"{m}_hi"].astype(float).round(3).to_numpy(),
                                   "note": "geometric mean of actual / trend, 95% t interval"}) for m in ("papers", "trials")])
COLS = ["table", "metric", "sample", "model", "term", "n", "coef", "se", "p", "perm_p", "multiplier", "ci_low",
        "ci_high", "note"]
pd.concat([res_models, res_rob, res_cls])[COLS].to_csv(os.path.join(HERE, "sex_results_2021-2025.csv"), index=False)

# Data for the interactive chart (sex/sex_interactive.html)
line = {}
for m in ("papers", "trials"):
    ns = nonspec.dropna(subset=[f"{m}_vs_trend"]).copy()
    ns["ly"] = np.log10(ns[f"{m}_vs_trend"].astype(float))
    fit = smf.ols("ly ~ female_share", ns).fit(cov_type="HC3")
    xs = np.round(np.linspace(ns["female_share"].min(), ns["female_share"].max(), 25), 3)
    pr = fit.get_prediction(pd.DataFrame({"female_share": xs})).summary_frame(alpha=0.05)
    main = models[(models.metric == m) & (models.term == "f10")].set_index("model")
    line[m] = {"x": xs.tolist(), "y": np.round(10 ** pr["mean"], 4).tolist(),
               "lo": np.round(10 ** pr["mean_ci_lower"], 4).tolist(), "hi": np.round(10 ** pr["mean_ci_upper"], 4).tolist(),
               "n": len(ns),
               "models": {k: [float(main.loc[k, "multiplier"]), float(main.loc[k, "mult_ci_low"]),
                              float(main.loc[k, "mult_ci_high"]), float(main.loc[k, "p"])]
                          for k in ("DALYs", "DALYs + group", "DALYs + low-income")},
               "classes": {c: [int(summ.loc[c, f"{m}_n"])] + [None if pd.isna(summ.loc[c, f"{m}_{k}"]) else
                                                                round(float(summ.loc[c, f"{m}_{k}"]), 3)
                                                                for k in ("vs_trend", "lo", "hi")] for c in CLASSES}}
# ME/CFS and long COVID: not in any model or average. Shown against the same trend as on the 173-disease page.
# Female shares are approximations: about 70% for ME/CFS, about 62% for long COVID.
EXTRA = {"All ME/CFS (classic + post-COVID)": ("ME/CFS", 0.70), "Long COVID, incl. post-COVID ME": ("Long COVID", 0.62)}
extra = []
for r in J["rows"]:
    if r["label"] in EXTRA:
        name, f = EXTRA[r["label"]]
        extra.append({"label": name, "full": r["label"], "f": f, "d": r["d"],
                      "p": [r["papers"]["n"], round(1 / r["papers"]["sf"], 4)],
                      "t": [r["trials"]["n"], round(1 / r["trials"]["sf"], 4)]})
rowsj = []
for r in d.itertuples():
    rowsj.append({"label": r.label, "short": r.short, "cat": r.group.replace("MatNeo", "Maternal/neonatal"),
                  "gh": bool(r.low_income), "new": not r.first_120, "f": float(r.female_share), "conf": r.confidence,
                  "basis": r.basis, "cls": r.sex_class, "d": int(r.dalys),
                  "p": [r.papers_per_year, round(float(r.papers_vs_trend), 4)],
                  "t": None if pd.isna(r.trials_per_year) else [float(r.trials_per_year), round(float(r.trials_vs_trend), 4)]})
json.dump({"rows": rowsj, "extra": extra, "line": line, "n": N}, open(os.path.join(HERE, "sex_interactive.json"), "w"),
          separators=(",", ":"))
