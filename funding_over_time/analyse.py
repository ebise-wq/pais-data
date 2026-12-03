"""ME/CFS and long COVID research funding per year: US (NIH), the Netherlands (ZonMw, PAIS programmes) and the EU.

Run from the repo root, after fetch_eu.py: python3 -I funding_over_time/analyse.py
Writes funding_over_time/funding_by_year_2018-2030.csv and two charts: amounts.png (stacked ME/CFS and long COVID
per funder, each panel on its own scale) and grants_share_<view>.png (share of each funder's health research grants
budget; both diseases, ME/CFS or long COVID). Each is transparent for the page, on solid green in solid/, and
landscape in wide/. Reads Eurostat's GBARD table (cached in cache/).
Method and choices: funding_over_time/README.md.
"""
import csv
import glob
import json
import os
import urllib.request
import sys
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "tools"))
from chart_credit import add_credit

VERSION = "v2"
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

# Grants budget for health research, in the funder's own currency (million): Eurostat GBARD, socioeconomic objective
# "Health" (NABS07), the directed/project funding column of ../funding/biomedical_rnd_2024.csv. It leaves out medical
# research paid from general university funds (NABS123). Years after the last one reported keep its value.
# EU: about €2.5 billion a year in 2021-2027 for health research (Horizon Europe health cluster, IHI, EDCTP3 and the
# health share of ERC and MSCA; the EU row of ../funding/biomedical_rnd_2024.csv); no figure before 2021.
GBARD = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/GBA_NABSFIN07?geo=NL&geo=US&nabs07=NABS07&unit=MIO_NAC&sinceTimePeriod=2015&format=JSON&lang=EN"
EU_GRANTS = 2500


