"""Chart: NIH funding vs US disease burden, one dot per disease. Run after analyse.py.

Run from the repo root: python3 -I nih_funding/plot.py
Writes nih_funding/funding_vs_dalys_us.png (portrait, phones) and wide/funding_vs_dalys_us.png (landscape, desktop),
each transparent for the page and again on the page's green glow in solid/ for sharing. Style as sex/plot_sex.py.
"""
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, NullLocator
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from chart_credit import add_credit

HERE = os.path.dirname(os.path.abspath(__file__))
VERSION = "v1"
BG, INK, MUTED, GRID = "#0e2a22", "#e9efe9", "#a7bdb2", "#ffffff1f"
MINT, PEACH, VIOLET = "#9fd8b5", "#f2b880", "#b48cf0"
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 13, "text.color": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelsize": 13, "ytick.labelsize": 13})
M = 0.055
FOOT1 = "Funding: NIH (RCDC), mean of FY2023–2025. Burden: GBD 2023, US."
FOOT2 = "ME/CFS and long COVID burden: ME/CFS model (CCC)."

R = list(csv.DictReader(open(os.path.join(HERE, "funding_vs_burden_us_fy2023-2025.csv"))))
for r in R:
    for k in ("nih_funding_musd_per_year", "us_dalys", "shortfall"):
        r[k] = float(r[k])
_c = [r for r in R if r["kind"] == "c"]   # the trend, as in analyse.py
_b, _a = np.polyfit(np.log10([r["us_dalys"] for r in _c]), np.log10([r["nih_funding_musd_per_year"] for r in _c]), 1)
FIT = {"a": _a, "b": _b}
row = {r["disease"]: r for r in R}
# a few named dots: far below or above the trend, or well known. (dx, dy) in points; ha
LABELS = {"Neck pain": (0, -10, "center"), "Migraine": (0, -10, "center"), "Low back pain": (0, -10, "center"),
          "Alzheimer's and other dementias": (7, 0, "left"), "COVID-19": (7, 0, "left"), "Tuberculosis": (7, 0, "left")}
SHORT = {"Alzheimer's and other dementias": "Alzheimer's", "Low back pain": "Back pain"}
BOX = dict(boxstyle="round,pad=0.12", facecolor=BG, edgecolor="none", alpha=0.7)   # keeps labels legible over dots
XT = [1e3, 1e4, 1e5, 1e6, 1e7]
XL = ["1k", "10k", "100k", "1M", "10M"]
YT = [1, 3, 10, 30, 100, 300, 1000, 3000]
YL = ["$1M", "$3M", "$10M", "$30M", "$100M", "$300M", "$1B", "$3B"]


def style(ax):
    ax.set_facecolor("none")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color(MUTED); ax.spines[s].set_linewidth(1.2)
    ax.tick_params(length=6, width=1.2, color=MUTED, pad=5)


def glow(fig):
    """The page's background behind the figure: light from the top left (same as sex/plot_sex.py)."""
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
    bg = glow(fig)
    fig.savefig(solid, dpi=300, facecolor=BG)
    bg.remove()


