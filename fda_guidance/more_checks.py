"""Follow-up checks, all added AFTER the first results were seen. -> more_checks.json   (about 20 seconds)
    python3 -I fda_guidance/more_checks.py
1. Do trials start using the endpoint the guidance names? Share of trials whose primary outcome text matches it, before and
   after; companies against non-company trials of the same disease.
2. Influenza and acne vulgaris meet the listing rules but were left off the list by mistake: the main result with them added.
3. The guided diseases too small for the main test, against all other diseases with the same number of company trials before.
4. The accepted-early-endpoint split, leaving out one disease at a time.
"""
import json, math, os, re, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyse as A
import checks as C
W = {"early": (-60, -24), "late": (-24, 0), "y0": (0, 12), "post": (12, 72)}
L = A.load(); G, guided, _ = A.units(L); rng = np.random.default_rng(A.SEED + 2); T = []
for g in G:
    if g["specific"] != "1" or not g["endpoint"]: continue
    e = re.compile(g["endpoint"], re.I); d = A.month(g["date"]) + (int(g["date"][8:]) > 15); q = {}
    for k in ("company", "other"):
        for w, (s, t) in W.items():
            R = [r for r in guided[g["id"]] if d + s <= r["mo"] < d + t and (r["k"] == "INDUSTRY") == (k == "company") and r["o"]]
            q[k + "_" + w] = (sum(bool(e.search(r["o"])) for r in R), len(R))
    T.append((g["id"], g["name"], q))


def lo(x): return math.log((x[0] + .5) / (x[1] - x[0] + .5)), 1 / (x[0] + .5) + 1 / (x[1] - x[0] + .5)
def add(*x): return tuple(map(sum, zip(*x)))
def test(f, skip=()):
    y, v, ids = [], [], []
    for i, n, q in T:
        if i in skip: continue
        r = f(q)
        if r: y.append(r[0]); v.append(r[1]); ids.append(i)
    l, h = A.boot(y, v, rng); return dict(n=len(y), odds_ratio=math.exp(A.pool(y, v)[0]), lo=math.exp(l), hi=math.exp(h))
def chg(a, b, k):
    def f(q):
        x, z = [add(*(q[k + "_" + w] for w in s)) for s in (a, b)]
        if min(x[1], z[1]) < 3: return None
        p, r = lo(z), lo(x); return p[0] - r[0], p[1] + r[1]
    return f
def did(q):
    c, o = chg(("early", "late"), ("post",), "company")(q), chg(("early", "late"), ("post",), "other")(q)
    return (c[0] - o[0], c[1] + o[1]) if c and o else None
res = {"company, before to after": test(chg(("early", "late"), ("post",), "company")), "non-company, before to after": test(chg(("early", "late"), ("post",), "other")),
       "company change relative to non-company": test(did), "company, years -5 to -3 vs -2 to -1 (trend before)": test(chg(("early",), ("late",), "company")),
       "company, years -2 to -1 vs after": test(chg(("late",), ("post",), "company"))}
res["company, before to after, without hepatitis C"] = test(chg(("early", "late"), ("post",), "company"), ("HCV",))
res["company change relative to non-company, without hepatitis C"] = test(did, ("HCV",))
res = {"uptake": res, "uptake_by_disease": {n: {k: "%d/%d" % x for k, x in q.items()} for _, n, q in T}}

# 2. the two forgotten diseases
ctl = _; names = sorted(ctl); CC = np.stack([A.vectors(ctl[t])[0] for t in names])
ADD = [dict(id="FLU", name="Influenza", date="2009-02-20", prior="", specific="1", early="0", match=r"influenza|\bflu\b", exclude=r"h(a)?emophilus|parainfluenza"),
       dict(id="ACNE", name="Acne vulgaris", date="2018-05-22", prior="2005", specific="1", early="0", match=r"\bacne\b", exclude=r"rosacea|inversa")]
U = []
for g in G + ADD:
    R = guided.get(g["id"]) or [r for r in L if re.search(g["match"], r["x"], re.I) and not re.search(g["exclude"], r["x"], re.I)]
    V, ev = A.vectors(R); d = A.month(g["date"]) + (int(g["date"][8:]) > 15); a, b, c, e = A.windows(d)
    U.append(dict(g, V=V, d=d, pre=int(V[0, a:b].sum()), post=int(V[0, c:e].sum())))
