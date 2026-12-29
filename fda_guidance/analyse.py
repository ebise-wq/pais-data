"""FDA guidance and company trials: matched before-after comparison (protocol and results: README.md).
    python3 -I fda_guidance/analyse.py       -> results.json, per_disease.csv   (about a minute)
Needs cache/trials_<date>.json.gz from fetch.py. Seed fixed in the protocol.
"""
import collections, csv, glob, gzip, json, math, os, re
from concurrent.futures import ProcessPoolExecutor
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
SEED, RUNS = 680415024, 1000
Y0, M = 2006, 249                       # month 0 = 2006-01; last month = 2026-09
PRE, GAP, POST, MINPRE, MINN = 60, 12, 72, 36, 5
# Diseases with FDA guidance outside the event list (earlier, later, or excluded by the rules): not usable as comparisons.
EVER = (r"lupus|influenza|acne|otitis media|sinusitis|chronic bronchitis|smallpox|variola|anthrax|osteopor|obes|overweight|"
        r"weight loss|gingivit|vasomotor|hot flash|menopaus|vulvar|postoperative nausea|coccidioid|malaria|gastro-?o?esophageal reflux|"
        r"erosive esoph|heartburn|stimulant|cocaine|methamphet|pain|analges|multiple myeloma|prostat|epilep|seizure|insomnia|anxiety|"
        r"hypertension|exercise-induced|spondyl|prediab|glucose|insulin|polycystic kidney|gaucher|chagas|leishman|dengue|filaria|"
        r"helminth|schisto|trachoma|mpox|monkeypox|plague|ebola|catheter|bacter[ae]mia|meningitis|pharyngit|tonsil|myelodysplas|"
        r"leuk[ae]mia|lymphoma|burn|skin ulcer|leg ulcer|foot ulcer|wound|vomiting|nausea|covid|sars|coronavirus|infection.{0,10}hospital|"
        r"radiation|hypercholest|hyperlipid|dyslipid|psychotic|schizo.{0,3}adjunct|mucopolysacc|homocyst|phenylket|urea cycle|hiv|aids")
GENERIC = set("""Disease;Syndrome;Recurrence;Fibrosis;Inflammation;Ischemia;Edema;Fever;Hemorrhage;Neoplasm Metastasis;Body Weight;
Motor Activity;Signs and Symptoms;Pathologic Processes;Rare Diseases;Congenital Abnormalities;Adenocarcinoma;Carcinoma;Agnosia;Plaque, Amyloid;
Influenza in Birds;Sudden Infant Death;Ulcer;Necrosis;Hypersensitivity;Hypersensitivity, Immediate;Communicable Diseases;Infections;Neoplasms;
Fatigue;Hypoxia;Blindness;Spasm;Dyspnea;Cough;Carcinoma, Squamous Cell;Neoplasms, Glandular and Epithelial;Neoplasms by Site;
Neoplasms by Histologic Type;Thoracic Neoplasms;Lung Neoplasms;Bronchial Neoplasms;Respiratory Tract Neoplasms;Arthritis;Joint Diseases;Rheumatic Diseases;
Hepatitis;Liver Diseases;Lung Diseases;Lung Diseases, Obstructive;Kidney Diseases;Heart Diseases;Eye Diseases;Skin Diseases;Hepatitis, Chronic;
Diabetes Mellitus, Insulin-Dependent, 12;Parkinson Disease 4, Autosomal Dominant Lewy Body;Aggression;Emergencies;Critical Illness;Death;Shock;
Virus Diseases;Bacterial Infections;Mycoses;Respiratory Aspiration;Respiratory Tract Infections;Pneumonia;Weight Loss;Disease Progression;
Wounds and Injuries;Hearing Loss;Vision Disorders;Musculoskeletal Diseases;Mental Disorders;Depression""".replace("\n", "").split(";"))
VAX = re.compile(r"vaccin|immunogenic", re.I)
INFECT = "CABP HPYL ABSSSI HCV HABP CUTI CIAI HIVPREV HIVTX TB GONO VVC COLDS BV RSV UUTI CMV HBV HDV MAC CDIFF LYME LICE RABIES".split()


def month(d):
    return (int(d[:4]) - Y0) * 12 + int(d[5:7]) - 1


