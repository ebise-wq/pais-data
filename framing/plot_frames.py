"""Charts: frame and study type of ME/CFS and long COVID papers, by period. Run after merge_labels.py.

Run from the repo root: python3 -I framing/plot_frames.py
Stacked area charts with smooth steps (time on the x axis), one panel per disease. Writes framing/frames.png
(frame) and framing/study_types.png (study type), each also by citations (_cited) and as numbers per year instead
of shares (_n): eight views the page switches between. The 95% ranges are printed by report() and listed
in the README (a band on the chart did not work, the user found). Each is
transparent for the page, on solid green in framing/solid/, and landscape in framing/wide/ (and wide/solid/).
Also prints the shares per stratum and the weighted totals per disease.
"""
import collections, csv, glob, math, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from chart_credit import add_credit

HERE = os.path.dirname(os.path.abspath(__file__))
BG, INK, MUTED = "#0e2a22", "#e9efe9", "#a7bdb2"
MINT, PEACH, BLUE, VIOLET, GREY, DIM = "#9fd8b5", "#f2b880", "#7fb2f0", "#b48cf0", "#7f968b", "#3f5a50"
RED = "#ef8a80"   # psychosomatic/rehab (user's choice, 2026-12-02)
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 13, "text.color": INK})
M = 0.055
# Order: the two categories that matter most sit at the two ends of each bar.
# Psychosomatic includes every activity, exercise or rehabilitation treatment, hence the name "Psychosomatic/rehab"
# (user's wording, 2026-12-02).
# Neutral and unclear are shown as one category (user's request, 2026-11-29: readers could not tell them apart).
# Mixed is shown with neutral and unclear (user's request, 2026-12-02: a parsimonious chart); the data keep it apart.
FRAMES = [("psychosomatic", "Psychosomatic/rehab", RED), ("neutral", "Neutral, mixed or unclear", GREY),
          ("biomedical", "Biomedical", MINT)]
TYPES = [("epidemiological", "Epidemiological", BLUE), ("biological", "Biological", MINT), ("treatment", "Treatment", VIOLET),
         ("clinical", "Clinical", "#d6e6dc"), ("psychological", "Psychological", PEACH),
         ("review_opinion", "Review, opinion", GREY), ("other", "Other", DIM)]
MAPS = {"frame": {"unclear": "neutral", "mixed": "neutral"}, "study_type": {"qualitative": "other"}}
FOOT = "PubMed: all papers with psychosomatic or rehab keywords, the rest\nestimated from 100 random papers per period (2020 in 2021)."
FOOT_TYPES = "PubMed, 100 random papers per period (2020 in 2021)."
FOOT_CITED = "PubMed, 100 random papers per period (2020 in 2021).\nCitations: NIH iCite, Nov 2026."

rows = list(csv.DictReader(open(sorted(glob.glob(os.path.join(HERE, "frames_*.csv")))[-1])))
STRATA = []
for r in rows:
    if (r["disease"], r["stratum"]) not in STRATA:
        STRATA.append((r["disease"], r["stratum"]))


def shares(key, cats, cited=False):
    """Share of papers (or of their citations) in each category, per stratum."""
    out = {}
    for s in STRATA:
        sub = [r for r in rows if (r["disease"], r["stratum"]) == s]
        c = collections.Counter()
        for r in sub:
            c[MAPS[key].get(r[key], r[key])] += int(r["citations"]) if cited else 1
        tot = sum(c.values()) or 1
        out[s] = [c[k] / tot for k, _, _ in cats]
    return out


def glow(fig):
    """The page's background (light from the top left), drawn behind the figure for the solid copies."""
    w, h = fig.get_size_inches()
    ny = 400; nx = max(2, int(ny * w / h))
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
    d = np.clip(np.hypot((u - 0.1) / 1.2, v / 0.8), 0, 1)
    cols = np.array([matplotlib.colors.to_rgb(c) for c in ("#1f4d3e", "#12342a", "#0e2a22", "#0b231c")])
    img = np.stack([np.interp(d, [0, 0.38, 0.62, 1], cols[:, k]) for k in range(3)], axis=-1)
    ax = fig.add_axes([0, 0, 1, 1], zorder=-100); ax.set_axis_off()
    ax.imshow(img, extent=[0, 1, 0, 1], aspect="auto", origin="upper")
    return ax


