"""Chart: frame of treatment research. Sampled treatment papers (by era) and registered trials (by start year).

Run after merge_labels.py and merge_trial_labels.py, from the repo root: python3 -I framing/plot_treatment.py
Writes framing/treatment.png, its solid copy in framing/solid/ and landscape copies in framing/wide/.
Papers are weighted by the size of their 5-year (or 1-year) stratum, so each era shows the share of all papers.
Trials are every registered interventional trial (ClinicalTrials.gov), counted once per disease.
"""
import collections, csv, glob, os, sys
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from plot_frames import FRAMES, INK, MUTED, M, legend, save, DIM
from chart_credit import add_credit

HERE = os.path.dirname(os.path.abspath(__file__))
papers = list(csv.DictReader(open(sorted(glob.glob(os.path.join(HERE, "frames_*.csv")))[-1])))
trials = [r for r in csv.DictReader(open(sorted(glob.glob(os.path.join(HERE, "trials_frames_*.csv")))[-1])) if not r["excluded"]]
ERA = {"1986-1990": "1986–2005", "1991-1995": "1986–2005", "1996-2000": "1986–2005", "2001-2005": "1986–2005",
       "2006-2010": "2006–2015", "2011-2015": "2006–2015", "2016-2020": "2016–2025", "2021-2025": "2016–2025"}


def group(rows, weight):
    c, n = collections.Counter(), len(rows)
    for r in rows:
        c[r["frame"]] += weight(r)
    t = sum(c.values()) or 1
    return [c[k] / t for k, _, _ in FRAMES], n


TRIAL_ERAS = {"ME/CFS": [("1990–2009", 1990, 2009), ("2010–2019", 2010, 2019), ("2020–2026", 2020, 2026)],
              "Long COVID": [("2020–2022", 2020, 2022), ("2023–2024", 2023, 2024), ("2025–2026", 2025, 2026)]}


def groups(rct_only=False):
    """Rows as (disease, kind, label, shares, n): per disease, papers by era, then registered trials by start year."""
    out = []
    tp = [r for r in papers if r["study_type"] == "treatment" and (not rct_only or r["design"] == "rct")]
    tt = [r for r in trials if not rct_only or r["design"] == "randomised"]
    w = lambda r: int(r["stratum_papers"]) / 100
    for era in ("1986–2005", "2006–2015", "2016–2025"):
        out.append(("ME/CFS", "Papers", era, *group([r for r in tp if r["disease"] == "ME/CFS" and ERA[r["stratum"]] == era], w)))
    for lab, y0, y1 in TRIAL_ERAS["ME/CFS"]:
        out.append(("ME/CFS", "Trials", lab, *group([r for r in tt if r["disease"] == "ME/CFS" and y0 <= int(r["start_year"]) <= y1], lambda r: 1)))
    out.append(("Long COVID", "Papers", "2020–2025", *group([r for r in tp if r["disease"] == "Long COVID"], w)))
    for lab, y0, y1 in TRIAL_ERAS["Long COVID"]:
        out.append(("Long COVID", "Trials", lab, *group([r for r in tt if r["disease"] == "Long COVID" and y0 <= int(r["start_year"]) <= y1], lambda r: 1)))
    return out


def chart(name, version, wide=False, rct_only=False):
    G = groups(rct_only)
    fig = plt.figure(figsize=(12, 8.4) if wide else (7.5, 11))
    top = 0.935 if wide else 0.96
    fig.text(M, top, "Treatment research: which frame?", fontsize=22 if wide else 21, fontweight="bold", va="baseline")
    sub = "Randomised trials only, % per group" if rct_only else "Treatment papers and registered trials, % per group"
    fig.text(M, top - (0.04 if wide else 0.027), sub, fontsize=13 if wide else 12.5, color=MUTED, va="baseline")
    legend(fig, FRAMES, top - (0.085 if wide else 0.062), 0.05 if wide else 0.027)
    x0, x1 = (0.25, 0.86) if wide else (0.33, 0.85)
    ax = fig.add_axes([x0, 0.1, x1 - x0, 0.69 if wide else 0.76])
    ys, y, last = [], 0, (None, None)
    for g in G:
        if g[0] != last[0]:
            if last[0]:
                y -= 0.35
                ax.annotate("", (M, y), xytext=(0.95, y), xycoords=("figure fraction", "data"), textcoords=("figure fraction", "data"),
                            arrowprops=dict(arrowstyle="-", color=MUTED, lw=1, alpha=0.5), annotation_clip=False)
                y -= 0.65
            ax.annotate(g[0], (M, y), xycoords=("figure fraction", "data"), ha="left", va="center", fontsize=17,
                        fontweight="bold", color=INK, annotation_clip=False)
            y -= 1.05
        elif g[1] != last[1]:
            y -= 0.3
        last = (g[0], g[1])
        ys.append(y); y -= 1
    for yi, (_, kind, lab, sh, n) in zip(ys, G):
        left = 0
        for (k, _, col), v in zip(FRAMES, sh):
            if v:
                ax.barh(yi, v, left=left, height=0.72, color=col, edgecolor="#0e2a22", linewidth=1.2)
                if v >= 0.08 or (v >= 0.05 and k == "psychosomatic"):
                    ax.text(left + v / 2, yi, f"{v * 100:.0f}%", ha="center", va="center", fontsize=11.5 if v >= 0.08 else 9.5,
                            color=INK if col == DIM else "#0e2a22", fontweight="bold")
            left += v
        ax.text(-0.02, yi, f"{kind} {lab}", transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=12.5, color=INK)
        ax.text(1.02, yi, f"n={n}", transform=ax.get_yaxis_transform(), ha="left", va="center", fontsize=11.5, color=MUTED)
    ax.set_ylim(y + 0.5, 0.45); ax.set_xlim(0, 1); ax.axis("off")
    fig.text(M, 0.05, "Papers: 100 random PubMed papers per period, treatment studies only. Trials: ClinicalTrials.gov and ISRCTN, interventional."
             if wide else "Papers: random PubMed sample, treatment studies only.\nTrials: ClinicalTrials.gov and ISRCTN, interventional. Labels: Claude Haiku and Opus.",
             fontsize=10 if wide else 9.5, color=MUTED, va="baseline", linespacing=1.4)
    add_credit(fig, version)
    save(fig, os.path.join(HERE, "wide" if wide else "", name))
    plt.close(fig)


if __name__ == "__main__":
    for rct in (False, True):
        print("\nRandomised only" if rct else "\nAll treatment studies")
        for g in groups(rct):
            print(f"{g[0]:10s} {g[1]:6s} {g[2]:10s} n={g[4]:3d} " + " ".join(f"{lab[:6]} {v * 100:4.0f}" for (_, lab, _), v in zip(FRAMES, g[3])))
        for wide in (False, True):
            chart("treatment_rct.png" if rct else "treatment.png", "v2", wide, rct)