def load():
    f = sorted(glob.glob(os.path.join(HERE, "cache", "trials_*.json.gz")))[-1]
    L = [r for r in json.load(gzip.open(f)) if not VAX.search(r["t"])]
    seen, out = set(), []
    for r in L:
        if r["id"] in seen: continue
        seen.add(r["id"]); r["mo"] = month(r["d"]); r["x"] = " ; ".join(r["c"] + [r["t"]]); out.append(r)
    return out


def vectors(rows):
    """Monthly counts of one unit: company, phase 2, phase 3, non-company, first trial of each company; plus (month, company)."""
    v = np.zeros((5, M))
    first = {}
    ev = []
    for r in sorted(rows, key=lambda r: r["mo"]):
        if r["k"] == "INDUSTRY":
            v[0, r["mo"]] += 1
            v[1, r["mo"]] += "PHASE2" in r["p"]; v[2, r["mo"]] += "PHASE3" in r["p"]
            if r["s"] not in first: first[r["s"]] = 1; v[4, r["mo"]] += 1
            ev.append((r["mo"], r["s"]))
        else:
            v[3, r["mo"]] += 1
    return v, ev


def units(L):
    G = list(csv.DictReader(open(os.path.join(HERE, "guidance.csv"))))
    guided = {}
    for g in G:
        m = re.compile(g["match"], re.I); x = re.compile(g["exclude"], re.I) if g["exclude"] else None
        guided[g["id"]] = [r for r in L if m.search(r["x"]) and not (x and x.search(r["x"]))]
    allre = re.compile("|".join([EVER] + [g["match"] for g in G]), re.I)
    for r in L: r["g"] = bool(allre.search(r["x"]))
    by = collections.defaultdict(list); kids = collections.defaultdict(set)
    for r in L:
        for t in set(r["m"]): by[t].append(r)
        if len(r["m"]) == 1:
            for a in r["a"]: kids[a].add(r["m"][0])
    ctl = {}
    for t, R in by.items():
        ind = [r for r in R if r["k"] == "INDUSTRY"]
        if len(ind) < 5 or t in GENERIC or len(kids[t]) >= 8 or allre.search(t): continue
        if sum(r["g"] for r in ind) >= .25 * len(ind): continue
        ctl[t] = R
    return G, guided, ctl


def windows(d, gap=GAP):
    pre0, post1 = max(0, d - PRE), min(M, d + POST)
    return pre0, d, d + gap, post1


def lr(V, d, gap=GAP, win=None):
    a, b, c, e = win or windows(d, gap)
    return np.log((V[..., c:e].sum(-1) + .5) / (e - c)) - np.log((V[..., a:b].sum(-1) + .5) / (b - a))


def pick(v, C, d, k, skip=None):
    """The k comparison units nearest in level and trend of company trials before month d (C: units x months)."""
    a, b = max(0, d - PRE), d
    ok = C[:, a:b].sum(1) >= MINN
    if skip is not None: ok[skip] = False
    idx = np.flatnonzero(ok)
    if k is None: return idx

    def feat(X):
        lev = np.log((X[..., a:b].sum(-1) + .5) / (b - a))
        tr = np.log((X[..., b - 24:b].sum(-1) + .5) / 24) - np.log((X[..., a:b - 24].sum(-1) + .5) / (b - 24 - a))
        return np.stack([lev, tr], -1)
    F, f = feat(C[idx]), feat(v)
    return idx[np.argsort((((F - f) / F.std(0)) ** 2).sum(1), kind="stable")[:k]]


def effect(V, CC, d, j, o=0, gap=GAP, win=None):
    """log ratio of the unit minus the mean log ratio of its comparisons (outcome o), and its variance."""
    a, b, c, e = win or windows(d, gap)
    cl = lr(CC[j, o], d, gap, win)
    y = lr(V[o], d, gap, win) - cl.mean()
    return y, 1 / (V[o, a:b].sum() + .5) + 1 / (V[o, c:e].sum() + .5) + cl.var(ddof=1) / len(cl)


def pool(y, v):
    y, v = np.asarray(y), np.asarray(v)
    w = 1 / v; m = (w * y).sum() / w.sum()
    q = (w * (y - m) ** 2).sum(); t2 = max(0, (q - len(y) + 1) / (w.sum() - (w ** 2).sum() / w.sum()))
    w = 1 / (v + t2)
    return (w * y).sum() / w.sum(), t2


