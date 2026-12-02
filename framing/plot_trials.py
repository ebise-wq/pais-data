"""Chart: frame of registered ME/CFS and long COVID trials over time (ClinicalTrials.gov and ISRCTN).

Run after merge_trial_labels.py, from the repo root: python3 -I framing/plot_trials.py
Writes framing/trials.png and framing/trials_rct.png (randomised trials only), each with a solid copy in
framing/solid/ and landscape copies in framing/wide/. Stacked columns, time on the x axis; one panel per disease.
"""
import collections, csv, glob, os, sys
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from plot_frames import FRAMES, MAPS, INK, MUTED, M, save, columns, panels
from chart_credit import add_credit

HERE = os.path.dirname(os.path.abspath(__file__))
trials = [r for r in csv.DictReader(open(sorted(glob.glob(os.path.join(HERE, "trials_frames_*.csv")))[-1])) if not r["excluded"]]
BINS = {"ME/CFS": [("1995–\n2004", 1995, 2004), ("2005–\n2009", 2005, 2009), ("2010–\n2014", 2010, 2014),
                   ("2015–\n2019", 2015, 2019), ("2020–\n2024", 2020, 2024), ("2025–\n2026", 2025, 2026)],
        "Long COVID": [("2020–\n2021", 2020, 2021), ("2022", 2022, 2022), ("2023", 2023, 2023), ("2024", 2024, 2024),
                       ("2025", 2025, 2025), ("2026", 2026, 2026)]}


def counts(disease, rct_only):
    out = []
    for lab, y0, y1 in BINS[disease]:
        rows = [r for r in trials if r["disease"] == disease and y0 <= int(r["start_year"]) <= y1
                and (not rct_only or r["design"] == "randomised")]
        c = collections.Counter(MAPS["frame"].get(r["frame"], r["frame"]) for r in rows)
        out.append((lab, [c[k] / max(len(rows), 1) for k, _, _ in FRAMES], len(rows)))
    return out


def panel(ax, disease, rct_only, fs, tfs, names):
    cols = counts(disease, rct_only)
    columns(ax, [c[0] for c in cols], [c[1] for c in cols], [c[2] for c in cols], FRAMES, fs, disease, names=names, tfs=tfs)


def chart(name, version, wide=False, rct_only=False):
    sub = "Randomised ME/CFS and long COVID trials, % by start year" if rct_only else "ME/CFS and long COVID trials, % by start year"
    if wide:   # desktop topic pages
        fig = plt.figure(figsize=(14, 7.8)); fs, tfs = 15, 19
        fig.text(M, 0.93, "Registered trials: which frame?", fontsize=26, fontweight="bold", va="baseline")
        fig.text(M, 0.88, sub, fontsize=15, color=MUTED, va="baseline")
        a1, a2 = panels(fig, True, 6, 6, 0.75, 0.26, 0.13)
        foot = dict(y=0.06, fontsize=12, s="Interventional trials on ClinicalTrials.gov and ISRCTN, by start year. 2026 so far. "
                    "Labels: Claude Haiku, checked by Claude Opus.")
    else:      # phones: about phone width, points about pixels
        fig = plt.figure(figsize=(5.2, 10.6)); fs, tfs = 12.5, 16
        fig.text(M, 0.963, "Registered trials: which frame?", fontsize=19, fontweight="bold", va="baseline")
        fig.text(M, 0.937, sub if not rct_only else "Randomised trials, % by start year", fontsize=12, color=MUTED, va="baseline")
        a1, a2 = panels(fig, False, 6, 6, 0.875, 0.2, 0.235, gap=0.16)
        foot = dict(y=0.075, fontsize=10, s="ClinicalTrials.gov and ISRCTN, interventional.\n2026 so far. Labels: Claude Haiku and Opus.")
    panel(a1, "ME/CFS", rct_only, fs, tfs, False); panel(a2, "Long COVID", rct_only, fs, tfs, True)
    fig.text(M, foot["y"], foot["s"], fontsize=foot["fontsize"], color=MUTED, va="baseline", linespacing=1.35)
    add_credit(fig, version)
    save(fig, os.path.join(HERE, "wide" if wide else "", name))
    plt.close(fig)


if __name__ == "__main__":
    for rct in (False, True):
        for d in ("ME/CFS", "Long COVID"):
            print(("randomised " if rct else "") + d, [(lab.replace("\n", ""), n, f"{sh[0] * 100:.0f}% psych") for lab, sh, n in counts(d, rct)])
        for wide in (False, True):
            chart("trials_rct.png" if rct else "trials.png", "v4", wide, rct)