def align_left(fig, ax, x_left):
    """Move the axes so its y tick labels start at x_left (in line with the title), keeping the right edge."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    left = min(t.get_window_extent(r).x0 for t in ax.get_yticklabels() if t.get_text()) / (fig.get_figwidth() * fig.dpi)
    p = ax.get_position()
    shift = x_left - left
    ax.set_position([p.x0 + shift, p.y0, p.width - shift, p.height])


def panel(ax, fs):
    c = [r for r in R if r["kind"] == "c"]
    ax.scatter([r["us_dalys"] for r in c], [r["nih_funding_musd_per_year"] for r in c], s=40, color=MINT, alpha=0.85,
               lw=0.8, edgecolor=BG, zorder=3)
    h = row["HIV/AIDS"]
    ax.scatter([h["us_dalys"]], [h["nih_funding_musd_per_year"]], s=40, facecolor="none", edgecolor=MINT, lw=1.4, zorder=3)
    ax.annotate("HIV/AIDS*", (h["us_dalys"], h["nih_funding_musd_per_year"]), xytext=(7, 0), textcoords="offset points",
                ha="left", va="center", fontsize=fs - 2, color=MUTED, bbox=BOX, zorder=5)
    xs = np.array([8e2, 2e7])
    ax.plot(xs, 10 ** (FIT["a"] + FIT["b"] * np.log10(xs)), color=INK, lw=2, zorder=4, solid_capstyle="round")
    for lab, (dx, dy, ha) in LABELS.items():
        r = row[lab]
        ax.annotate(SHORT.get(lab, lab), (r["us_dalys"], r["nih_funding_musd_per_year"]), xytext=(dx, dy),
                    textcoords="offset points", ha=ha, va="center" if dy == 0 else "top", fontsize=fs - 2, color=MUTED, bbox=BOX, zorder=5)
    # long COVID: NIH's category alone (filled) and with RECOVER spread evenly (ring), joined by a thin line
    lc, lr = row["Long COVID"], row["Long COVID with RECOVER"]
    ax.plot([lc["us_dalys"]] * 2, [lc["nih_funding_musd_per_year"], lr["nih_funding_musd_per_year"]], color=VIOLET,
            lw=1.2, alpha=0.7, zorder=4)
    ax.scatter([lr["us_dalys"]], [lr["nih_funding_musd_per_year"]], s=48, facecolor="none", edgecolor=VIOLET, lw=1.6, zorder=5)
    ax.scatter([lc["us_dalys"]], [lc["nih_funding_musd_per_year"]], s=48, color=VIOLET, lw=0.8, edgecolor=BG, zorder=5)
    ax.annotate("Long COVID", (lc["us_dalys"], lc["nih_funding_musd_per_year"]), xytext=(-8, 0), textcoords="offset points",
                ha="right", va="center", fontsize=fs, fontweight="bold", color=INK, zorder=6, bbox=BOX)
    ax.annotate("with RECOVER", (lr["us_dalys"], lr["nih_funding_musd_per_year"]), xytext=(-8, 0), textcoords="offset points",
                ha="right", va="center", fontsize=fs - 2, color=MUTED, zorder=6, bbox=BOX)
    # ME/CFS with a drop line up to the trend
    me = row["ME/CFS"]
    x, y, t = me["us_dalys"], me["nih_funding_musd_per_year"], me["nih_funding_musd_per_year"] * me["shortfall"]
    ax.plot([x * 1.12] * 2, [y * 1.15, t / 1.06], color=PEACH, lw=1.6, ls=(0, (3, 2.5)), zorder=4)
    ax.scatter([x], [y], s=56, color=PEACH, lw=0.8, edgecolor=BG, zorder=6)
    ax.annotate("ME/CFS", (x, y), xytext=(9, 0), textcoords="offset points", ha="left", va="center", fontsize=fs,
                fontweight="bold", color=INK, zorder=6)
    ax.annotate(f"{me['shortfall']:.0f}× below the trend", (x, y), xytext=(9, -15), textcoords="offset points",
                ha="left", va="center", fontsize=fs - 1.5, color=PEACH, zorder=6, bbox=BOX)
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(7e2, 2.5e7); ax.set_ylim(1.2, 7000)
    ax.xaxis.set_major_locator(FixedLocator(XT)); ax.set_xticklabels(XL)
    ax.yaxis.set_major_locator(FixedLocator(YT)); ax.set_yticklabels(YL)
    ax.xaxis.set_minor_locator(NullLocator()); ax.yaxis.set_minor_locator(NullLocator())
    ax.grid(True, color=GRID, lw=1, zorder=0)
    style(ax)


def chart(wide=False):
    title = "NIH funding vs disease burden"
    sub = "Each dot is a disease. United States."
    legend = [("● ME/CFS", PEACH), ("● Long COVID", VIOLET), ("● Other diseases", MINT)]
    note = "White line: trend. *HIV/AIDS: whole NIH AIDS budget, not in trend."
    if not wide:
        W, H = 6, 8.2
        fig = plt.figure(figsize=(W, H), facecolor="none")
        fig.text(M, 0.955, title, fontsize=20, fontweight="bold", color=INK, va="baseline")
        fig.text(M, 0.922, sub, fontsize=12.5, color=MUTED, va="baseline")
        for (lab, col), x in zip(legend, (M, M + 0.24, M + 0.53)):
            fig.text(x, 0.889, lab, fontsize=12.5, color=col, va="baseline")
        ax = fig.add_axes([0.2, 0.2, 0.76, 0.635])
        panel(ax, 12)
        fig.text(M, 0.858, "NIH funding a year", fontsize=12.5, color=INK, va="baseline")
        fig.text(0.58, 0.135, "Burden (DALYs a year)", fontsize=12.5, color=INK, ha="center", va="baseline")
        fig.text(M, 0.09, note, fontsize=10, color=MUTED, va="baseline")
        fig.text(M, 0.052, FOOT2, fontsize=9.5, color=MUTED, va="baseline")
        fig.text(M, 0.03, FOOT1, fontsize=9.5, color=MUTED, va="baseline")
        out = os.path.join(HERE, "funding_vs_dalys_us.png")
    else:
        W, H = 10, 6.4
        fig = plt.figure(figsize=(W, H), facecolor="none")
        X, Yt, Yb = (lambda i: i / W), (lambda i: 1 - i / H), (lambda i: i / H)
        fig.text(X(0.33), Yt(0.42), title, fontsize=20, fontweight="bold", color=INK, va="baseline")
        fig.text(X(0.33), Yt(0.76), sub, fontsize=12.5, color=MUTED, va="baseline")
        for (lab, col), xi in zip(legend, (0.33, 1.75, 3.45)):
            fig.text(X(xi), Yt(1.08), lab, fontsize=12.5, color=col, va="baseline")
        fig.text(X(0.33), Yt(1.5), "NIH funding a year", fontsize=12.5, color=INK, va="baseline")
        ax = fig.add_axes([X(1.2), Yb(1.3), X(W - 1.2 - 0.3), (H - 1.65 - 1.3) / H])
        panel(ax, 12)
        fig.text(X(1.2 + (W - 1.5) / 2), Yb(0.76), "Burden (DALYs a year)", fontsize=12.5, color=INK, ha="center", va="baseline")
        fig.text(X(0.33), Yb(0.5), note, fontsize=10, color=MUTED, va="baseline")
        fig.text(X(0.33), Yb(0.31), FOOT2, fontsize=9.5, color=MUTED, va="baseline")
        fig.text(X(0.33), Yb(0.14), FOOT1, fontsize=9.5, color=MUTED, va="baseline")
        out = os.path.join(HERE, "wide", "funding_vs_dalys_us.png")
    align_left(fig, ax, fig.texts[0].get_position()[0])
    add_credit(fig, VERSION)
    save(fig, out)


chart()
chart(wide=True)
