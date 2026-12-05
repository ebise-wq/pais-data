"""Charts B and C: stacked areas, one disease at a time, in the style of chart A (plot_lines.py).

Run after census.py and merge_trial_labels.py, from the repo root: python3 -I framing/plot_stack.py
It writes framing/stack_interactive.json, from which the page draws charts B and C (framing/stack_interactive.html).
With --png it also redraws the earlier PNG version of chart B. Chart B, frames: ME/CFS or long COVID; papers or trials; number per year or share. Chart C, study type of papers
(user's request, 2026-12-04): ME/CFS or long COVID; number per year or share. Writes
framing/stack_<disease>_<what>[_share].png (disease = mecfs, longcovid; what = papers, trials, types), each with a
solid copy and a landscape copy. Frames of papers come from the keyword census (census_estimates_<date>.csv), trials
are every registered trial (trials_frames_<date>.csv). Neutral, mixed and unclear are drawn as one layer (MAPS).
Study types come from the random sample only (100 papers per period, frames_<date>.csv), so their ranges are wider.
"""
import collections, csv, glob, json, os, sys
import numpy as np
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from plot_frames import FRAMES, MAPS, INK, MUTED, M, WRAP, save, smooth_steps, period_edges, STRATA, shares, rows as sample_rows
from plot_frames import BLUE, MINT, VIOLET, PEACH, GREY, DIM, wilson
from plot_lines import spread, nice_ticks, TRIAL_BINS, trials
from chart_credit import add_credit

HERE = os.path.dirname(os.path.abspath(__file__))
est = list(csv.DictReader(open(sorted(glob.glob(os.path.join(HERE, "census_estimates_*.csv")))[-1])))
SLUG = {"ME/CFS": "mecfs", "Long COVID": "longcovid"}
ALPHA = {"psychosomatic": 0.62, "neutral": 0.3, "biomedical": 0.5, "review_opinion": 0.3, "clinical": 0.4, "other": 0.55}
# Study types, bottom to top. "Other" includes qualitative studies (MAPS); its label is muted, its fill dim.
TYPE_CATS = [("epidemiological", "Epidemiological", BLUE), ("biological", "Biological", MINT),
             ("clinical", "Clinical", "#d6e6dc"), ("treatment", "Treatment", VIOLET),
             ("psychological", "Psychological", PEACH), ("review_opinion", "Review, opinion", GREY), ("other", "Other", DIM)]
LABEL_COL = {"other": MUTED}
NOUN = {"papers": "papers", "trials": "trials", "types": "papers"}


def cats_of(what):
    return TYPE_CATS if what == "types" else FRAMES


def values(disease, what, number):
    """edges and, per period, one value per frame (share, or papers/trials per year)."""
    edges, vals = [], []
    if what == "types":                               # random sample: share per period, times the PubMed count
        sh = shares("study_type", TYPE_CATS)
        edges = period_edges(disease)
        for st, (x0, x1) in zip([s for s in STRATA if s[0] == disease], edges):
            n = int(next(r["stratum_papers"] for r in sample_rows if (r["disease"], r["stratum"]) == st))
            vals.append([x * (n / (x1 - x0) if number else 1) for x in sh[st]])
        return edges, vals
    if what == "trials":
        for y0, y1 in TRIAL_BINS[disease]:
            rows = [r for r in trials if r["disease"] == disease and y0 <= int(r["start_year"]) <= y1]
            c = collections.Counter(MAPS["frame"].get(r["frame"], r["frame"]) for r in rows)
            x0 = 2021 if (disease, y0) == ("Long COVID", 2020) else y0
            edges.append((x0, y1 + 1))
            div = (y1 + 1 - x0) if number else max(len(rows), 1)
            vals.append([c[k] / div for k, _, _ in FRAMES])
        return edges, vals
    edges = period_edges(disease)
    for s, (x0, x1) in zip([s for s in STRATA if s[0] == disease], edges):
        rs = [e for e in est if e["disease"] == disease and e["stratum"] == s[1]]
        sh = collections.Counter()
        for e in rs:
            sh[MAPS["frame"].get(e["frame"], e["frame"])] += float(e["share"])
        scale = float(rs[0]["papers"]) / (x1 - x0) if number else 1
        vals.append([sh[k] * scale for k, _, _ in FRAMES])
    return edges, vals


