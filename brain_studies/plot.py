"""Charts of post-mortem brain research: studies_number.png, studies_share.png, donors.png, each with a landscape copy (wide/) and solid copies.
    python3 -I brain_studies/plot.py        after analyse.py
"""
import csv, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from chart_credit import add_credit
INK, MUTED, GRID, BG = "#e9efe9", "#a7bdb2", "#ffffff1f", "#0e2a22"
PEACH, BLUE, MINT = "#f2b880", "#7fb2f0", "#9fd8b5"
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "text.color": INK})
R = [{k: (float(v) if v and k != "disease" else v) for k, v in r.items()} for r in csv.DictReader(open(os.path.join(HERE, "by_disease.csv")))]
FATAL = {r["disease"]: r["often_fatal"] for r in R}
NAME = {"Alzheimer's disease": "Alzheimer’s", "Parkinson's disease": "Parkinson’s", "Huntington's disease": "Huntington’s", "Progressive supranuclear palsy": "PSP*", "Multiple system atrophy": "MSA*", "Bipolar disorder": "Bipolar"}


def glow(fig):      # as funding_over_time/analyse.py
    w, h = fig.get_size_inches(); ny = 400; nx = max(2, int(ny * w / h)); u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
    d = np.clip(np.hypot((u - 0.1) / 1.2, v / 0.8), 0, 1); cols = np.array([matplotlib.colors.to_rgb(c) for c in ("#1f4d3e", "#12342a", "#0e2a22", "#0b231c")])
    ax = fig.add_axes([0, 0, 1, 1], zorder=-100); ax.set_axis_off()
    ax.imshow(np.stack([np.interp(d, [0, 0.38, 0.62, 1], cols[:, k]) for k in range(3)], -1), extent=[0, 1, 0, 1], aspect="auto", origin="upper")


def save(fig, name):
    d, f = os.path.split(os.path.join(HERE, name)); os.makedirs(os.path.join(d, "solid"), exist_ok=True); dpi = 300 if d == HERE else 200
    fig.savefig(os.path.join(d, f), dpi=dpi, transparent=True); glow(fig); fig.savefig(os.path.join(d, "solid", f), dpi=dpi, facecolor=BG); plt.close(fig)


def fmt(v, per=False):      # estimates: two significant figures
    if per: return f"{v:.0f}" if v >= 10 else f"{v:.1f}" if v >= .1 else f"{v:.1g}"
    return f"{round(v, -2 if v >= 1000 else -1 if v >= 100 else 0):,.0f}"