def boot(y, v, rng, n=2000, g=None):
    y, v = np.asarray(y), np.asarray(v); out = []
    for _ in range(n):
        if g is None:
            i = rng.integers(0, len(y), len(y)); out.append(pool(y[i], v[i])[0])
        else:
            A, B = np.flatnonzero(g), np.flatnonzero(~g)
            i, k = rng.choice(A, len(A)), rng.choice(B, len(B)); out.append(pool(y[i], v[i])[0] - pool(y[k], v[k])[0])
    return np.percentile(out, [2.5, 97.5])


def split(y, v, g, rng):
    """Difference between two groups of guided diseases; p from 5,000 reshuffles of the group labels."""
    y, v, g = np.asarray(y), np.asarray(v), np.asarray(g, bool)
    f = lambda g: pool(y[g], v[g])[0] - pool(y[~g], v[~g])[0]
    d = f(g); null = np.array([f(rng.permutation(g)) for _ in range(5000)])
    lo, hi = boot(y, v, rng, g=g)
    return dict(n1=int(g.sum()), n0=int((~g).sum()), r1=math.exp(pool(y[g], v[g])[0]), r0=math.exp(pool(y[~g], v[~g])[0]),
                ratio=math.exp(d), lo=math.exp(lo), hi=math.exp(hi), p=float((np.abs(null) >= abs(d)).mean()))


BINS = [(12 * k, 12 * k + 12) for k in range(-5, 6)]


def many(units_, CC, k=10, skips=None, gap=GAP, outcomes=(0, 1, 2, 3, 4), bins=True):
    """All statistics for a set of (V, month)."""
    Y = {o: ([], []) for o in outcomes}; D = ([], []); E = [([], []) for _ in BINS]; J = []
    for n, (V, d) in enumerate(units_):
        j = pick(V[0], CC[:, 0], d, k, None if skips is None else skips[n]); J.append(j)
        r = {}
        for o in outcomes:
            r[o] = effect(V, CC, d, j, o, gap); Y[o][0].append(r[o][0]); Y[o][1].append(r[o][1])
        if 3 in outcomes:
            D[0].append(r[0][0] - r[3][0]); D[1].append(r[0][1] + r[3][1])
        if bins:
            for (s, e), (ys, vs) in zip(BINS, E):
                if d + s < 0 or d + e > M: continue
                y, v = effect(V, CC, d, j, 0, win=(max(0, d - PRE), d, d + s, d + e)); ys.append(y); vs.append(v)
    return Y, D, E, J


def placebo(a):
    seed, dates, CC, sizes, n = a
    rng = np.random.default_rng(seed); out = []
    for _ in range(n):
        us, sk, used = [], [], set()
        for d, s in zip(rng.permutation(dates), sizes):
            tot = CC[:, 0, max(0, d - PRE):d].sum(1); ok = [i for i in np.flatnonzero(tot >= MINN) if i not in used]
            if s is not None:                       # size-matched version: one of the 15 nearest in size
                ok = sorted(ok, key=lambda i: abs(math.log(tot[i] / s)))[:15]
            i = int(rng.choice(ok)); used.add(i); us.append((CC[i], d)); sk.append(i)
        Y, D, E, _ = many(us, CC, skips=sk)
        out.append([pool(*Y[o])[0] for o in Y] + [pool(*D)[0]] + [pool(*e)[0] for e in E])
    return out


def ppml(us, CC, J, rng):
    def tot(X, d):
        a, b, c, e = windows(d); return X[..., a:b].sum(-1), X[..., c:e].sum(-1)
    T = [(*tot(V[0], d), *(t.sum() for t in tot(CC[j, 0], d))) for (V, d), j in zip(us, J)]

    def solve(T):
        lo, hi = -4., 4.
        for _ in range(50):
            m = (lo + hi) / 2; s = sum(b - (a + b) * (r := B / A * math.exp(m)) / (1 + r) for a, b, A, B in T)
            lo, hi = (m, hi) if s > 0 else (lo, m)
        return lo
    B = [solve([T[i] for i in rng.integers(0, len(T), len(T))]) for _ in range(1000)]
    return dict(ratio=math.exp(solve(T)), lo=math.exp(np.percentile(B, 2.5)), hi=math.exp(np.percentile(B, 97.5)))


