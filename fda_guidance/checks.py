"""Checks added AFTER the first results of analyse.py were seen (README.md, "Checks added afterwards").
    python3 -I fda_guidance/checks.py     -> checks.json   (about a minute)
Weights here use only what was known before the guidance (the trials before, and the change among the comparison
diseases), not the trials after it: with the planned weights a disease that happened to grow counted more, which pushed even
the placebo runs above 1.
"""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyse as A
ST = {}


def eff(V, CC, d, j, o=0, win=None):
    a, b, c, e = win or A.windows(d)
    cl = A.lr(CC[j, o], d, win=win); y = A.lr(V[o], d, win=win) - cl.mean(); n = V[o, a:b].sum() + .5
    return y, 1 / n + 1 / (n * math.exp(cl.mean()) * (e - c) / (b - a)) + cl.var(ddof=1) / len(cl)


def stats(us, CC, first, skips=None):
    """Pooled log ratios: company; non-company; difference; first-ever; new after 8+ years; difference; by year."""
    J = [A.pick(V[0], CC[:, 0], d, 10, None if skips is None else skips[i]) for i, (V, d) in enumerate(us)]
    c = np.array([eff(V, CC, d, j) for (V, d), j in zip(us, J)]); n = np.array([eff(V, CC, d, j, 3) for (V, d), j in zip(us, J)])
    P = lambda x: A.pool(x[:, 0], x[:, 1])[0]
    dd = np.stack([c[:, 0] - n[:, 0], c[:, 1] + n[:, 1]], 1); f = np.asarray(first, bool)
    out = [P(c), P(n), P(dd), P(c[f]), P(c[~f]), P(c[f]) - P(c[~f]), P(n[f]), P(dd[f])]
    for s, e in A.BINS:
        x = np.array([eff(V, CC, d, j, win=(max(0, d - A.PRE), d, d + s, d + e)) for (V, d), j in zip(us, J) if d + s >= 0 and d + e <= A.M])
        out.append(P(x))
    return np.array(out), c, n, dd


def runs(a):
    seed, dates, sizes, first, CC, boost, n = a
    rng = np.random.default_rng(seed); out = []
    for _ in range(n):
        us, sk, used = [], [], set()
        for d, s in zip(dates, sizes):
            tot = CC[:, 0, max(0, d - A.PRE):d].sum(1)
            ok = sorted([i for i in np.flatnonzero(tot >= A.MINN) if i not in used], key=lambda i: abs(math.log(tot[i] / s)))[:15]
            i = int(rng.choice(ok)); used.add(i); V = CC[i]
            if boost != 1:
                V = V.copy(); a_, b_, c_, e_ = A.windows(d); V[0, c_:e_] += rng.poisson(V[0, c_:e_] * (boost - 1))
            us.append((V, d)); sk.append(i)
        out.append(stats(us, CC, first, sk)[0])
    return out


LAB = ["company", "noncompany", "company_vs_noncompany", "first_ever", "new_after_8y", "first_vs_new", "noncompany_first_ever",
       "company_vs_noncompany_first_ever"] + [f"y{s//12:+d}" for s, _ in A.BINS]