def grants():
    path = os.path.join(HERE, "cache", "gbard_nabs07.json")
    if not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        urllib.request.urlretrieve(GBARD, path)
    d = json.load(open(path))
    geo, time = d["dimension"]["geo"]["category"]["index"], d["dimension"]["time"]["category"]["index"]
    nt = len(time)
    out = {}
    for f, g in (("us", "US"), ("nl", "NL")):
        known = {int(t): d["value"][str(geo[g] * nt + i)] for t, i in time.items() if str(geo[g] * nt + i) in d["value"]}
        last = max(known)
        out[f] = {y: known.get(y, known[last] if y > last else None) for y in YEARS}
    out["eu"] = {y: EU_GRANTS if y >= 2021 else None for y in YEARS}
    return out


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
    gr = grants()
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
                             "grants_budget_m": gr[f][y] if gr[f][y] else "",
                             "pct_of_grants": round(100 * v / gr[f][y], 4) if gr[f][y] else "",
                             "committed_only": int(y > LAST[f]), "basis": basis})
    with open(os.path.join(HERE, "funding_by_year_2018-2030.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    return rows


# ---------- charts (Forest glass, as sex/plot_sex.py) ----------
BG, INK, MUTED, GRID = "#0e2a22", "#e9efe9", "#a7bdb2", "#ffffff1f"
COL = {"us": "#7fb2f0", "nl": "#9fd8b5", "eu": "#d9e2dc"}     # funders (lines)
DCOL = {"mecfs": "#f2b880", "long_covid": "#b48cf0"}            # diseases (stacked areas)
DNAME = {"mecfs": "ME/CFS", "long_covid": "Long COVID"}
PANEL = {"us": "United States (NIH)", "nl": "Netherlands (ZonMw)", "eu": "European Union (Horizon)"}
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
NOW = 2026.5      # vertical line: later years hold only money already committed
SOURCE = "Funding: NIH RCDC + RECOVER (US $ at ECB rates) · ZonMw PAIS budget · CORDIS"


def style(ax, wide, ticks_every=2):
    ax.set_facecolor("none")
    ax.set_xlim(2017.4, 2030.6)
    xt = YEARS[::ticks_every]
    ax.set_xticks(xt)
    ax.set_xticklabels([str(y) if ticks_every == 1 else "’" + str(y)[2:] for y in xt])
    ax.grid(True, axis="y", color=GRID, lw=1, zorder=0)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
    for s in ("left", "bottom"): ax.spines[s].set_color(MUTED); ax.spines[s].set_linewidth(1.2)
    ax.tick_params(length=5, width=1.2, color=MUTED, pad=4)


def header(fig, W, H, title, sub):
    X, Yt = (lambda i: i / W), (lambda i: 1 - i / H)
    m = X(0.33)
    t = fig.text(m, Yt(0.45), title, fontsize=20, fontweight="bold", color=INK, va="baseline")
    tw = t.get_window_extent(fig.canvas.get_renderer()).width / fig.dpi
    if tw > W - 2 * 0.33:                                       # shrink a long title to fit
        t.set_fontsize(20 * (W - 2 * 0.33) / tw)
    fig.text(m, Yt(0.78), sub, fontsize=12.5, color=MUTED, va="baseline")
    return m


def legend(fig, W, m, y, items):
    x = m
    for lab, col, mark in items:
        t = fig.text(x, y, mark + " " + lab, fontsize=12.5, color=col, va="baseline")
        x += t.get_window_extent(fig.canvas.get_renderer()).width / (W * fig.dpi) + 0.25 / W


def footer(fig, m, H, notes, sources):
    lines = notes + sources
    for i, line in enumerate(lines):
        fig.text(m, (0.33 + 0.22 * (len(lines) - 1 - i)) / H, line, fontsize=9.5, color=MUTED, va="baseline")


def plateau(years, vals, x, r=0.2):
    """Each year's amount as a flat stretch over that year, with short ramps between years (as in the Dutch chart)."""
    open_l, open_r = years[0] == YEARS[0], years[-1] == YEARS[-1]   # the data, not the money, start or end here
    px, py = [years[0] - 0.5 - r], [vals[0] if open_l else 0.0]
    for y, v in zip(years, vals):
        px += [y - 0.5 + r, y + 0.5 - r]; py += [v, v]
    px.append(years[-1] + 0.5 + r); py.append(vals[-1] if open_r else 0.0)
    return np.interp(x, px, py)


def amounts(rows, wide=False):
    """Stacked areas, ME/CFS under long COVID, one panel per funder, each on its own scale (€ million)."""
    W, H = (10, 6.6) if wide else (6, 10.2)
    fig = plt.figure(figsize=(W, H), facecolor="none")
    m = header(fig, W, H, "ME/CFS and long COVID research funding", "€ million per year · each panel on its own scale")
    legend(fig, W, m, 1 - 1.15 / H, [(DNAME[d], DCOL[d], "■") for d in DIS])
    top, bottom = 1 - (1.45 if wide else 1.3) / H, (1.55 if wide else 1.5) / H
    left, right = 0.33 / W + 0.62 / W, 0.25 / W
    funders = ("us", "nl", "eu")
    x = np.linspace(2017.4, 2030.6, 4000)
    for i, f in enumerate(funders):
        if wide:
            gap = 0.75 / W
            w = (1 - left - right - 2 * gap) / 3
            ax = fig.add_axes([left + i * (w + gap), bottom, w, top - bottom - 0.45 / H])
        else:
            gap = 0.55 / H
            h = (top - bottom - 2 * gap) / 3
            ax = fig.add_axes([left, top - (i + 1) * h - i * gap, 1 - left - right, h - 0.3 / H])
        val = {(r["year"], r["disease"]): r["eur_m"] for r in rows if r["funder"] == f}
        years = sorted({y for y, _ in val})
        me = plateau(years, [val.get((y, "mecfs"), 0) for y in years], x)
        lc = plateau(years, [val.get((y, "long_covid"), 0) for y in years], x)
        cut = LAST[f] + 0.5
        for lo, hi, d in ((0 * me, me, "mecfs"), (me, me + lc, "long_covid")):
            c = DCOL[d]
            ax.fill_between(x, lo, hi, where=x <= cut + 1e-9, color=c, lw=0, zorder=3)
            ax.fill_between(x, lo, hi, where=x >= cut - 1e-9, facecolor=matplotlib.colors.to_rgba(c, 0.32),
                            edgecolor=matplotlib.colors.to_rgba(c, 0.85), hatch="////", lw=0, zorder=3)
        ymax = (me + lc).max()
        ax.set_ylim(0, ymax * (1.12 if wide else 1.3))
        ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(4, steps=[1, 2, 2.5, 5, 10]))
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"€{v:,.0f}M" if v else "0"))
        style(ax, wide, ticks_every=4 if wide else 2)
        ax.axvline(cut, color=MUTED, lw=1.1, ls=(0, (3, 3)), zorder=4)
        if wide:   # narrow panels: the name goes above the plot
            ax.set_title(PANEL[f].replace("European Union", "EU"), loc="left", fontsize=13.5, fontweight="bold",
                         color=INK, pad=10, x=-0.02)
        else:
            ax.text(2017.6, ymax * 1.27, PANEL[f], fontsize=13.5, fontweight="bold", color=INK, va="top", ha="left",
                    zorder=5)
        if f == "us":
            ax.text(2029.6, val[(2027, "long_covid")] + ymax * 0.05, "RECOVER\nplan only", fontsize=10.5,
                    color=INK, va="bottom", ha="right", linespacing=1.05, zorder=5)
        if f == "nl" and not wide:
            ax.text(cut + 0.12, ymax * 1.27, "Committed\nso far", fontsize=10.5, color=MUTED, va="top", ha="left",
                    linespacing=1.05, zorder=5)
    footer(fig, m, H, ["Hatched: money already committed for later years."]
           + (["NIH after 2025: only RECOVER's plan is known."] if not wide else
              ["NIH after 2025: only RECOVER's plan is known. Not all of this is biomedical research."]),
           [SOURCE])
    add_credit(fig, VERSION)
    save(fig, os.path.join(HERE, "wide" if wide else "", "amounts.png"))


