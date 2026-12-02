"""Charts: frame and study type of ME/CFS and long COVID papers, by period. Run after merge_labels.py.

Run from the repo root: python3 -I framing/plot_frames.py
Writes framing/frames.png (frame) and framing/study_types.png (study type), each also weighted by citations
(frames_cited.png, study_types_cited.png); the page switches between the four. Each is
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
FRAMES = [("psychosomatic", "Psychosomatic/rehab", RED), ("mixed", "Mixed", VIOLET), ("neutral", "Neutral or unclear", GREY),
          ("biomedical", "Biomedical", MINT)]
TYPES = [("epidemiological", "Epidemiological", BLUE), ("biological", "Biological", MINT), ("treatment", "Treatment", VIOLET),
         ("clinical", "Clinical", "#d6e6dc"), ("psychological", "Psychological", PEACH),
         ("review_opinion", "Review, opinion", GREY), ("other", "Other", DIM)]
MAPS = {"frame": {"unclear": "neutral"}, "study_type": {"qualitative": "other"}}
FOOT = "PubMed, 100 random papers per period.\nLabels: Claude Haiku, checked by Claude Opus."
FOOT_CITED = "PubMed, 100 random papers per period. Citations:\nNIH iCite, Nov 2026. Labels: Claude Haiku and Opus."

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


def short(label):
    """1986-1990 -> '1986–' over '1990' (two lines, full years, readable on a phone); single years stay."""
    a, _, b = label.partition("-")
    return f"{a}–\n{b}" if b else a


# Line breaks only between words, never inside one (user's request).
WRAP = {"Psychosomatic/rehab": "Psychosomatic/\nrehab", "Neutral or unclear": "Neutral or\nunclear",
        "Review, opinion": "Review,\nopinion"}


def right_labels(ax, sh, cats, x_last, fs):
    """Category names to the right of the last column, each at its segment's middle, pushed apart where they
    would overlap (with a short leader line). Replaces a legend."""
    fig = ax.figure
    ax_h = ax.get_position().height * fig.get_figheight()
    line = fs * 1.25 / 72 / ax_h
    labs = [WRAP.get(lab, lab) for _, lab, _ in cats]
    h = [(l.count("\n") + 1) * line for l in labs]
    mids, bottom = [], 0
    for v in sh:
        mids.append(bottom + v / 2); bottom += v
    pad = 0.15 * line
    y = []
    for i, m in enumerate(mids):
        y.append(max(m, h[i] / 2) if i == 0 else max(m, y[-1] + (h[i - 1] + h[i]) / 2 + pad))
    if y[-1] + h[-1] / 2 > 1:
        y[-1] = 1 - h[-1] / 2
        for i in range(len(y) - 2, -1, -1):
            y[i] = min(y[i], y[i + 1] - (h[i] + h[i + 1]) / 2 - pad)
    for (k, _, col), lab, yi, m in zip(cats, labs, y, mids):
        tc = "#8aa69a" if col == DIM else col
        if abs(yi - m) > 0.01:
            ax.plot([x_last + 0.42, x_last + 0.5], [m, yi], color=tc, lw=1, alpha=0.8, clip_on=False, solid_capstyle="round")
        ax.text(x_last + 0.54, yi, lab, ha="left", va="center", fontsize=fs, color=tc, fontweight="semibold", linespacing=1.05)


def columns(ax, labels, data, ns, cats, fs, title, names=True, tfs=17):
    base_fs = fs
    """Stacked 100% columns, time on the x axis; the first category sits at the bottom. With names=True the
    category names stand to the right of the last column (instead of a legend)."""
    fig = ax.figure
    ax_h = ax.get_position().height * fig.get_figheight()
    col_pt = ax.get_position().width * fig.get_figwidth() * 72 / len(labels)
    fs = min(fs, col_pt / 3.25)            # narrow columns (long COVID trials on phones): text a little smaller
    line = fs * 1.3 / 72 / ax_h            # one text line, in axis units
    for x, (lab, sh, n) in enumerate(zip(labels, data, ns)):
        bottom = 0
        for (k, _, col), v in zip(cats, sh):
            if v:
                ax.bar(x, v, bottom=bottom, width=0.82, color=col, edgecolor="#0e2a22", linewidth=1.1)
                if v >= 0.085 or (v >= 0.06 and k == cats[0][0]):
                    ax.text(x, bottom + v / 2, f"{v * 100:.0f}%", ha="center", va="center", fontsize=fs if v >= 0.085 else fs - 1.5,
                            color=INK if col == DIM else "#0e2a22", fontweight="bold")
            bottom += v
        ax.text(x, -0.25 * line, lab, ha="center", va="top", fontsize=fs, color=INK, linespacing=1.05)
        if n is not None:   # all n= on one line, below the tallest year label
            rows = max(l.count("\n") + 1 for l in labels)
            ax.text(x, -0.25 * line - (rows + 0.15) * line, f"n={n}", ha="center", va="top", fontsize=fs - 1.5, color=MUTED)
    ax.set_xlim(-0.5, len(labels) - 0.5); ax.set_ylim(0, 1); ax.axis("off")
    ax.set_title(title, loc="left", fontsize=tfs, fontweight="bold", color=INK, pad=8, x=0)
    if names:
        right_labels(ax, data[-1], cats, len(labels) - 1, base_fs)


def panels(fig, wide, n1, n2, top, bottom, lab_w, gap=0.12):
    """Two panels with equal column widths: side by side (wide) or stacked. Only the second (right or lower)
    panel carries the category names, so lab_w of room is kept to its right."""
    avail = 1 - 2 * M
    if wide:
        mid = 0.04
        cw = (avail - lab_w - mid) / (n1 + n2)
        return (fig.add_axes([M, bottom, cw * n1, top - bottom]),
                fig.add_axes([M + cw * n1 + mid, bottom, cw * n2, top - bottom]))
    cw1, cw2 = avail / n1, min(avail / n1 * 1.15, (avail - lab_w) / n2)   # upper panel full width (no names)
    hh = (top - bottom - gap) / 2
    return (fig.add_axes([M, bottom + hh + gap, cw1 * n1, hh]), fig.add_axes([M, bottom, cw2 * n2, hh]))


def legend(fig, cats, y, dy):
    """Legend items placed one after another by their measured width, wrapping to a new row."""
    r = fig.canvas.get_renderer(); x = M
    for _, lab, col in cats:
        sq = fig.text(x, y, "■", fontsize=15, color=col, va="baseline")
        sw = sq.get_window_extent(r).width / fig.bbox.width + 0.006
        t = fig.text(x + sw, y, lab, fontsize=12.5, color=INK, va="baseline")
        w = sw + t.get_window_extent(r).width / fig.bbox.width
        if x > M and x + w > 1 - M:
            x, y = M, y - dy
            sq.set_position((x, y)); t.set_position((x + sw, y))
        x += w + 0.035


def chart(key, cats, title, sub, name, version, wide=False, cited=False):
    data = shares(key, cats, cited)
    me = [s for s in STRATA if s[0] == "ME/CFS"]
    lc = [s for s in STRATA if s[0] == "Long COVID"]
    if wide:   # desktop topic pages, shown about 830 px wide
        fig = plt.figure(figsize=(14, 7.6)); fs, tfs = 15, 19
        fig.text(M, 0.93, title, fontsize=26, fontweight="bold", va="baseline")
        fig.text(M, 0.88, sub, fontsize=15, color=MUTED, va="baseline")
        a1, a2 = panels(fig, True, len(me), len(lc), 0.76, 0.22, 0.145)
        foot = dict(y=0.06, fontsize=12)
    else:      # phones: drawn at about phone width, so points are about screen pixels
        fig = plt.figure(figsize=(5.2, 10.2)); fs, tfs = 12.5, 16
        fig.text(M, 0.962, title, fontsize=19, fontweight="bold", va="baseline")
        fig.text(M, 0.935, sub, fontsize=12, color=MUTED, va="baseline")
        a1, a2 = panels(fig, False, len(me), len(lc), 0.875, 0.17, 0.31, gap=0.14)
        foot = dict(y=0.07, fontsize=10)
    columns(a1, [short(s[1]) for s in me], [data[s] for s in me], [None] * len(me), cats, fs, "ME/CFS", names=False, tfs=tfs)
    columns(a2, [short(s[1]) for s in lc], [data[s] for s in lc], [None] * len(lc), cats, fs, "Long COVID", tfs=tfs)
    fig.text(M, foot["y"], FOOT_CITED if cited else FOOT, fontsize=foot["fontsize"], color=MUTED, va="baseline", wrap=True)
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


if __name__ == "__main__":
    report()
    for wide in (False, True):
        for cited in (False, True):
            per = "% of citations per period" if cited else "% per period"
            tag = "_cited" if cited else ""
            chart("frame", FRAMES, "Biomedical or psychosomatic?", f"Frame of ME/CFS and long COVID papers, {per}",
                  f"frames{tag}.png", "v7", wide, cited)
            chart("study_type", TYPES, "What kind of paper?", f"Study type of ME/CFS and long COVID papers, {per}",
                  f"study_types{tag}.png", "v7", wide, cited)
