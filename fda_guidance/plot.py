"""Charts for the FDA guidance study: around_guidance.png (with a landscape copy in wide/) and by_disease.png (off the page's
main part since the dot panel in endpoints_interactive.html), each with a solid/ copy on the page's glow.
    python3 -I fda_guidance/plot.py        after analyse.py and checks.py
"""
import csv, json, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from chart_credit import add_credit
from matplotlib.lines import Line2D
INK, MUTED, GRID, BG = "#e9efe9", "#a7bdb2", "#ffffff1f", "#0e2a22"
PEACH, BLUE = "#f2b880", "#7fb2f0"   # mint next to peach is too close for colour-blind readers
SRC, VER = "Data: ClinicalTrials.gov, FDA, Federal Register", "v1"
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "text.color": INK})


def glow(fig):      # as funding_over_time/analyse.py
    w, h = fig.get_size_inches(); ny = 400; nx = max(2, int(ny * w / h))
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny))
    d = np.clip(np.hypot((u - 0.1) / 1.2, v / 0.8), 0, 1)
    cols = np.array([matplotlib.colors.to_rgb(c) for c in ("#1f4d3e", "#12342a", "#0e2a22", "#0b231c")])
    ax = fig.add_axes([0, 0, 1, 1], zorder=-100); ax.set_axis_off()
    ax.imshow(np.stack([np.interp(d, [0, 0.38, 0.62, 1], cols[:, k]) for k in range(3)], -1), extent=[0, 1, 0, 1], aspect="auto", origin="upper")


def save(fig, name):      # name may start with wide/; the solid copy goes to solid/ beside it
    d, f = os.path.split(os.path.join(HERE, name)); os.makedirs(os.path.join(d, "solid"), exist_ok=True)
    fig.savefig(os.path.join(d, f), dpi=300 if d == HERE else 200, transparent=True); glow(fig)
    fig.savefig(os.path.join(d, "solid", f), dpi=300 if d == HERE else 200, facecolor=BG); plt.close(fig)


def frame(ax):
    for s in ax.spines.values(): s.set_visible(False)
    ax.tick_params(length=0, colors=MUTED, labelsize=11.5); ax.patch.set_alpha(0)


SHAPES = {   # tall: phone; wide: desktop topic page. sizes in points and figure fractions
    "tall": dict(size=(5.2, 5.0), title=(.93, 16.5), sub=(.875, .833, 12), ax=[.13, .2, .83, .575], fs=12, foot=(.125, .055, 9.5), lw=2.4, ms=7.5),
    "wide": dict(size=(14, 7.2), title=(.93, 26), sub=(.88, None, 15.5), ax=[.075, .2, .895, .62], fs=15.5, foot=(.115, .05, 12), lw=3.2, ms=11)}


def around(shape):
    S = SHAPES[shape]; M = .04 if shape == "tall" else .02; fs = S["fs"]
    r = json.load(open(os.path.join(HERE, "checks.json")))["all"]; ks = range(-5, 6)
    y, lo, hi = (np.array([r[f"y{k:+d}"][c] for k in ks]) for c in ("ratio", "placebo_lo", "placebo_hi"))
    x = np.array([k + .5 for k in ks]); fig = plt.figure(figsize=S["size"]); ax = fig.add_axes(S["ax"]); frame(ax)
    fig.text(M, S["title"][0], "Company trials around FDA guidance", fontsize=S["title"][1], fontweight="bold")
    t = [f"{r['n']} diseases, compared with similar diseases", "without guidance (1× = same change)"]
    if S["sub"][1] is None: fig.text(M, S["sub"][0], " ".join(t), fontsize=S["sub"][2], color=MUTED)
    else:
        for h, l in zip(S["sub"], t): fig.text(M, h, l, fontsize=S["sub"][2], color=MUTED)
    ax.fill_between(x, lo, hi, color=MUTED, alpha=.2, lw=0); ax.axhline(1, color=INK, alpha=.45, lw=1)
    ax.plot([0, 0], [.71, 1.6], color=INK, lw=1.2, ls=(0, (4, 3))); ax.plot(x, y, color=PEACH, lw=S["lw"], marker="o", ms=S["ms"], mec=BG, mew=1.2)
    ax.set_yscale("log"); ax.set_ylim(.6, 1.65); ax.minorticks_off(); ax.set_yticks([.67, .8, 1, 1.25, 1.5], [""] * 5)
    for v, l in zip([.67, .8, 1, 1.25, 1.5], ["0.67×", "0.8×", "1×", "1.25×", "1.5×"]):      # numbers start in line with the title
        ax.annotate(l, (M, v), xycoords=("figure fraction", "data"), fontsize=fs - .5, color=MUTED, va="center", annotation_clip=False)
    ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True); ax.set_xlim(-5, 6); n = 2 if shape == "tall" else 1
    ax.set_xticks(x[n - 1::n], [f"{k:+d}".replace("-", "−") if k else "0" for k in ks][n - 1::n]); ax.tick_params(axis="x", labelsize=fs - .5)
    ax.text(.12, 1.57, "Guidance\npublished", fontsize=fs, va="top"); ax.text(-4.9, .622, "Shaded: what chance alone gives (95%)", fontsize=fs - .5, color=MUTED)
    fig.text(S["ax"][0] + S["ax"][2] / 2, S["foot"][0], "Year relative to the guidance", fontsize=fs, color=MUTED, ha="center")
    fig.text(M, S["foot"][1], SRC, fontsize=S["foot"][2], color=MUTED); add_credit(fig, "v2")
    save(fig, "around_guidance.png" if shape == "tall" else "wide/around_guidance.png")