def series(rows, f, dis, key):
    by = {}
    for r in rows:
        if r["funder"] == f and r["disease"] in dis and r[key] != "":
            by.setdefault(r["year"], []).append(r[key])
    ys = sorted(y for y in by if len(by[y]) == len(dis) or (f == "us" and y > LAST["us"] and by[y]))
    return ys, [sum(by[y]) for y in ys]


def share(rows, view, wide=False):
    """Lines: funding as a % of each funder's health research grants budget."""
    title, dis = VIEWS[view]
    W, H = (10, 6.6) if wide else (6, 7.9)
    fig = plt.figure(figsize=(W, H), facecolor="none")
    m = header(fig, W, H, title, "% of the funder's grants budget for health research")
    legend(fig, W, m, 1 - 1.15 / H, [(NAME[f], COL[f], "●") for f in ("us", "nl", "eu")])
    left, right = 0.33 / W + 0.62 / W, (0.45 if wide else 0.3) / W
    bottom, top = (1.5 if wide else 1.75) / H, 1 - 1.5 / H
    ax = fig.add_axes([left, bottom, 1 - left - right, top - bottom])
    ymax, peaks = 0, {}
    for f in ("eu", "nl", "us"):
        ys, vs = series(rows, f, dis, "pct_of_grants")
        if not ys:
            continue
        peaks[f] = max(vs)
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
    small = [(f, "under 0.01%" if p < 0.01 else f"at most {p:.2f}%") for f, p in peaks.items() if p < 0.05 * ymax]
    small.sort(key=lambda t: ["us", "nl", "eu"].index(t[0]))
    head = 1.12 + 0.08 * len(small)
    for i, (f, txt) in enumerate(small):
        ax.text(2017.7, ymax * (head - 0.02 - 0.075 * i), f"{NAME[f].split(' (')[0]}: {txt}", fontsize=11.5,
                color=COL[f], va="top", ha="left")
    ax.axvline(NOW, color=MUTED, lw=1.1, ls=(0, (3, 3)), zorder=1)
    ax.set_ylim(0, ymax * head)
    ax.text(NOW + 0.12, ymax * (head - 0.02), "Committed\nso far", fontsize=11, color=MUTED, va="top", ha="left",
            linespacing=1.1)
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(5))
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(
        lambda v, _: "0" if not v else f"{v:.1f}%" if ymax >= 1 else f"{v:.2f}%"))
    style(ax, wide, ticks_every=1 if wide else 2)
    notes = ["Dashed: money already committed for later years, against the latest budget.",
             "NIH after 2025: only RECOVER's plan is known." if "long_covid" in dis else "NIH sets its budget each year."]
    if wide:
        notes = [notes[0] + " " + notes[1]]
    footer(fig, m, H, notes, [SOURCE, "Grants budget: Eurostat GBARD, health (NABS07); EU about €2.5bn a year from 2021"])
    add_credit(fig, VERSION)
    save(fig, os.path.join(HERE, "wide" if wide else "", f"grants_share_{view}.png"))


def main():
    rows = table()
    for wide in (False, True):
        amounts(rows, wide)
        for view in VIEWS:
            share(rows, view, wide)
    for f in ("us", "nl", "eu"):
        for y in (2018, 2021, 2023, 2024, 2025, 2026, 2028, 2030):
            rr = [r for r in rows if r["funder"] == f and r["year"] == y]
            print(f, y, {r["disease"]: (r["eur_m"], r["pct_of_grants"]) for r in rr}, rr[0]["grants_budget_m"] if rr else "")


if __name__ == "__main__":
    main()
