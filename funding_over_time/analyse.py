"""ME/CFS and long COVID research funding per year: US (NIH), the Netherlands (ZonMw, PAIS programmes) and the EU.

Run from the repo root, after fetch_eu.py: python3 -I funding_over_time/analyse.py
Writes funding_over_time/funding_by_year_2018-2030.csv and six charts (per resident or total, x both diseases,
ME/CFS or long COVID), each transparent for the page, on solid green in solid/, and landscape in wide/.
Method and choices: funding_over_time/README.md.
"""
import csv
import glob
import os
import sys
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from chart_credit import add_credit

VERSION = "v1"
YEARS = list(range(2018, 2031))
DIS = ("mecfs", "long_covid")

# US dollars per euro, ECB annual averages (data-api.ecb.europa.eu, EXR A.USD.EUR.SP00.A, read 2026-12-03).
# Later years use 2025's rate.
USD_PER_EUR = {2018: 1.18095, 2019: 1.11947, 2020: 1.14220, 2021: 1.18274, 2022: 1.05305, 2023: 1.08127,
               2024: 1.08238, 2025: 1.12998}
# Residents, 2024: US Census (1 July 2024), CBS (1 January 2024), Eurostat EU27 (1 January 2024). One figure for
# all years; the populations changed by less than 4% over 2018-2030.
POP = {"us": 340.1e6, "nl": 17.94e6, "eu": 449.2e6}

# RECOVER, NIH's long COVID programme, is left out of NIH's long COVID category (RCDC footnote 11).
# $1,150M appropriated in December 2020, spread evenly over FY2021-FY2024; $662M announced in December 2024 for
# FY2025-FY2029, spread evenly. See README and ../nih_funding/README.md.
RECOVER = {y: 1150 / 4 for y in range(2021, 2025)} | {y: 662 / 5 for y in range(2025, 2030)}
LAST = {"us": 2025, "nl": 2026, "eu": 2026}   # later years: only money already committed


def nih():
    rows = {r["category_id"]: r for r in csv.DictReader(open(os.path.join(HERE, "..", "nih_funding", "nih_rcdc_2026-11-30.csv")))}
    get = lambda cid, y: float(rows[cid].get(f"fy{y}") or 0)
    out = {}
    for y in YEARS:
        if y <= LAST["us"]:
            out[y] = {"mecfs": get("55", y), "long_covid": get("319", y) + RECOVER.get(y, 0)}
        else:   # NIH sets its budget each year: only RECOVER's plan is known
            out[y] = {"mecfs": None, "long_covid": RECOVER.get(y)}
    return out


def nl():
    """ZonMw PAIS budget per year, € million without ZonMw's 8% overhead. Columns of the source sheet: initial ad hoc,
    long COVID programme, other, PCNN extension, one extra round (all long COVID); ME/CFS programme, Drost
    amendment (ME/CFS)."""
    out = {}
    for r in csv.reader(open(os.path.join(HERE, "nl_pais_budget.csv"), encoding="utf-8")):
        if r and len(r[0]) == 4 and r[0].isascii() and r[0].isdigit() and r[1]:
            v = [float(x) if x else 0.0 for x in r[4:11]]
            out[int(r[0])] = {"long_covid": sum(v[0:5]), "mecfs": v[5] + v[6]}
    return {y: out.get(y, {"mecfs": None, "long_covid": None}) for y in YEARS}


def eu():
    """EU contribution of each counted project, spread evenly over its days, per calendar year (€ million)."""
    path = sorted(glob.glob(os.path.join(HERE, "eu_projects_*.csv")))[-1]
    out = {y: {"mecfs": 0.0, "long_covid": 0.0} for y in YEARS}
    for p in csv.DictReader(open(path)):
        s, e = date.fromisoformat(p["start"]), date.fromisoformat(p["end"])
        days = (e - s).days + 1
        for y in YEARS:
            a, b = max(s, date(y, 1, 1)), min(e, date(y, 12, 31))
            if b >= a:
                part = float(p["eu_contribution_eur"]) / 1e6 * ((b - a).days + 1) / days
                out[y]["mecfs"] += part * float(p["share_mecfs"])
                out[y]["long_covid"] += part * float(p["share_long_covid"])
    return out