def chart(disease, what, number, name, version, wide=False):
    e, v = values(disease, what, number)
    fig = plt.figure(figsize=(14, 7.6) if wide else (5.2, 6.6))
    fs = 15 if wide else 12.5
    cats = cats_of(what)
    fig.text(M, 0.93 if wide else 0.955, f"{disease} {NOUN[what]} by " + ("type" if what == "types" else "frame"), fontsize=26 if wide else 19, fontweight="bold",
             va="baseline")
    sub = (f"{NOUN[what].capitalize()} per year" + (" (estimated)" if what != "trials" else "")) if number else "Share, by period"
    fig.text(M, 0.885 if wide else 0.918, sub, fontsize=15 if wide else 12, color=MUTED, va="baseline")
    tot = [sum(x) for x in v]
    if number:
        ticks = nice_ticks(max(tot) * 1.05)
        top = max(ticks[-1], max(tot) * 1.04)
    else:
        ticks, top = [0, 0.25, 0.5, 0.75, 1.0], 1.0
    W = fig.get_figwidth() * 72
    ylab = (4 if not number else len(f"{max(ticks):,.0f}") + 0.5) * (fs - 1.5) * 0.6 + 8
    lab_w = 150 if wide else 104                       # room for the names at the right, in points
    ax = fig.add_axes([M + ylab / W, 0.2 if not wide else 0.17, 1 - 2 * M - ylab / W - lab_w / W - (0.12 if wide else 0),
                       0.66 if not wide else 0.64])
    xmin, xmax = e[0][0], e[-1][1]
    ax.set_xlim(xmin, xmax); ax.set_ylim(0, top)
    for t in ticks:
        ax.axhline(t, color="#ffffff1f", lw=1, zorder=0)
        ax.annotate(f"{t * 100:.0f}%" if not number else f"{t:,.0f}", (M, t), xycoords=("figure fraction", "data"),
                    fontsize=fs - 1.5, color=MUTED, va="center", annotation_clip=False)
    pos = ax.get_position(); unit = top / (pos.height * fig.get_figheight() * 72)
    x = np.linspace(xmin, xmax, 900)
    tr = 0.6 if e[0][1] - e[0][0] >= 5 else 0.25
    base = np.zeros_like(x); ends = []
    for j, (k, lab, col) in enumerate(cats):
        y = base + smooth_steps(x, e, [r[j] for r in v], tr)
        ax.fill_between(x, base, y, color=col, alpha=ALPHA.get(k, 0.5), lw=0, zorder=1 + j)
        ax.plot(x, y, color=col, lw=2.6, solid_capstyle="butt", zorder=5)
        last = v[-1][j]
        b0 = sum(v[-1][:j])
        val = f"{last * 100:.0f}%" if not number else f"{last:,.0f}" + (" a year" if wide else "")
        nm = WRAP.get(lab, lab) if not wide else lab
        ends.append((b0 + last / 2, nm, val, LABEL_COL.get(k, col)))
        base = y
    # at most two lines per label (user's request): the value ends the name's last line on phones
    labs = [f"{nm}\n{val}" if wide or "\n" not in nm and len(nm) > 12 else f"{nm} {val}" for _, nm, val, _ in ends]
    hs = [(l.count("\n") + 1) * (fs - 1) * 1.18 * unit for l in labs]
    # labels may reach down to the bottom of the year labels (they sit right of the plot), so a thin bottom layer's
    # label stays level with it (user's request, 2026-12-04)
    ys = spread([y for y, _, _, _ in ends], hs, -(6 + fs) * unit, top, 5 * unit)
    dx = (xmax - xmin) / (pos.width * W)
    for (yv, nm, val, col), l, y in zip(ends, labs, ys):
        ax.text(xmax + 9 * dx, y, l, color=col, fontsize=fs - 1, fontweight="semibold", va="center",
                ha="left", linespacing=1.12, zorder=6)
    span = xmax - xmin
    step = 10 if span > 25 else 5 if span > 9 else 1
    for xt in range(int(np.ceil(xmin / step) * step), int(xmax) + 1, step):
        if xt == xmax and step == 1:
            continue
        ax.text(xt + (0.5 if step == 1 else 0), -6 * unit, str(xt), ha="center", va="top", fontsize=fs - 1, color=INK)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_facecolor("none")
    if what == "trials":
        foot = "All registered trials (ClinicalTrials.gov, ISRCTN).\n" + (
            "2020 shown in 2021; 2026 so far." if disease == "Long COVID" else "2025–2026 so far.")
    elif what == "types":
        foot = "Random sample, 100 papers per period (PubMed): a 10%\nshare has a 95% range of about 6–17%." + (
            " 2020 shown in 2021." if disease == "Long COVID" else "")
    else:
        foot = "All keyword papers counted, the rest estimated\nfrom a random sample (PubMed)." + (
            " 2020 shown in 2021." if disease == "Long COVID" else "")
    if wide:
        foot = foot.replace("\n", " ")
    fig.text(M, 0.06 if wide else 0.075, foot, fontsize=12 if wide else 10, color=MUTED, va="baseline", linespacing=1.35)
    add_credit(fig, version)
    save(fig, os.path.join(HERE, "wide" if wide else "", name))
    plt.close(fig)


