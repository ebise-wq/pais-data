"""Chart A: psychosomatic/rehab research over time, ME/CFS and long COVID as two lines on the same axes.

Run after census.py and merge_trial_labels.py, from the repo root: python3 -I framing/plot_lines.py
Views (switches on the page): trials, papers or citations; share or number per year. Writes framing/lines_<what>
[_n].png (what = trials, papers, citations; _n = number per year), each with a solid copy and a landscape copy.
Papers and citations come from the keyword census (census_estimates_<date>.csv); trials are every registered trial
(trials_frames_<date>.csv), so they have no sampling range. The papers views show the 95% range as a light band.
"""
import collections, csv, glob, os, sys
import numpy as np
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from plot_frames import INK, MUTED, M, DARK, save, smooth_steps, period_edges, STRATA
from chart_credit import add_credit

HERE = os.path.dirname(os.path.abspath(__file__))
PEACH, VIOLET = "#f2b880", "#b48cf0"            # ME/CFS peach, long COVID violet (site convention)
DIS = [("ME/CFS", PEACH), ("Long COVID", VIOLET)]
est = list(csv.DictReader(open(sorted(glob.glob(os.path.join(HERE, "census_estimates_*.csv")))[-1])))
trials = [r for r in csv.DictReader(open(sorted(glob.glob(os.path.join(HERE, "trials_frames_*.csv")))[-1])) if not r["excluded"]]
TRIAL_BINS = {"ME/CFS": [(1995, 2004), (2005, 2009), (2010, 2014), (2015, 2019), (2020, 2024), (2025, 2026)],
              "Long COVID": [(2020, 2021), (2022, 2022), (2023, 2023), (2024, 2024), (2025, 2025), (2026, 2026)]}


def series(what, disease, number):
    """edges, value per period, (lo, hi) per period or None, total per period (papers/citations/trials per year or N)."""
    if what == "trials":
        edges, v, tot = [], [], []
        for y0, y1 in TRIAL_BINS[disease]:
            rows = [r for r in trials if r["disease"] == disease and y0 <= int(r["start_year"]) <= y1]
            x0 = 2021 if (disease, y0) == ("Long COVID", 2020) else y0
            edges.append((x0, y1 + 1))
            k = sum(r["frame"] == "psychosomatic" for r in rows)
            years = y1 + 1 - x0
            v.append(k / years if number else k / max(len(rows), 1)); tot.append(len(rows) / years if number else len(rows))
        return edges, v, None, tot
    edges = period_edges(disease)
    v, band, tot = [], [], []
    for s, (x0, x1) in zip([s for s in STRATA if s[0] == disease], edges):
        r = next(e for e in est if e["disease"] == disease and e["stratum"] == s[1] and e["frame"] == "psychosomatic")
        if what == "citations":
            share, total = float(r["citation_share"]), float(r["citations_total"])
            lo = hi = None
        else:
            share, total = float(r["share"]), float(r["papers"])
            lo, hi = float(r["low95"]), float(r["high95"])
        scale = total / (x1 - x0) if number else 1
        v.append(share * scale); tot.append(total / (x1 - x0) if number else total)
        band.append((lo * scale, hi * scale) if lo is not None else None)
    return edges, v, (band if band and band[0] is not None else None), tot