def table():
    src = {"us": nih(), "nl": nl(), "eu": eu()}
    rows = []
    for f in ("us", "nl", "eu"):
        for y in YEARS:
            for d in DIS:
                v = src[f][y][d]
                if v is None:
                    continue
                eur = v / USD_PER_EUR[min(y, 2025)] if f == "us" else v
                basis = {"us": ("RECOVER plan only" if y > LAST["us"] else
                                "RCDC" + (" + RECOVER (spread)" if d == "long_covid" and y in RECOVER else "")),
                         "nl": "ZonMw budget" if y <= LAST["nl"] else "ZonMw budget, later year",
                         "eu": "CORDIS grants, spread over project dates"}[f]
                rows.append({"year": y, "funder": f, "disease": d, "amount_m": round(v, 3),
                             "currency": "USD" if f == "us" else "EUR", "eur_m": round(eur, 3),
                             "eur_per_resident": round(eur * 1e6 / POP[f], 4),
                             "committed_only": int(y > LAST[f]), "basis": basis})
    with open(os.path.join(HERE, "funding_by_year_2018-2030.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    return rows


# ---------- charts (Forest glass, as sex/plot_sex.py) ----------
BG, INK, MUTED, GRID = "#0e2a22", "#e9efe9", "#a7bdb2", "#ffffff1f"
COL = {"us": "#7fb2f0", "nl": "#f2b880", "eu": "#9fd8b5"}
NAME = {"us": "US (NIH)", "nl": "Netherlands (ZonMw)", "eu": "EU (Horizon)"}
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "font.size": 13, "text.color": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "xtick.labelsize": 13, "ytick.labelsize": 13})


def glow(fig):
    """The page's background behind the figure: light from the top left (as sex/plot_sex.py)."""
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
    plt.close(fig)


VIEWS = {"both": ("ME/CFS and long COVID research funding", DIS),
         "mecfs": ("ME/CFS research funding", ("mecfs",)),
         "long_covid": ("Long COVID research funding", ("long_covid",))}


def series(rows, f, dis, per):
    k = "eur_per_resident" if per else "eur_m"
    by = {}
    for r in rows:
        if r["funder"] == f and r["disease"] in dis:
            by.setdefault(r["year"], []).append(r[k])
    ys = sorted(y for y in by if len(by[y]) == len(dis) or (f == "us" and y > LAST["us"] and by[y]))
    return ys, [sum(by[y]) for y in ys]