B = [u for u in U if u["pre"] >= A.MINN]; us = [(u["V"], u["d"]) for u in B]
st, comp, _n, _d = C.stats(us, CC, [u["prior"] == "" for u in B])
par = ([u["d"] for u in B], [u["pre"] for u in B], [u["prior"] == "" for u in B], CC, 1, 60)
if __name__ == "__main__":
    with C.ProcessPoolExecutor(4) as ex: P = np.array(sum(ex.map(C.runs, [(s, *par) for s in np.random.SeedSequence(A.SEED + 3).spawn(4)]), []))[:, 0]
    Y = A.many(us, CC, outcomes=(0,), bins=False)[0][0]; l1 = A.boot(*Y, rng); l2 = A.boot(comp[:, 0], comp[:, 1], rng)
    res["with_influenza_and_acne"] = dict(n=len(B), planned_weights=dict(ratio=math.exp(A.pool(*Y)[0]), lo=math.exp(l1[0]), hi=math.exp(l1[1])),
        weights_from_before=dict(ratio=math.exp(st[0]), lo=math.exp(l2[0]), hi=math.exp(l2[1]), placebo_mean=math.exp(P.mean()), p=float((np.abs(P - P.mean()) >= abs(st[0] - P.mean())).mean())),
        added={u["name"]: dict(pre=u["pre"], post=u["post"], ratio=math.exp(comp[i, 0]), lo=math.exp(comp[i, 0] - 1.96 * comp[i, 1] ** .5), hi=math.exp(comp[i, 0] + 1.96 * comp[i, 1] ** .5))
               for i, u in enumerate(B) if u["id"] in ("FLU", "ACNE")})
    # 3. diseases with 1 to 4 company trials before: any disease term without guidance, also those with fewer than 5 trials in all
    allre = re.compile("|".join([A.EVER] + [g["match"] for g in G]), re.I); by, kids = {}, {}
    for r in L:
        for t in set(r["m"]): by.setdefault(t, []).append(r)
        if len(r["m"]) == 1:
            for a in r["a"]: kids.setdefault(a, set()).add(r["m"][0])
    K = [A.vectors(R)[0][0] for t, R in by.items() if t not in A.GENERIC and len(kids.get(t, ())) < 8 and not allre.search(t)
         and sum(r["g"] for r in R if r["k"] == "INDUSTRY") < .25 * max(1, sum(r["k"] == "INDUSTRY" for r in R))]
    K = np.stack(K); obs, exp, draws, rows = 0, 0, np.zeros(10000), []
    for u in U:
        if not 1 <= u["pre"] < A.MINN: continue
        a, b, c, e = A.windows(u["d"]); q = K[K[:, a:b].sum(1) == u["pre"]][:, c:e].sum(1)
        obs += u["post"]; exp += q.mean(); draws += rng.choice(q, 10000)
        rows.append(dict(name=u["name"], pre=u["pre"], post=u["post"], expected=round(float(q.mean()), 1), comparisons=len(q), share_with_none=round(float((q == 0).mean()), 2)))
    res["small_diseases"] = dict(n=len(rows), pre=sum(r["pre"] for r in rows), post=obs, expected=float(exp), range=[float(x) for x in np.percentile(draws, [2.5, 97.5])],
                                 p=float((np.abs(draws - draws.mean()) >= abs(obs - draws.mean())).mean()), rows=rows)
    # 4. leave one out for the early-endpoint split (59 rows without the additions)
    k = [i for i, u in enumerate(B) if u["early"] != "" and u["id"] not in ("FLU", "ACNE")]; y, v = comp[k, 0], comp[k, 1]; g = np.array([B[i]["early"] == "1" for i in k])
    f = lambda m: math.exp(A.pool(y[m & g], v[m & g])[0] - A.pool(y[m & ~g], v[m & ~g])[0])
    loo = sorted((f(np.arange(len(k)) != j), B[k[j]]["name"]) for j in range(len(k)))
    res["early_leave_one_out"] = dict(all=f(np.ones(len(k), bool)), lowest=loo[0], highest=loo[-1])
    json.dump(res, open(os.path.join(A.HERE, "more_checks.json"), "w"), indent=1, ensure_ascii=False)
    for k, r in res.items():
        if k != "uptake_by_disease": print("==", k, json.dumps(r, indent=1) if k != "uptake" else "\n".join(f"{a}: { {x: round(z, 2) for x, z in b.items()} }" for a, b in r.items()))