def spread(ys, hs, lo, hi, pad):
    """Positions for labels of heights hs near ys, kept apart and inside [lo, hi]."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    out = dict(zip(order, [ys[i] for i in order]))
    prev = None
    for i in order:
        y = max(out[i], lo + hs[i] / 2)
        if prev is not None:
            y = max(y, out[prev] + (hs[prev] + hs[i]) / 2 + pad)
        out[i] = y; prev = i
    if prev is not None and out[prev] + hs[prev] / 2 > hi:
        out[prev] = hi - hs[prev] / 2
        for a, b in zip(reversed(order[:-1]), reversed(order[1:])):
            out[a] = min(out[a], out[b] - (hs[a] + hs[b]) / 2 - pad)
    return [out[i] for i in range(len(ys))]


def nice_top(v):
    for m in (0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0):
        if v <= m:
            return m
    return 1.0


def nice_ticks(top):
    raw = top / 4
    mag = 10 ** np.floor(np.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    return [i * step for i in range(int(top / step + 1e-9) + 1)]


TITLES = {"trials": "trials", "papers": "papers", "citations": "citations"}


def chart(what, number, name, version, wide=False):
    data = {d: series(what, d, number) for d, _ in DIS}
    fig = plt.figure(figsize=(14, 7.6) if wide else (5.2, 6.6))
    fs = 15 if wide else 12.5
    fig.text(M, 0.93 if wide else 0.955, "Psychosomatic/rehab research", fontsize=26 if wide else 19, fontweight="bold", va="baseline")
    unit_word = TITLES[what]
    sub = (f"{unit_word.capitalize()} per year" + (" (estimated)" if what != "trials" else "")) if number else f"Share of {unit_word}, by period"
    fig.text(M, 0.885 if wide else 0.918, sub, fontsize=15 if wide else 12, color=MUTED, va="baseline")
    allv = [x for d in data.values() for x in d[1]] + [b[1] for d in data.values() if d[2] for b in d[2]]
    top = nice_top(max(allv) * 1.08) if not number else max(allv) * 1.12
    ticks = [round(t, 2) for t in np.arange(0, top + 1e-9, 0.05 if top <= 0.3 else 0.1)] if not number else nice_ticks(top)
    W = fig.get_figwidth() * 72
    ylab = (4 if not number else len(f"{max(ticks):,.0f}") + 0.5) * (fs - 1.5) * 0.6 + 8
    x0f = M + ylab / W
    ax = fig.add_axes([x0f, 0.2 if not wide else 0.17, (0.66 if wide else 0.56) - ylab / W + M, 0.66 if not wide else 0.64])
    xmin = min(d[0][0][0] for d in data.values()); xmax = max(d[0][-1][1] for d in data.values())
    ax.set_xlim(xmin, xmax); ax.set_ylim(0, top)
    for t in ticks:
        ax.axhline(t, color="#ffffff1f", lw=1, zorder=0)
        ax.annotate(f"{t * 100:.0f}%" if not number else f"{t:,.0f}", (M, t), xycoords=("figure fraction", "data"),
                    fontsize=fs - 1.5, color=MUTED, va="center", annotation_clip=False)
    pos = ax.get_position(); ax_h = pos.height * fig.get_figheight() * 72
    unit = top / ax_h
    ends = []
    for d, col in DIS:
        e, v, band, tot = data[d]
        x = np.linspace(e[0][0], e[-1][1], 900)
        tr = 0.6 if e[0][1] - e[0][0] >= 5 else 0.25
        if band:
            ax.fill_between(x, smooth_steps(x, e, [b[0] for b in band], tr), smooth_steps(x, e, [b[1] for b in band], tr),
                            color=col, alpha=0.16, lw=0, zorder=1)
        ax.plot(x, smooth_steps(x, e, v, tr), color=col, lw=3.2, solid_capstyle="round", zorder=3)
        if d == "ME/CFS":   # first value and the peak, small, in the line's colour
            k = int(np.argmax(v))
            for i, ha in ((0, "left"),) + (((k, "center"),) if k else ()):
                yt = (band[i][1] if band else v[i]) + 5 * unit
                xt = e[0][0] if i == 0 else (e[i][0] + e[i][1]) / 2
                ax.text(xt, yt, f"{v[i] * 100:.0f}%" if not number else f"{v[i]:.0f}", color=col, fontsize=fs - 1.5,
                        fontweight="semibold", ha=ha, va="bottom", zorder=4)
        if number:
            lab = f"{d}\n{v[-1]:,.0f} of {tot[-1]:,.0f}\n{unit_word} a year"
        else:
            lab = f"{d}\n{v[-1] * 100:.0f}%"
        ends.append((v[-1], lab, col, e[-1][1]))
    hs = [(l.count("\n") + 1) * fs * 1.2 * unit for _, l, _, _ in ends]
    ys = spread([y for y, _, _, _ in ends], hs, 0, top, 4 * unit)
    dx = (xmax - xmin) / (pos.width * W)
    for (yv, lab, col, xe), y in zip(ends, ys):
        ax.text(xmax + 8 * dx, y, lab, color=col, fontsize=fs - (0.5 if not number else 1), fontweight="semibold",
                va="center", ha="left", linespacing=1.1, zorder=4)
    step = 10 if (xmax - xmin) > 25 else 5
    for xt in range(int(np.ceil(xmin / step) * step), int(xmax) + 1, step):
        ax.text(xt, -6 * unit, str(xt), ha="center", va="top", fontsize=fs - 1, color=INK)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_facecolor("none")
    if what == "trials":
        foot = "All registered trials (ClinicalTrials.gov, ISRCTN).\nLong COVID 2020 shown in 2021; 2026 so far."
    else:
        foot = ("Light band: 95% range. " if what == "papers" else "") + "All keyword papers counted,\nthe rest estimated from a random sample (PubMed" + (
            "; citations: NIH iCite)." if what == "citations" else ").")
    if wide:
        foot = foot.replace("\n", " ")
    fig.text(M, 0.06 if wide else 0.075, foot, fontsize=12 if wide else 10, color=MUTED, va="baseline", linespacing=1.35)
    add_credit(fig, version)
    save(fig, os.path.join(HERE, "wide" if wide else "", name))
    plt.close(fig)


if __name__ == "__main__":
    for what in ("trials", "papers", "citations"):
        for number in (False, True):
            for d, _ in DIS:
                e, v, b, t = series(what, d, number)
                print(what, "number" if number else "share", d, [f"{x * 100:.0f}%" if not number else f"{x:.1f}" for x in v])
            for wide in (False, True):
                chart(what, number, f"lines_{what}{'_n' if number else ''}.png", "v1", wide)