def periods(disease, what):
    """Per period: label, papers or trials in it (n) and the years its per-year number is spread over, as in values()."""
    if what == "trials":
        bins = TRIAL_BINS[disease]
        out = []
        for i, (y0, y1) in enumerate(bins):
            n = sum(r["disease"] == disease and y0 <= int(r["start_year"]) <= y1 for r in trials)
            x0 = 2021 if (disease, y0) == ("Long COVID", 2020) else y0
            lab = f"{y0}–{y1}" if y1 > y0 else str(y0)
            out.append({"label": lab + (" so far" if i == len(bins) - 1 else ""), "n": n, "years": y1 + 1 - x0})
        return out
    out = []
    for s, (x0, x1) in zip([s for s in STRATA if s[0] == disease], period_edges(disease)):
        if what == "types":
            n = int(next(r["stratum_papers"] for r in sample_rows if (r["disease"], r["stratum"]) == s))
        else:
            n = round(float(next(e["papers"] for e in est if e["disease"] == disease and e["stratum"] == s[1])))
        out.append({"label": s[1].replace("-", "–"), "n": n, "years": x1 - x0})
    return out


def ranges(disease, what):
    """95% range of each category's share per period, or None (trials: every registered trial is counted).
    Study types: Wilson interval of the random sample (about 100 papers per period). Paper frames: the keyword census
    range (keyword papers counted, Wilson interval for the sampled rest), rebuilt from census_estimates for the merged
    neutral layer: per frame, the sample count k and the non-keyword part b are recovered from share, low95 and high95
    (checked to reproduce all three), then the merged layer gets the Wilson interval of its summed k."""
    if what == "trials":
        return None
    out = []
    strata = [s for s in STRATA if s[0] == disease]
    if what == "types":
        sh = shares("study_type", TYPE_CATS)
        for st in strata:
            n = sum((r["disease"], r["stratum"]) == st for r in sample_rows)
            out.append([wilson(round(x * n), n) for x in sh[st]])
        return out
    for s in strata:
        rs = {e["frame"]: e for e in est if e["disease"] == disease and e["stratum"] == s[1]}
        nk = int(next(iter(rs.values()))["non_keyword_sample"])
        parts = {}
        for f, e in rs.items():
            sh_, lo_s, hi_s = float(e["share"]), float(e["low95"]), float(e["high95"])
            best = None
            for k in range(nk + 1):
                lo, hi = wilson(k, nk)
                b = (hi_s - lo_s) / (hi - lo)
                a = lo_s - lo * b
                err = abs(a + k / nk * b - sh_)
                if best is None or err < best[0]:
                    best = (err, k, a, b)
            assert best[0] < 0.002, (disease, s, f, best)
            parts[f] = best[1:]
        row = []
        for k_, _, _ in FRAMES:
            fs = [f for f in rs if MAPS["frame"].get(f, f) == k_]
            k = sum(parts[f][0] for f in fs); a = sum(parts[f][1] for f in fs)
            b = sum(parts[f][2] for f in fs) / len(fs)
            lo, hi = wilson(k, nk)
            row.append((a + lo * b, a + hi * b))
        out.append(row)
    return out


def export(path):
    """The numbers behind charts B and C for the interactive version (framing/stack_interactive.html):
    categories (bottom to top) and, per disease and chart, period edges, labels, counts and shares."""
    cats = {w: [[k, lab, col, ALPHA.get(k, 0.5), LABEL_COL.get(k, col)] for k, lab, col in cats_of(w)]
            for w in ("papers", "types")}
    out = {"cats": {"frames": cats["papers"], "types": cats["types"]}, "series": {}}
    for d in ("ME/CFS", "Long COVID"):
        for what in ("papers", "trials", "types"):
            e, v = values(d, what, False)
            ps = periods(d, what)
            rg = ranges(d, what)
            for i, (p, (x0, x1), sh) in enumerate(zip(ps, e, v)):
                p.update(x0=x0, x1=x1, share=[round(x, 4) for x in sh])
                if rg:
                    p["range"] = [[round(lo, 4), round(hi, 4)] for lo, hi in rg[i]]
            out["series"][f"{SLUG[d]}_{what}"] = ps
    json.dump(out, open(path, "w"), ensure_ascii=False, separators=(",", ":"))
    open(path, "a").write("\n")


if __name__ == "__main__":
    # Since 2026-12-05 the page draws charts B and C itself from the JSON (stack_interactive.html, user's request:
    # tap a year for the numbers, tap a name to move it to the bottom). --png redraws the earlier PNG version of
    # chart B (kept as "old" in the catalog).
    export(os.path.join(HERE, "stack_interactive.json"))
    for d in ("ME/CFS", "Long COVID"):
        for what in ("papers", "trials", "types"):
            for number in (True, False):
                e, v = values(d, what, number)
                print(d, what, "number" if number else "share", e[-1], [f"{x:.2f}" for x in v[-1]])
                if "--png" in sys.argv and what != "types":
                    for wide in (False, True):
                        chart(d, what, number, f"stack_{SLUG[d]}_{what}{'' if number else '_share'}.png", "v4", wide)