def save(fig, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fig.savefig(path, dpi=300, transparent=True)
    solid = os.path.join(os.path.dirname(path), "solid", os.path.basename(path))
    os.makedirs(os.path.dirname(solid), exist_ok=True)
    g = glow(fig)
    fig.savefig(solid, dpi=300, facecolor=BG)
    g.remove()


# Line breaks only between words, never inside one (user's request).
WRAP = {"Psychosomatic/rehab": "Psychosomatic/\nrehab", "Neutral, mixed or unclear": "Neutral, mixed\nor unclear",
        "Review, opinion": "Review,\nopinion"}
DARK = "#0e2a22"


def smooth_steps(x, edges, values, trans):
    """A step curve (one value per period [x0, x1)) with smooth S-shaped changes at the period boundaries,
    like a stepped area chart; straight edges at both ends."""
    v = np.full_like(x, values[0], dtype=float)
    for k in range(1, len(values)):
        t = np.clip((x - edges[k][0]) / trans / 2 + 0.5, 0, 1)
        v += (values[k] - values[k - 1]) * t * t * (3 - 2 * t)
    return v


def nice_ticks(top):
    step = [1, 2, 2.5, 5, 10][0]
    raw = top / 4
    mag = 10 ** math.floor(math.log10(raw)) if raw > 0 else 1
    for m in (1, 2, 2.5, 5, 10):
        if m * mag >= raw:
            step = m * mag; break
    return [i * step for i in range(int(top // step) + 1)]


def right_names(ax, sh, cats, x_end, fs, ymax):
    """Category names to the right of the last period, each at its band's middle, pushed apart where they
    would overlap (with a short leader line). Replaces a legend."""
    fig = ax.figure
    pos = ax.get_position()
    ax_h, ax_w = pos.height * fig.get_figheight() * 72, pos.width * fig.get_figwidth() * 72
    x0, x1 = ax.get_xlim(); dx = (x1 - x0) / ax_w             # data units per point
    line = fs * 1.25 / ax_h * ymax
    labs = [WRAP.get(lab, lab) for _, lab, _ in cats]
    h = [(l.count("\n") + 1) * line for l in labs]
    mids, bottom = [], 0
    for v in sh:
        mids.append(bottom + v / 2); bottom += v
    pad = 0.15 * line
    y = []
    for i, m in enumerate(mids):
        y.append(max(m, h[i] / 2) if i == 0 else max(m, y[-1] + (h[i - 1] + h[i]) / 2 + pad))
    if y[-1] + h[-1] / 2 > max(bottom, ymax * 0.98):
        y[-1] = max(bottom, ymax * 0.98) - h[-1] / 2
        for i in range(len(y) - 2, -1, -1):
            y[i] = min(y[i], y[i + 1] - (h[i] + h[i + 1]) / 2 - pad)
    for (k, _, col), lab, yi, m in zip(cats, labs, y, mids):
        tc = "#8aa69a" if col == DIM else col
        if abs(yi - m) > 0.15 * line:
            ax.plot([x_end + 2 * dx, x_end + 7 * dx], [m, yi], color=tc, lw=1, alpha=0.8, clip_on=False, solid_capstyle="round")
        ax.text(x_end + 9 * dx, yi, lab, ha="left", va="center", fontsize=fs, color=tc, fontweight="semibold", linespacing=1.05)


def area_panel(ax, edges, vals, cats, fs, title, tfs, xticks, number=False, band=None, names=True, fmt=None, trans=0.35,
               left_x=None):
    """Stacked area with smooth steps: vals[k][c] is category c in period k (a share, or a number per year).
    band: (lo, hi) per period for the first category, drawn as a light band (95% range). The first category's
    value is written at each step."""
    fig = ax.figure
    pos = ax.get_position(); ax_h = pos.height * fig.get_figheight() * 72
    lx = M if left_x is None else left_x          # where this panel's title and y numbers start (figure fraction)
    x = np.linspace(edges[0][0], edges[-1][1], 1200)
    totals = [sum(v) for v in vals]
    ymax = 1.0 if not number else max(totals + ([b[1] for b in band] if band else [])) * 1.12
    ax.set_xlim(edges[0][0], edges[-1][1]); ax.set_ylim(0, ymax)
    ticks = [0, 0.25, 0.5, 0.75, 1.0] if not number else nice_ticks(ymax * 0.97)
    for t in ticks:
        ax.axhline(t, color="#ffffff1f", lw=1, zorder=0)
    cum = np.zeros_like(x)
    for c, (k, _, col) in enumerate(cats):
        v = smooth_steps(x, edges, [vv[c] for vv in vals], trans)
        ax.fill_between(x, cum, cum + v, color=col, lw=0, zorder=2)
        ax.plot(x, cum + v, color=DARK, lw=1.2, zorder=3)
        cum = cum + v
    ax.plot([edges[0][0]] * 2, [0, totals[0]], color=DARK, lw=1.2, zorder=3)
    if band:
        lo = smooth_steps(x, edges, [b[0] for b in band], trans); hi = smooth_steps(x, edges, [b[1] for b in band], trans)
        ax.fill_between(x, lo, hi, color="#ffffff", alpha=0.32, lw=0, zorder=4)
        ax.plot(x, lo, color="#ffffff", lw=0.8, alpha=0.7, zorder=4, ls=(0, (2, 2)))
        ax.plot(x, hi, color="#ffffff", lw=0.8, alpha=0.7, zorder=4, ls=(0, (2, 2)))
    unit = ymax / ax_h                                            # data units per point
    ax_w = pos.width * fig.get_figwidth() * 72
    dx = (edges[-1][1] - edges[0][0]) / ax_w
    lfs = fs - 2                                                  # small numbers, inside their own area
    for k, ha in ((0, "left"), (len(vals) - 1, "right")):         # first and last period only
        xk = edges[0][0] + 4 * dx if ha == "left" else edges[-1][1] - 4 * dx
        cum0, last = 0, -1e9                                        # last: centre of the label below
        gap = lfs * 1.35 * unit
        for c, (key, _, col) in enumerate(cats):
            v = vals[k][c]
            txt = fmt(v) if fmt else f"{v * 100:.0f}%"
            if v / unit >= lfs * 1.7:                              # band tall enough: inside, at its middle
                y = max(cum0 + v / 2, last + gap)
            elif c == 0:                                          # thin bottom band: just above it
                y = max(cum0 + v + 0.8 * gap, last + gap)
            else:
                cum0 += v; continue
            ax.text(xk, y, txt, ha=ha, va="center", fontsize=lfs, color=DARK, fontweight="bold", zorder=5)
            last = y; cum0 += v
    # y numbers at the left edge of the figure (user's style), years under the axis
    lab = (lambda t: f"{t * 100:.0f}%") if not number else (lambda t: f"{t:,.0f}")
    for t in ticks:
        ax.annotate(lab(t), (lx, t), xycoords=("figure fraction", "data"), ha="left", va="center", fontsize=fs - 1.5,
                    color=MUTED, annotation_clip=False)
    for xt in xticks:
        ax.text(xt, -6 * unit, str(xt), ha="center", va="top", fontsize=fs - 1, color=INK)
        ax.plot([xt, xt], [0, -3 * unit], color=MUTED, lw=1, clip_on=False)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_facecolor("none")
    import matplotlib.transforms as mt
    ax.text(lx, 1 + 14 * unit / ymax, title, transform=mt.blended_transform_factory(fig.transFigure, ax.transAxes), ha="left", va="bottom",
            fontsize=tfs, fontweight="bold", color=INK)
    if names:
        right_names(ax, vals[-1], cats, edges[-1][1], fs, ymax)


def ylab_width(fs, number, top=None):
    """Room for the y numbers at the left (figure fraction is applied by the caller)."""
    chars = 4 if not number else len(f"{top:,.0f}") + 0.5
    return chars * (fs - 1.5) * 0.6 + 6           # points


def layout(fig, wide, lab_w_pt, yl_pt, top, bottom, gap=0.14, split=0.62):
    """Two panels: ME/CFS and long COVID. Wide: side by side; phone: stacked. Only long COVID carries names."""
    W = fig.get_figwidth() * 72
    left = M + yl_pt / W
    if wide:
        avail = 1 - M - left - lab_w_pt / W - 0.05
        w1 = avail * split
        return (fig.add_axes([left, bottom, w1, top - bottom]),
                fig.add_axes([left + w1 + 0.05 + yl_pt / W, bottom, avail - w1 - yl_pt / W, top - bottom]))
    hh = (top - bottom - gap) / 2
    return (fig.add_axes([left, bottom + hh + gap, 1 - M - left, hh]),
            fig.add_axes([left, bottom, 1 - M - left - lab_w_pt / W, hh]))


def period_edges(disease):
    out = []
    for s in [s for s in STRATA if s[0] == disease]:
        a, _, b = s[1].partition("-")
        if s == ("Long COVID", "2020-2021"):   # 56 of its 618 papers are from 2020: drawn as 2021
            a = b = "2021"
        out.append((int(a), int(b or a) + 1))
    return out


def census_vals(cats, cited, number):
    """Frame estimates from the keyword census (census.py): all keyword papers labelled, the rest estimated from the
    random sample. Neutral, mixed and unclear are summed (MAPS)."""
    fn = sorted(glob.glob(os.path.join(HERE, "census_estimates_*.csv")))
    if not fn:
        return None
    est = list(csv.DictReader(open(fn[-1])))
    out = {}
    for d in ("ME/CFS", "Long COVID"):
        st = [s for s in STRATA if s[0] == d]
        edges = period_edges(d)
        vals = []
        for s, (x0, x1) in zip(st, edges):
            rows_s = [e for e in est if e["disease"] == d and e["stratum"] == s[1]]
            col = "citation_share" if cited else "share"
            sh = collections.Counter()
            for e in rows_s:
                sh[MAPS["frame"].get(e["frame"], e["frame"])] += float(e[col])
            total = float(rows_s[0]["citations_total"] if cited else rows_s[0]["papers"]) / (x1 - x0) if number else 1
            vals.append([sh[k] * total for k, _, _ in cats])
        out[d] = (edges, vals, None)
    return out


def paper_vals(key, cats, cited, number):
    if key == "frame":
        c = census_vals(cats, cited, number)
        if c:
            return c
    """Per disease: edges, values per period, and the 95% range of the first category (None for study type)."""
    rng = np.random.default_rng(2026)
    out = {}
    for d in ("ME/CFS", "Long COVID"):
        st = [s for s in STRATA if s[0] == d]
        edges = period_edges(d)
        sh = shares(key, cats, cited)
        vals, band = [], []
        for s, (x0, x1) in zip(st, edges):
            sub = [r for r in rows if (r["disease"], r["stratum"]) == s]
            n_per_year = int(sub[0]["stratum_papers"]) / (x1 - x0)
            w = np.array([int(r["citations"]) if cited else 1 for r in sub], dtype=float)
            hit = np.array([MAPS[key].get(r[key], r[key]) == cats[0][0] for r in sub])
            scale = (w.sum() / len(sub)) * n_per_year if number else 1    # papers (or citations) per year
            vals.append([v * scale for v in sh[s]])
            if key == "frame":
                if not cited:
                    lo, hi = wilson(int(hit.sum()), len(sub))
                else:   # bootstrap: resample papers, recompute the citation share (or citations per year)
                    idx = rng.integers(0, len(sub), (4000, len(sub)))
                    ws, hs = w[idx], hit[idx]
                    stat = (ws * hs).sum(1) / np.maximum(ws.sum(1), 1) if not number else (ws * hs).sum(1) / len(sub) * n_per_year
                    lo, hi = np.percentile(stat, [2.5, 97.5])
                    if number:
                        band.append((lo, hi)); continue
                band.append((lo * scale, hi * scale))
        out[d] = (edges, vals, band if key == "frame" else None)
    return out


def chart(key, cats, title, sub, name, version, wide=False, cited=False, number=False):
    data = paper_vals(key, cats, cited, number)
    fmt = None if not number else (lambda v: f"{v:,.0f}")
    if wide:
        fig = plt.figure(figsize=(14, 7.6)); fs, tfs = 15, 19
        fig.text(M, 0.93, title, fontsize=26, fontweight="bold", va="baseline")
        fig.text(M, 0.885, sub, fontsize=15, color=MUTED, va="baseline")
    else:
        fig = plt.figure(figsize=(5.2, 10.2)); fs, tfs = 12.5, 16
        fig.text(M, 0.962, title, fontsize=19, fontweight="bold", va="baseline")
        fig.text(M, 0.937, sub, fontsize=12, color=MUTED, va="baseline")
    top_val = max(max(sum(v) for v in data[d][1]) for d in data) if number else 1
    yl = ylab_width(fs, number, top_val * 1.1)
    if wide:
        a1, a2 = layout(fig, True, 150, yl, 0.75, 0.22)
        xt1, xt2 = [1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025], [2021, 2022, 2023, 2024, 2025, 2026]
    else:
        a1, a2 = layout(fig, False, 118, yl, 0.87, 0.17, gap=0.15)
        xt1, xt2 = [1990, 2000, 2010, 2020], [2021, 2023, 2025]
    e, v, b = data["ME/CFS"]
    area_panel(a1, e, v, cats, fs, "ME/CFS", tfs, xt1, number, None, names=False, fmt=fmt, trans=0.9)
    e, v, b = data["Long COVID"]
    lx2 = a2.get_position().x0 - yl / (fig.get_figwidth() * 72) if wide else M
    area_panel(a2, e, v, cats, fs, "Long COVID", tfs, xt2, number, None, names=True, fmt=fmt, trans=0.3, left_x=lx2)
    foot = (FOOT if key == "frame" else FOOT_TYPES) + ("\nCitations: NIH iCite, Dec 2026." if cited else "")
    fig.text(M, 0.08 if not wide else 0.075, foot, fontsize=10 if not wide else 12, color=MUTED, va="baseline", linespacing=1.35)
    add_credit(fig, version)
    save(fig, os.path.join(HERE, "wide" if wide else "", name))
    plt.close(fig)


def wilson(k, n, z=1.96):
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def report():
    for key, cats in (("frame", FRAMES), ("study_type", TYPES)):
        print(f"\n{key}: % per stratum (n=100 each)")
        print(" " * 22 + "".join(f"{lab[:10]:>11s}" for _, lab, _ in cats))
        for s in STRATA:
            print(f"{s[0]:10s} {s[1]:10s} " + "".join(f"{v * 100:11.0f}" for v in shares(key, cats)[s]))
        for dz in ("ME/CFS", "Long COVID"):
            st = [s for s in STRATA if s[0] == dz]
            w = {s: int(next(r["stratum_papers"] for r in rows if (r["disease"], r["stratum"]) == s)) for s in st}
            tot = [sum(shares(key, cats)[s][i] * w[s] for s in st) / sum(w.values()) for i in range(len(cats))]
            print(f"{dz:10s} {'weighted':10s} " + "".join(f"{v * 100:11.1f}" for v in tot))
    for s in STRATA:
        k = sum(1 for r in rows if (r["disease"], r["stratum"]) == s and r["frame"] == "psychosomatic")
        lo, hi = wilson(k, 100)
        print(f"psychosomatic {s[0]:10s} {s[1]:10s} {k:3d}%  (95% CI {lo * 100:.0f}–{hi * 100:.0f})")


SUBS = {  # (frame or study type, citations?, number?) -> subtitle; one line on a phone
    (False, False): "Share of papers, by period", (False, True): "Papers per year (estimated)",
    (True, False): "Share of citations, by period", (True, True): "Citations to papers from each year (est.)"}

if __name__ == "__main__":
    report()
    for wide in (False, True):
        for cited in (False, True):
            for number in (False, True):
                tag = ("_cited" if cited else "") + ("_n" if number else "")
                sub = SUBS[(cited, number)]
                chart("frame", FRAMES, "Biomedical or psychosomatic?", sub, f"frames{tag}.png", "v10", wide, cited, number)
                chart("study_type", TYPES, "What kind of paper?", sub, f"study_types{tag}.png", "v10", wide, cited, number)