def by_disease():
    R = sorted(csv.DictReader(open(os.path.join(HERE, "per_disease.csv"))), key=lambda r: float(r["ratio"])); n = len(R)
    short = {"Hospital-acquired and ventilator-associated pneumonia": "Hospital-acquired pneumonia", "Low sexual interest or arousal in women": "Low sexual interest, women",
             "Muscle-invasive bladder cancer, adjuvant": "Bladder cancer, adjuvant", "Non-muscle-invasive bladder cancer": "Bladder cancer, non-invasive",
             "Chronic rhinosinusitis with nasal polyps": "Nasal polyps", "RSV infection (antivirals, antibodies)": "RSV infection", "Complicated intra-abdominal infection": "Intra-abdominal infection",
             "Community-acquired bacterial pneumonia": "Community-acquired pneumonia", "Complicated urinary tract infection": "Complicated urinary infection", "Interstitial cystitis / bladder pain": "Interstitial cystitis",
             "Clostridioides difficile infection": "C. difficile infection", "Cytomegalovirus in transplantation": "Cytomegalovirus", "Neovascular macular degeneration": "Macular degeneration, wet",
             "Breast cancer (neoadjuvant pCR)": "Breast cancer", "Amyotrophic lateral sclerosis": "ALS", "Upper facial lines (botulinum toxin)": "Facial lines (botulinum)", "Delayed graft function (kidney)": "Delayed kidney graft function",
             "Bowel cleansing for colonoscopy": "Bowel cleansing", "Diabetes (efficacy endpoints)": "Type 2 diabetes", "Acute bacterial skin infections": "Bacterial skin infections"}
    def sty(r):         # colour, face, marker
        if r["early"] == "1": return PEACH, PEACH, "o"
        if r["specific"] == "1": return BLUE, BLUE, "o"
        return (INK, BG, "o") if r["specific"] == "0" else (MUTED, MUTED, "x")
    H = 2.75 + .215 * n; fig = plt.figure(figsize=(5.2, H)); top = 1.78; ax = fig.add_axes([.475, .85 / H, .485, 1 - (top + .85) / H]); frame(ax)
    fig.text(.04, 1 - .4 / H, "Company trials after FDA guidance", fontsize=16.5, fontweight="bold")
    fig.text(.04, 1 - .66 / H, "Change relative to similar diseases without guidance", fontsize=12, color=MUTED)
    for x, y, (c, f, k), t in [(.052, 0, (PEACH, PEACH, "o"), "Early or lab endpoint accepted"), (.052, 1, (BLUE, BLUE, "o"), "Other endpoint named"),
                               (.052, 2, (INK, BG, "o"), "No endpoint named"), (.60, 2, (MUTED, MUTED, "x"), "Text not available")]:
        Y = 1 - (.92 + .23 * y) / H
        fig.add_artist(Line2D([x], [Y], transform=fig.transFigure, marker=k, ms=7, color=c, mfc=f, mew=1.4, ls=""))
        fig.text(x + .03, Y, t, fontsize=11.5, va="center_baseline")
    lim = (.11, 9.5)
    for i, r in enumerate(R):
        lo, m, hi = (min(max(float(r[k]), lim[0]), lim[1]) for k in ("lo", "ratio", "hi")); (c, f, k) = sty(r)
        ax.plot([lo, hi], [i, i], color=c, lw=1.6, alpha=.5, solid_capstyle="round")
        if float(r["ratio"]) >= lim[0]: ax.plot(m, i, k, ms=6.5, mec=c, mfc=f, mew=1.4)
        else: ax.plot(lim[0] * 1.06, i, "<", ms=6.5, mec=c, mfc=f, mew=1.4)
        fig.text(.04, (.85 + (H - top - .85) * (i + .8) / (n + .6)) / H, short.get(r["name"], r["name"]), fontsize=10.8, va="center")
    ax.axvline(1, color=INK, lw=1.1, alpha=.7); ax.set_xscale("log"); ax.set_xlim(*lim); ax.set_ylim(-.8, n - .2); ax.set_yticks([])
    ax.set_xticks([.25, .5, 1, 2, 4], ["¼×", "½×", "1×", "2×", "4×"]); ax.minorticks_off(); ax.grid(axis="x", color=GRID, lw=.8); ax.set_axisbelow(True)
    ax.tick_params(labeltop=True, labelbottom=True, labelsize=11.5)
    fig.text(.04, .3 / H, SRC, fontsize=9.5, color=MUTED); add_credit(fig, VER); save(fig, "by_disease.png")


if __name__ == "__main__":
    around("tall"); around("wide"); by_disease()
