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
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 13, "text.color": INK})
M = 0.055
# Order: the two categories that matter most sit at the two ends of each bar.
FRAMES = [("psychosomatic", "Psychosomatic", PEACH), ("mixed", "Mixed", VIOLET), ("neutral", "Neutral", GREY),
          ("unclear", "Unclear", DIM), ("biomedical", "Biomedical", MINT)]
TYPES = [("epidemiological", "Epidemiological", BLUE), ("biological", "Biological", MINT), ("treatment", "Treatment", VIOLET),
         ("clinical", "Clinical", "#d6e6dc"), ("psychological", "Psychological", PEACH),
         ("review_opinion", "Review, opinion", GREY), ("other", "Other", DIM)]
TYPE_MAP = {"qualitative": "other"}
FOOT = "PubMed title search. 100 random papers per period. Labels: Claude Haiku, checked by Claude Opus."
FOOT_CITED = "PubMed, 100 random papers per period. Citations: NIH iCite, Nov 2026. Labels: Claude Haiku and Opus."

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
            c[TYPE_MAP.get(r[key], r[key])] += int(r["citations"]) if cited else 1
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


def bars(ax, strata, data, cats):
    y = np.arange(len(strata))[::-1]
    for yi, s in zip(y, strata):
        left = 0
        for (k, lab, col), v in zip(cats, data[s]):
            if v:
                ax.barh(yi, v, left=left, height=0.72, color=col, edgecolor="#0e2a22", linewidth=1.2)
                if v >= 0.08 or (v >= 0.05 and k == cats[0][0]):  # always number the first category from 4%
                    ax.text(left + v / 2, yi, f"{v * 100:.0f}%", ha="center", va="center", fontsize=11.5 if v >= 0.08 else 9.5,
                            color="#0e2a22" if col not in (DIM,) else INK, fontweight="bold")
            left += v
    ax.set_yticks(y, [s[1].replace("-", "–") for s in strata], fontsize=13, color=INK)
    ax.set_xlim(0, 1); ax.set_xticks([])
    ax.tick_params(axis="y", length=0, pad=8)
    ax.set_facecolor("none")
    for sp in ax.spines.values():
        sp.set_visible(False)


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
    if wide:
        fig = plt.figure(figsize=(13, 6.6))
        fig.text(M, 0.93, title, fontsize=22, fontweight="bold", va="baseline")
        fig.text(M, 0.885, sub, fontsize=13, color=MUTED, va="baseline")
        legend(fig, cats, 0.835, 0.05)
        a1 = fig.add_axes([M + 0.085, 0.13, 0.36, 0.62]); a2 = fig.add_axes([M + 0.555, 0.13 + 0.62 * 3 / 8, 0.36, 0.62 * 5 / 8])
        for ax, st, lab in ((a1, me, "ME/CFS"), (a2, lc, "Long COVID")):
            bars(ax, st, data, cats)
            ax.set_title(lab, loc="left", fontsize=15, fontweight="bold", color=INK, pad=8, x=-0.2)
        fig.text(M, 0.045, FOOT_CITED if cited else FOOT, fontsize=10, color=MUTED, va="baseline")
    else:
        fig = plt.figure(figsize=(7.5, 10))
        fig.text(M, 0.955, title, fontsize=21, fontweight="bold", va="baseline")
        fig.text(M, 0.925, sub, fontsize=12.5, color=MUTED, va="baseline")
        legend(fig, cats, 0.885, 0.03)
        h = 0.68 / (len(me) + len(lc) + 1.6)
        a1 = fig.add_axes([0.22, 0.12 + h * (len(lc) + 1.6), 0.72, h * len(me)])
        a2 = fig.add_axes([0.22, 0.12, 0.72, h * len(lc)])
        for ax, st, lab in ((a1, me, "ME/CFS"), (a2, lc, "Long COVID")):
            bars(ax, st, data, cats)
            ax.set_title(lab, loc="left", fontsize=15, fontweight="bold", color=INK, pad=8, x=-0.225)
        fig.text(M, 0.06, FOOT_CITED if cited else FOOT, fontsize=9.5, color=MUTED, va="baseline")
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
                  f"frames{tag}.png", "v3", wide, cited)
            chart("study_type", TYPES, "What kind of paper?", f"Study type of ME/CFS and long COVID papers, {per}",
                  f"study_types{tag}.png", "v3", wide, cited)