def chart(name, shape, title, sub, rows, ticks, src, legend=None, per=False, xmax=None):
    """rows: (disease, [(value, lo, hi, colour)]); log axis with a lane for 0 at the left. Two groups: often fatal first."""
    G = [("Often fatal", [r for r in rows if FATAL[r[0]]]), ("Usually not fatal", [r for r in rows if not FATAL[r[0]]])]
    ys, heads, y0 = {}, [], 0
    for g, q in G:
        heads.append((g, y0)); y0 += .95
        for r in q: ys[r[0]] = y0; y0 += 1
        y0 += .35
    tall = shape == "tall"; W, Ht = (5.2, 8.9) if tall else (14, 9.9); M = .04 if tall else .02; fs = 12.5 if tall else 16
    fig = plt.figure(figsize=(W, Ht)); px = lambda inch: 1 - inch / Ht
    fig.text(M, px(.42 if tall else .5), title, fontsize=17.5 if tall else 26, fontweight="bold")
    for i, l in enumerate(sub if tall else [" ".join(sub)]): fig.text(M, px((.74 if tall else .95) + .25 * i), l, fontsize=12 if tall else 15.5, color=MUTED)
    top = (.95 if tall else 1.15) + (.25 * len(sub) if tall else 0) + (.3 if legend else 0)
    if legend:
        x = M
        for c, t in legend:
            a = fig.text(x, px(top - .2), "● ", fontsize=fs, color=c); b = fig.text(x + (.04 if tall else .018), px(top - .2), t, fontsize=fs - .5, color=MUTED)
            x = b.get_window_extent(fig.canvas.get_renderer()).x1 / fig.bbox.width + (.05 if tall else .025)
    left = .325 if tall else .15; ax = fig.add_axes([left, .1 if tall else .11, .96 - left - (.07 if tall else .03), px(top) - (.1 if tall else .11)])
    for s in ax.spines.values(): s.set_visible(False)
    ax.patch.set_alpha(0); ax.tick_params(length=0, colors=MUTED, labelsize=fs - 1)
    lo = np.log10(ticks[0]); zero = lo - .45; X = lambda v: np.log10(v) if v > 0 else zero; n = y0 - .35
    for g, y in heads: ax.text(M, y, g, transform=matplotlib.transforms.blended_transform_factory(fig.transFigure, ax.transData), fontsize=fs - .5, va="center", color="#f28e80" if g == "Often fatal" else MINT, fontweight="bold")
    for d, pts in rows:
        i = ys[d]; me = d == "ME/CFS"; ax.axhline(i, color=GRID, lw=.8, zorder=0)
        ax.text(M, i, NAME.get(d, d), transform=matplotlib.transforms.blended_transform_factory(fig.transFigure, ax.transData), fontsize=fs, va="center", color=PEACH if me else INK, fontweight="bold" if me else "normal")
        off = .19 if len(pts) > 1 else 0
        for j, (v, a, b, c) in enumerate(pts):
            y = i + (j * 2 - 1) * off; col = PEACH if me and not legend else c
            if b > a: ax.plot([X(max(a, 10 ** lo * .8)), X(b)], [y, y], color=col, alpha=.38, lw=6 if tall else 8, solid_capstyle="round", zorder=1)
            ax.plot(X(v), y, "o", color=col, ms=8 if tall else 11, mec=BG, mew=1, zorder=3, clip_on=False)
            ax.annotate(f"{v:,.0f}" if legend else fmt(v, per), (X(max(v, b)) if v else zero, y), xytext=(8 if tall else 11, 0), textcoords="offset points", fontsize=fs - (2 if off else 1), va="center", color=INK, annotation_clip=False)
    ax.set_ylim(n - .4, -.6); ax.set_xlim(zero if any(p[0] == 0 for _, q in rows for p in q) else lo - .1, np.log10(xmax or ticks[-1]) + .12)
    tk = ([zero] if any(p[0] == 0 for _, q in rows for p in q) else []) + [np.log10(t) for t in ticks]
    ax.set_xticks(tk, (["0"] if len(tk) > len(ticks) else []) + [f"{t:,g}" for t in ticks]); ax.set_yticks([]); ax.grid(axis="x", color=GRID, lw=.8); ax.set_axisbelow(True)
    for i, l in enumerate(src[::-1]): fig.text(M, .02 + .024 * i if tall else .022 + .022 * i, l, fontsize=9.5 if tall else 12, color=MUTED)
    add_credit(fig, "v3"); save(fig, name if tall else "wide/" + name)


if __name__ == "__main__":
    PSP = "*PSP: progressive supranuclear palsy. MSA: multiple system atrophy."
    for sh in ("tall", "wide"):
        chart("studies_number.png", sh, "Post-mortem brain studies", ["Estimated number in PubMed. Bar: 95% range."],
              [(r["disease"], [(r["studies"], r["studies_lo"], r["studies_hi"], MINT)]) for r in R], [1, 10, 100, 1000, 10000], [PSP, "Data: PubMed, sample read by an AI model"])
        chart("studies_share.png", sh, "Post-mortem brain studies", ["Per 1,000 papers on the disease. Bar: 95% range."],
              [(r["disease"], [(r["per_1000_papers"], r["per_1000_lo"], r["per_1000_hi"], MINT)]) for r in sorted(R, key=lambda r: -r["per_1000_papers"])], [.1, 1, 10, 100], [PSP, "Data: PubMed, sample read by an AI model"], per=True)
        D = sorted(R, key=lambda r: -r["nih_donors"])
        chart("donors.png", sh, "Brains in two brain banks", ["Donors with each diagnosis."],
              [(r["disease"], [(r["nih_donors"],) * 3 + (MINT,)] + ([(r["nl_autopsies"],) * 3 + (BLUE,)] if r["nl_autopsies"] != "" else [])) for r in D], [1, 10, 100, 1000], [PSP, "Data: NIH NeuroBioBank, Netherlands Brain Bank"],
              xmax=4500, legend=[(MINT, "US (NIH)"), (BLUE, "Netherlands")])