def chart(rows, per, view, wide=False):
    title, dis = VIEWS[view]
    W, H = (10, 6.4) if wide else (6, 7.6)
    fig = plt.figure(figsize=(W, H), facecolor="none")
    X, Yt = (lambda i: i / W), (lambda i: 1 - i / H)          # inches to figure fractions
    m = X(0.33)
    t = fig.text(m, Yt(0.45), title, fontsize=20, fontweight="bold", color=INK, va="baseline")
    tw = t.get_window_extent(fig.canvas.get_renderer()).width / fig.dpi
    if tw > W - 2 * 0.33:                                       # shrink a long title to fit
        t.set_fontsize(20 * (W - 2 * 0.33) / tw)
    fig.text(m, Yt(0.78), "€ per resident per year" if per else "€ million per year", fontsize=12.5, color=MUTED, va="baseline")
    x = m
    for f in ("us", "nl", "eu"):
        t = fig.text(x, Yt(1.15), "● " + NAME[f], fontsize=12.5, color=COL[f], va="baseline")
        x += t.get_window_extent(fig.canvas.get_renderer()).width / (W * fig.dpi) + X(0.25)
    left, right = (X(0.95), X(0.45)) if wide else (X(0.85), X(0.3))
    bottom, top = (1.25 / H, Yt(1.5)) if wide else (1.45 / H, Yt(1.5))
    ax = fig.add_axes([left, bottom, 1 - left - right, top - bottom])
    ax.set_facecolor("none")
    ymax = 0
    for f in ("eu", "nl", "us"):
        ys, vs = series(rows, f, dis, per)
        if not ys:
            continue
        ymax = max(ymax, max(vs))
        solid = [(y, v) for y, v in zip(ys, vs) if y <= LAST[f]]
        later = [(y, v) for y, v in zip(ys, vs) if y >= LAST[f]]
        kw = dict(color=COL[f], lw=2.6, solid_capstyle="round", zorder=4 if f == "us" else 3)
        if solid:
            ax.plot(*zip(*solid), **kw)
            ax.scatter(*zip(*solid), s=26, color=COL[f], zorder=5, edgecolor="none")
        if len(later) > 1:
            ax.plot(*zip(*later), ls=(0, (2.2, 1.6)), **kw)
        if f == "us" and "long_covid" in dis and len(later) > 1:
            y1, v1 = later[-1]
            ax.annotate("RECOVER" + (" plan only" if wide else "\nplan only"), (y1 + 0.3, v1), xytext=(0, 7),
                        textcoords="offset points", fontsize=11, color=COL[f], ha="right", va="bottom", linespacing=1.1)
    # Lines too flat to read at this scale get a note in the empty top left
    small = []
    for f in ("nl", "eu"):
        ys, vs = series(rows, f, dis, per)
        mx = max(vs) if vs else 0
        if 0 < mx < 0.04 * ymax:
            small.append((f, "under 1 cent per resident" if per and mx < 0.01 else
                          f"at most €{mx:.2f} per resident" if per else f"at most €{mx:.1f}M a year"))
    head = 1.12 + 0.08 * len(small)
    for i, (f, txt) in enumerate(small):
        ax.text(2017.9, ymax * (head - 0.02 - 0.075 * i), f"{NAME[f].split(' (')[0]}: {txt}", fontsize=11.5,
                color=COL[f], va="top", ha="left")
    ax.axvline(2026.5, color=MUTED, lw=1.1, ls=(0, (3, 3)), zorder=1)
    ax.set_ylim(0, ymax * head)
    ax.text(2026.62, ymax * (head - 0.02), "Committed\nso far", fontsize=11, color=MUTED, va="top", ha="left", linespacing=1.1)
    ax.set_xlim(2017.6, 2030.4)
    ax.set_xticks(YEARS[::2] if not wide else YEARS)
    ax.set_xticklabels([str(y) if wide else "’" + str(y)[2:] for y in (YEARS if wide else YEARS[::2])])
    if per:
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"€{v:.2f}" if v else "0"))
    else:
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"€{v:,.0f}M" if v else "0"))
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5))
    ax.grid(True, axis="y", color=GRID, lw=1, zorder=0)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color(MUTED); ax.spines[s].set_linewidth(1.2)
    ax.tick_params(length=6, width=1.2, color=MUTED, pad=5)
    note = ["Dashed: money already committed for later years.",
            "NIH after 2025: only RECOVER's plan is known." if "long_covid" in dis else "NIH sets its budget each year."]
    if wide:
        note = [" ".join(note)]
    for i, line in enumerate(note):
        fig.text(m, (0.33 + 0.22 * len(note) - 0.22 * i) / H, line, fontsize=9.5, color=MUTED, va="baseline")
    fig.text(m, 0.33 / H, "NIH RCDC + RECOVER (US $ at ECB rates) · ZonMw PAIS budget · CORDIS", fontsize=9.5, color=MUTED, va="baseline")
    add_credit(fig, VERSION)
    name = f"{'per_resident' if per else 'total'}_{view}.png"
    save(fig, os.path.join(HERE, "wide" if wide else "", name))


def main():
    rows = table()
    for per in (True, False):
        for view in VIEWS:
            for wide in (False, True):
                chart(rows, per, view, wide)
    for f in ("us", "nl", "eu"):
        for y in (2021, 2023, 2025, 2026, 2028, 2030):
            rr = [r for r in rows if r["funder"] == f and r["year"] == y]
            print(f, y, {r["disease"]: (r["eur_m"], r["eur_per_resident"]) for r in rr})


if __name__ == "__main__":
    main()