def main():
    L = load(); G, guided, ctl = units(L); rng = np.random.default_rng(SEED)
    names = sorted(ctl); cv = [vectors(ctl[t]) for t in names]; CC = np.stack([c[0] for c in cv])
    U, small = [], []
    for g in G:
        V, ev = vectors(guided[g["id"]]); d = month(g["date"]); d += int(g["date"][8:]) > 15   # nearest month start
        n = V[0, max(0, d - PRE):d].sum()
        (U if n >= MINN else small).append(dict(g, V=V, ev=ev, d=d, pre=int(n)))
    us = [(u["V"], u["d"]) for u in U]; dates = np.array([u["d"] for u in U])
    Y, D, E, J = many(us, CC)
    y, v = map(np.array, Y[0])
    # placebo runs, in parallel
    W = os.cpu_count() or 2; seeds = np.random.SeedSequence(SEED).spawn(2 * W)
    jobs = [(s, dates, CC, [None] * len(U) if i < W else [u["pre"] for u in U], math.ceil(RUNS / W)) for i, s in enumerate(seeds)]
    with ProcessPoolExecutor(W) as ex: P = list(ex.map(placebo, jobs))
    P0, P1 = np.array(sum(P[:W], [])), np.array(sum(P[W:], []))
    obs = [pool(*Y[o])[0] for o in Y] + [pool(*D)[0]] + [pool(*e)[0] for e in E]
    lab = ["company", "phase2", "phase3", "noncompany", "newcompanies", "company_vs_noncompany"] + [f"y{s//12:+d}" for s, _ in BINS]
    data = [Y[o] for o in Y] + [D] + E
    res = {}
    for i, l in enumerate(lab):
        lo, hi = boot(*data[i], rng)
        p = lambda P: float((np.abs(P[:, i] - P[:, i].mean()) >= abs(obs[i] - P[:, i].mean())).mean())
        res[l] = dict(n=len(data[i][0]), ratio=math.exp(obs[i]), lo=math.exp(lo), hi=math.exp(hi), p=p(P0), p_size=p(P1),
                      placebo_mean=math.exp(P0[:, i].mean()), placebo_sd=float(P0[:, i].std()),
                      placebo_mean_size=math.exp(P1[:, i].mean()), placebo_sd_size=float(P1[:, i].std()),
                      placebo_lo=math.exp(np.percentile(P1[:, i], 2.5)), placebo_hi=math.exp(np.percentile(P1[:, i], 97.5)))
    # number of different companies per window
    def firms(ev, d):
        a, b, c, e = windows(d); f = lambda s, t: len({x for m, x in ev if s <= m < t})
        return f(a, b), f(c, e), (e - c) / (b - a)
    fy, fv = [], []
    for u, j in zip(U, J):
        q = [firms(cv[i][1], u["d"]) for i in j]; b, a, _ = firms(u["ev"], u["d"])
        cl = np.array([math.log((x[1] + .5) / (x[0] + .5)) for x in q])
        fy.append(math.log((a + .5) / (b + .5)) - cl.mean()); fv.append(1 / (a + .5) + 1 / (b + .5) + cl.var(ddof=1) / len(cl))
    lo, hi = boot(fy, fv, rng); res["companies"] = dict(n=len(fy), ratio=math.exp(pool(fy, fv)[0]), lo=math.exp(lo), hi=math.exp(hi))
    # questions 2 and 3, and first vs new guidance
    S = {}
    for key in ("specific", "early"):
        i = [n for n, u in enumerate(U) if u[key] != ""]; S[key] = split(y[i], v[i], [U[n][key] == "1" for n in i], rng)
    S["first_ever"] = split(y, v, [u["prior"] == "" for u in U], rng)
    S["infection"] = split(y, v, [u["id"] in INFECT for u in U], rng)
    i = [n for n, u in enumerate(U) if u["specific"] != "" and u["id"] not in INFECT]
    S["specific_no_infections"] = split(y[i], v[i], [U[n]["specific"] == "1" for n in i], rng)
    # robustness
    R = {}
    def rob(name, sub=None, **kw):
        s = us if sub is None else [us[i] for i in sub]
        Yk = many(s, CC, outcomes=(0,), bins=False, **kw)[0][0]; lo, hi = boot(*Yk, rng, n=1000)
        R[name] = dict(n=len(s), ratio=math.exp(pool(*Yk)[0]), lo=math.exp(lo), hi=math.exp(hi))
    rob("5 nearest", k=5); rob("20 nearest", k=20); rob("all comparison diseases, no matching", k=None); rob("no transition gap", gap=0)
    rob("guidance up to 2021", [i for i, u in enumerate(U) if u["date"] < "2022"])
    rob("without infections", [i for i, u in enumerate(U) if u["id"] not in INFECT])
    rob("first-ever guidance only", [i for i, u in enumerate(U) if not u["prior"]])
    R["Poisson (large diseases count more)"] = dict(n=len(U), **ppml(us, CC, J, rng))
    loo = [(math.exp(pool(np.delete(y, i), np.delete(v, i))[0]), U[i]["name"]) for i in range(len(U))]
    # uptake of the named endpoint: share of trials with a matching primary outcome, before and after, companies and others
    up = []
    for u in U:
        if u["specific"] != "1" or not u["endpoint"]: continue
        e = re.compile(u["endpoint"], re.I); a, b, c, z = windows(u["d"]); q = {}
        for k in ("INDUSTRY", "other"):
            for w, (s, t) in dict(pre=(a, b), post=(c, z)).items():
                T = [r for r in guided[u["id"]] if s <= r["mo"] < t and (r["k"] == "INDUSTRY") == (k == "INDUSTRY") and r["o"]]
                q[k, w] = (sum(bool(e.search(r["o"])) for r in T), len(T))
        up.append((u["id"], q))
    def lo_(x, n): return math.log((x + .5) / (n - x + .5)), 1 / (x + .5) + 1 / (n - x + .5)
    UP = {}
    for k in ("INDUSTRY", "other"):
        a = [(lo_(*q[k, "post"]), lo_(*q[k, "pre"])) for _, q in up if q[k, "post"][1] >= 3 and q[k, "pre"][1] >= 3]
        yy, vv = [p[0] - q[0] for p, q in a], [p[1] + q[1] for p, q in a]; l, h = boot(yy, vv, rng)
        tot = lambda w: sum(q[k, w][0] for _, q in up) / sum(q[k, w][1] for _, q in up)
        mean = lambda w: float(np.mean([q[k, w][0] / q[k, w][1] for _, q in up if q[k, "post"][1] >= 3 and q[k, "pre"][1] >= 3]))
        UP[k] = dict(n=len(a), odds_ratio=math.exp(pool(yy, vv)[0]), lo=math.exp(l), hi=math.exp(h), share_pre=mean("pre"), share_post=mean("post"))
    upd = dict(up)
    out = dict(seed=SEED, runs=len(P0), guided=len(G), analysed=len(U), too_small=[(u["name"], u["pre"]) for u in small], comparisons=len(names),
               tau=math.sqrt(pool(y, v)[1]), detectable=math.exp(2.8 * P1[:, 0].std()), main=res, split=S, robust=R,
               leave_one_out=[min(loo), max(loo)], uptake=UP)
    json.dump(out, open(os.path.join(HERE, "results.json"), "w"), indent=1, ensure_ascii=False)
    with open(os.path.join(HERE, "per_disease.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("id,name,date,prior,specific,early,company_pre,company_post,post_months,ratio,lo,hi,noncompany_ratio,endpoint_pre,endpoint_post,comparisons".split(","))
        for n, u in enumerate(U):
            a, b, c, e = windows(u["d"]); q = upd.get(u["id"]); sh = lambda k: "" if not q or not q["INDUSTRY", k][1] else "%d/%d" % q["INDUSTRY", k]
            w.writerow([u["id"], u["name"], u["date"], u["prior"], u["specific"], u["early"], u["pre"], int(u["V"][0, c:e].sum()), e - c,
                        *("%.2f" % math.exp(x) for x in (y[n], y[n] - 1.96 * v[n] ** .5, y[n] + 1.96 * v[n] ** .5, Y[3][0][n])), sh("pre"), sh("post"),
                        "; ".join(names[i] for i in J[n])])
    return out


if __name__ == "__main__":
    o = main()
    print(o["guided"], "guided,", o["analysed"], "analysed; too small:", o["too_small"]); print(o["comparisons"], "comparison diseases; tau", round(o["tau"], 2), "detectable", round(o["detectable"], 2))
    for k in ("main", "split", "robust", "uptake"):
        print("--", k)
        for l, r in o[k].items(): print(f"{l:38s}", {a: (round(b, 3) if isinstance(b, float) else b) for a, b in r.items()})
    print("leave one out", o["leave_one_out"])
