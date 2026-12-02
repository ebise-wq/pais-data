"""Chart: frame of registered ME/CFS and long COVID trials over time (ClinicalTrials.gov and ISRCTN).

Run after merge_trial_labels.py, from the repo root: python3 -I framing/plot_trials.py
Writes framing/trials.png and framing/trials_rct.png (randomised trials only), each with a solid copy in
framing/solid/ and landscape copies in framing/wide/. Stacked columns, time on the x axis; one panel per disease.
"""
import collections, csv, glob, os, sys
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
from plot_frames import FRAMES, MAPS, INK, MUTED, M, save, area_panel, layout, ylab_width
from chart_credit import add_credit

HERE = os.path.dirname(os.path.abspath(__file__))
trials = [r for r in csv.DictReader(open(sorted(glob.glob(os.path.join(HERE, "trials_frames_*.csv")))[-1])) if not r["excluded"]]
# Periods as (first year, last year). Long COVID's 2020 (16 trials) is drawn with 2021; 2026 is the year so far.
BINS = {"ME/CFS": [(1995, 2004), (2005, 2009), (2010, 2014), (2015, 2019), (2020, 2024), (2025, 2026)],
        "Long COVID": [(2020, 2021), (2022, 2022), (2023, 2023), (2024, 2024), (2025, 2025), (2026, 2026)]}


def counts(disease, rct_only, number=False):
    """Per period: edges, values per category (share, or trials started per year), and number of trials."""
    edges, vals, ns = [], [], []
    for y0, y1 in BINS[disease]:
        rows = [r for r in trials if r["disease"] == disease and y0 <= int(r["start_year"]) <= y1
                and (not rct_only or r["design"] == "randomised")]
        c = collections.Counter(MAPS["frame"].get(r["frame"], r["frame"]) for r in rows)
        x0 = 2021 if (disease, y0) == ("Long COVID", 2020) else y0
        edges.append((x0, y1 + 1))
        div = (y1 + 1 - x0) if number else max(len(rows), 1)
        vals.append([c[k] / div for k, _, _ in FRAMES]); ns.append(len(rows))
    return edges, vals, ns


def chart(name, version, wide=False, rct_only=False, number=False):
    title = "Registered trials: which frame?"
    sub = ("Randomised trials" if rct_only else "Trials") + (" started per year" if number else ", share by start year")
    data = {d: counts(d, rct_only, number) for d in ("ME/CFS", "Long COVID")}
    fmt = (lambda v: f"{v:.0f}" if v >= 1 or v == 0 else f"{v:.1f}") if number else None
    note = "Numbers: % psychosomatic/rehab" if not number else "Numbers: psychosomatic/rehab trials per year"
    if wide:
        fig = plt.figure(figsize=(14, 7.6)); fs, tfs = 15, 19
        fig.text(M, 0.93, title, fontsize=26, fontweight="bold", va="baseline")
        fig.text(M, 0.885, sub, fontsize=15, color=MUTED, va="baseline")
        fig.text(M, 0.85, note, fontsize=15, color=FRAMES[0][2], fontweight="semibold", va="baseline")
    else:
        fig = plt.figure(figsize=(5.2, 10.2)); fs, tfs = 12.5, 16
        fig.text(M, 0.962, title, fontsize=19, fontweight="bold", va="baseline")
        fig.text(M, 0.937, sub, fontsize=12, color=MUTED, va="baseline")
        fig.text(M, 0.915, note, fontsize=12, color=FRAMES[0][2], fontweight="semibold", va="baseline")
    top_val = max(max(sum(v) for v in data[d][1]) for d in data) if number else 1
    yl = ylab_width(fs, number, top_val * 1.1)
    if wide:
        a1, a2 = layout(fig, True, 150, yl, 0.73, 0.22, split=0.55)
        xt1, xt2 = [1995, 2000, 2005, 2010, 2015, 2020, 2025], [2021, 2022, 2023, 2024, 2025, 2026]
    else:
        a1, a2 = layout(fig, False, 118, yl, 0.855, 0.17, gap=0.15)
        xt1, xt2 = [2000, 2010, 2020], [2021, 2023, 2025]
    e, v, _ = data["ME/CFS"]
    area_panel(a1, e, v, FRAMES, fs, "ME/CFS", tfs, xt1, number, None, names=False, fmt=fmt, trans=0.7)
    e, v, _ = data["Long COVID"]
    lx2 = a2.get_position().x0 - yl / (fig.get_figwidth() * 72) if wide else M
    area_panel(a2, e, v, FRAMES, fs, "Long COVID", tfs, xt2, number, None, names=True, fmt=fmt, trans=0.3, left_x=lx2)
    foot = ("All registered trials (ClinicalTrials.gov, ISRCTN).\nLong COVID 2020 shown in 2021; 2026 so far.") if not wide else (
            "Interventional trials on ClinicalTrials.gov and ISRCTN: all registered trials, not a sample. "
            "Long COVID 2020 shown in 2021; 2026 so far.")
    fig.text(M, 0.08 if not wide else 0.075, foot, fontsize=10 if not wide else 12, color=MUTED, va="baseline", linespacing=1.35)
    add_credit(fig, version)
    save(fig, os.path.join(HERE, "wide" if wide else "", name))
    plt.close(fig)


if __name__ == "__main__":
    for rct in (False, True):
        for d in ("ME/CFS", "Long COVID"):
            e, v, n = counts(d, rct)
            print(("randomised " if rct else "") + d, [(f"{a}-{b - 1}", k, f"{x[0] * 100:.0f}%") for (a, b), x, k in zip(e, v, n)])
        for wide in (False, True):
            for number in (False, True):
                chart(("trials_rct" if rct else "trials") + ("_n" if number else "") + ".png", "v7", wide, rct, number)