def main():
    L = A.load(); G, guided, ctl = A.units(L); names = sorted(ctl); rng = np.random.default_rng(A.SEED + 1); res = {}

    def prep(rows_ok):
        CC = np.stack([A.vectors([r for r in ctl[t] if rows_ok(r)])[0] for t in names]); U = []; S = []
        for g in G:
            V, _ = A.vectors([r for r in guided[g["id"]] if rows_ok(r)]); d = A.month(g["date"]) + (int(g["date"][8:]) > 15)
            n = V[0, max(0, d - A.PRE):d].sum(); a, b, c, e = A.windows(d)
            (U if n >= A.MINN else S).append(dict(g, V=V, d=d, pre=n, post=int(V[0, c:e].sum())))
        return CC, U, S
    sets = {"all": prep(lambda r: True), "US site": prep(lambda r: r["us"])}
    W = 4; jobs, key = [], []
    for name, (CC, U, S) in sets.items():
        par = ([u["d"] for u in U], [u["pre"] for u in U], [u["prior"] == "" for u in U], CC)
        for boost, n in ((1, 150 if name == "all" else 75), (1.3, 25)) if name == "all" else ((1, 75),):
            for s in np.random.SeedSequence([A.SEED, len(jobs)]).spawn(W): jobs.append((s, *par, boost, n)); key.append((name, boost))
    with ProcessPoolExecutor(W) as ex: out = list(ex.map(runs, jobs))
    for name, (CC, U, S) in sets.items():
        us = [(u["V"], u["d"]) for u in U]; f = np.array([u["prior"] == "" for u in U])
        o, c, n, dd = stats(us, CC, f)
        P = np.array(sum((x for x, k in zip(out, key) if k == (name, 1)), []))
        B = []
        for _ in range(1000):
            i = rng.integers(0, len(U), len(U)); g = f[i]; q = lambda x: A.pool(x[:, 0], x[:, 1])[0]
            B.append([q(c[i]), q(n[i]), q(dd[i]), q(c[i][g]), q(c[i][~g]), q(c[i][g]) - q(c[i][~g]), q(n[i][g]), q(dd[i][g])])
        B = np.percentile(B, [2.5, 97.5], axis=0); r = {}
        for i, l in enumerate(LAB):
            m, sd = P[:, i].mean(), P[:, i].std()
            r[l] = dict(ratio=math.exp(o[i]), placebo_mean=math.exp(m), placebo_lo=math.exp(np.percentile(P[:, i], 2.5)),
                        placebo_hi=math.exp(np.percentile(P[:, i], 97.5)), p=float((np.abs(P[:, i] - m) >= abs(o[i] - m)).mean()))
            if i < 8: r[l].update(lo=math.exp(B[0, i]), hi=math.exp(B[1, i]))
        r["n"], r["placebo_runs"] = len(U), len(P)
        for k in ("specific", "early"):
            i = [x for x, u in enumerate(U) if u[k] != ""]; r["split_" + k] = A.split(c[i, 0], c[i, 1], [U[x][k] == "1" for x in i], rng)
        res[name] = r
        if name == "all":
            # the page's three groups (a disease in only one), with a generator of their own so no other number moves
            r2, res["groups"] = np.random.default_rng(A.SEED + 4), {}
            for l, t in (("early", lambda u: u["early"] == "1"), ("named", lambda u: u["early"] == "0" and u["specific"] == "1"),
                         ("open", lambda u: u["early"] == "0" and u["specific"] == "0")):
                i = [x for x, u in enumerate(U) if t(u)]; q = A.boot(c[i, 0], c[i, 1], r2)
                res["groups"][l] = dict(n=len(i), ratio=math.exp(A.pool(c[i, 0], c[i, 1])[0]), lo=math.exp(q[0]), hi=math.exp(q[1]))
            Q = np.array(sum((x for x, k in zip(out, key) if k == ("all", 1.3)), []))[:, 0]
            res["planted_effect_1.3"] = dict(runs=len(Q), found=math.exp(Q.mean()), lo=math.exp(np.percentile(Q, 2.5)), hi=math.exp(np.percentile(Q, 97.5)),
                                             detected=float((np.abs(Q - P[:, 0].mean()) > 1.96 * P[:, 0].std()).mean()))
            res["too_small"] = [dict(name=u["name"], date=u["date"], pre=int(u["pre"]), post=u["post"]) for u in S]
            # known case: the 2008 heart-safety guidance for type 2 diabetes drugs (Hwang et al. 2017: 31% fewer entering phase 2)
            T = next(u for u in U if u["id"] == "T2D"); d = A.month("2009-01-01"); j = A.pick(T["V"][0], CC[:, 0], d, 10); K = {}
            for o_, l in ((0, "company"), (1, "phase2"), (2, "phase3")):
                y, v = eff(T["V"], CC, d, j, o_); K[l] = dict(ratio=math.exp(y), lo=math.exp(y - 1.96 * v ** .5), hi=math.exp(y + 1.96 * v ** .5))
            res["diabetes_2008"] = K
    json.dump(res, open(os.path.join(A.HERE, "checks.json"), "w"), indent=1, ensure_ascii=False)
    for k, r in res.items():
        print("==", k)
        if isinstance(r, list): print(r); continue
        for l, x in r.items(): print(f"  {l:34s}", {a: round(b, 3) if isinstance(b, float) else b for a, b in x.items()} if isinstance(x, dict) else x)


if __name__ == "__main__": main()
