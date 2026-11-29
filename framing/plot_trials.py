"""Chart: frame of registered ME/CFS and long COVID trials over time (ClinicalTrials.gov and ISRCTN).

Run after merge_trial_labels.py, from the repo root: python3 -I framing/plot_trials.py
Writes framing/trials.png and framing/trials_rct.png (randomised trials only), each with a solid copy in
framing/solid/ and landscape copies in framing/wide/. Stacked columns, time on the x axis; one panel per disease.
"""
import collections, csv, glob, os, sys
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from plot_frames import FRAMES, INK, MUTED, M, legend, save, DIM
from chart_credit import add_credit

HERE = os.path.dirname(os.path.abspath(__file__))
trials = [r for r in csv.DictReader(open(sorted(glob.glob(os.path.join(HERE, "trials_frames_*.csv")))[-1])) if not r["excluded"]]
BINS = {"ME/CFS": [("1995–04", 1995, 2004), ("2005–09", 2005, 2009), ("2010–14", 2010, 2014),
                   ("2015–19", 2015, 2019), ("2020–24", 2020, 2024), ("2025–26", 2025, 2026)],
        "Long COVID": [("2020–21", 2020, 2021), ("2022", 2022, 2022), ("2023", 2023, 2023), ("2024", 2024, 2024),
                       ("2025", 2025, 2025), ("2026", 2026, 2026)]}


def columns(disease, rct_only):
    out = []
    for lab, y0, y1 in BINS[disease]:
        rows = [r for r in trials if r["disease"] == disease and y0 <= int(r["start_year"]) <= y1
                and (not rct_only or r["design"] == "randomised")]
        c = collections.Counter(r["frame"] for r in rows)
        out.append((lab, [c[k] / max(len(rows), 1) for k, _, _ in FRAMES], len(rows)))
    return out


def panel(ax, disease, rct_only, fs):
    cols = columns(disease, rct_only)
    for x, (lab, sh, n) in enumerate(cols):
        bottom = 0
        for (k, _, col), v in zip(FRAMES, sh):
            if v:
                ax.bar(x, v, bottom=bottom, width=0.74, color=col, edgecolor="#0e2a22", linewidth=1.2)
                if v >= 0.08 or (v >= 0.05 and k == "psychosomatic"):
                    ax.text(x, bottom + v / 2, f"{v * 100:.0f}%", ha="center", va="center", fontsize=fs if v >= 0.08 else fs - 1.5,
                            color=INK if col == DIM else "#0e2a22", fontweight="bold")
            bottom += v
        ax.text(x, -0.03, lab, ha="center", va="top", fontsize=fs + 0.5, color=INK, linespacing=1.15)
        ax.text(x, -0.095, f"n={n}", ha="center", va="top", fontsize=fs - 0.5, color=MUTED)
    ax.set_xlim(-0.5, len(cols) - 0.5); ax.set_ylim(0, 1); ax.axis("off")
    ax.set_title(disease, loc="left", fontsize=17, fontweight="bold", color=INK, pad=10, x=0)


def chart(name, version, wide=False, rct_only=False):
    fig = plt.figure(figsize=(13, 7.4) if wide else (7.5, 11.2))
    top = 0.935 if wide else 0.96
    fig.text(M, top, "Registered trials: which frame?", fontsize=22 if wide else 21, fontweight="bold", va="baseline")
    sub = "Randomised ME/CFS and long COVID trials, % by start year" if rct_only else "ME/CFS and long COVID trials, % by start year"
    fig.text(M, top - (0.045 if wide else 0.027), sub, fontsize=13 if wide else 12.5, color=MUTED, va="baseline")
    legend(fig, FRAMES, top - (0.095 if wide else 0.062), 0.05 if wide else 0.027)
    if wide:
        a1 = fig.add_axes([M, 0.25, 0.42, 0.5]); a2 = fig.add_axes([M + 0.47, 0.25, 0.42, 0.5]); fs = 12
    else:
        a1 = fig.add_axes([M, 0.58, 1 - 2 * M, 0.25]); a2 = fig.add_axes([M, 0.19, 1 - 2 * M, 0.25]); fs = 11.5
    panel(a1, "ME/CFS", rct_only, fs); panel(a2, "Long COVID", rct_only, fs)
    fig.text(M, 0.06 if wide else 0.06, "Interventional trials on ClinicalTrials.gov and ISRCTN, by start year. 2026 so far. "
             "Labels: Claude Haiku, checked by Claude Opus." if wide else
             "Interventional trials on ClinicalTrials.gov and ISRCTN.\n2026 so far. Labels: Claude Haiku, checked by Claude Opus.",
             fontsize=10 if wide else 9.5, color=MUTED, va="baseline", linespacing=1.4)
    add_credit(fig, version)
    save(fig, os.path.join(HERE, "wide" if wide else "", name))
    plt.close(fig)


if __name__ == "__main__":
    for rct in (False, True):
        for d in ("ME/CFS", "Long COVID"):
            print(("randomised " if rct else "") + d, [(lab.replace("\n", ""), n, f"{sh[0] * 100:.0f}% psych") for lab, sh, n in columns(d, rct)])
        for wide in (False, True):
            chart("trials_rct.png" if rct else "trials.png", "v1", wide, rct)
