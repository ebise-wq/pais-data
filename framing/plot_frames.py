"""Shared style and helpers for the framing charts, and the random-sample shares (frame and study type).

Run after merge_labels.py, from the repo root: python3 -I framing/plot_frames.py
Prints the shares per stratum from the random sample (frame and study type), the weighted totals per disease and
the 95% ranges; the README tables come from it. The charts are drawn by plot_lines.py (chart A: psychosomatic/rehab
share or number, ME/CFS and long COVID as lines) and plot_stack.py (chart B: all frames stacked, one disease).
Study types are in the README only (2026-12-03: the charts show frames).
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






def period_edges(disease):
    out = []
    for s in [s for s in STRATA if s[0] == disease]:
        a, _, b = s[1].partition("-")
        if s == ("Long COVID", "2020-2021"):   # 56 of its 618 papers are from 2020: drawn as 2021
            a = b = "2021"
        out.append((int(a), int(b or a) + 1))
    return out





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
