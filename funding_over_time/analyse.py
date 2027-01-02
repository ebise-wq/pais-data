"""ME/CFS and long COVID research funding per year: US (NIH), the Netherlands (ZonMw, PAIS programmes) and the EU.

Run from the repo root, after fetch_eu.py: python3 -I funding_over_time/analyse.py
Writes funding_over_time/funding_by_year_2018-2030.csv and two charts: amounts_<funder>.png (ME/CFS with long COVID
stacked on top, one image per funder: us, nl, eu) and grants_share_<view>.png (share of each funder's health research grants
budget; both diseases, ME/CFS or long COVID). Each is transparent for the page, on solid green in solid/, and
landscape in wide/, square copies for downloads in square/solid/. Reads Eurostat's GBARD table (cached in cache/).
Method and choices: funding_over_time/README.md.
"""
import csv
import glob
import json
import os
import re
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

VERSION = "v11"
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
# health share of ERC and MSCA; the EU row of ../funding/biomedical_rnd_2024.csv). Before 2021 (Horizon 2020) about
# €2.0 billion a year, the same parts from the programme totals for 2014-2020: health challenge (SC1) €7.47bn, IMI2 EU
# share €1.64bn, EDCTP2 EU share €0.68bn (over 10 years), and 22.6% of ERC (€13.1bn) and MSCA (€6.16bn), / 7 years.
# EU money for ME/CFS and long COVID was €0.05M in 2019 and €0.15M in 2020, so this figure hardly matters.
GBARD = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/GBA_NABSFIN07?geo=NL&geo=US&nabs07=NABS07&unit=MIO_NAC&sinceTimePeriod=2015&format=JSON&lang=EN"
EU_GRANTS = 2500
EU_GRANTS_H2020 = 2000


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
    out["eu"] = {y: EU_GRANTS if y >= 2021 else EU_GRANTS_H2020 for y in YEARS}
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
    long COVID programme, other, PCNN extension, one extra round (long COVID); ME/CFS programme, Drost
    amendment (ME/CFS); Bikker amendment (long COVID, 2027). Before 2021, when this money began, the Dutch government had no dedicated research money
    for either disease: 0."""
    out = {}
    for r in csv.reader(open(os.path.join(HERE, "nl_pais_budget.csv"), encoding="utf-8")):
        if r and len(r[0]) == 4 and r[0].isascii() and r[0].isdigit() and r[1]:
            v = [float(x) if x else 0.0 for x in r[4:12]]
            out[int(r[0])] = {"long_covid": sum(v[0:5]) + v[7], "mecfs": v[5] + v[6]}
    none = {"mecfs": 0.0, "long_covid": 0.0}
    return {y: out.get(y, none if y < min(out) else {"mecfs": None, "long_covid": None}) for y in YEARS}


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
                         "nl": ("no dedicated money before 2021" if y < 2021 else
                                "ZonMw budget" if y <= LAST["nl"] else "ZonMw budget, later year"),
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


# ---------- charts: the style of the framing charts (framing/plot_stack.py) ----------
# See-through fills with a line on top, rounded steps between years, names at the right end instead of a legend,
# y numbers from the left edge. Phone copy 5.2 x 6.6 in (labels 12.5 pt, title 19 pt), landscape copy 14 x 7.6 in.
BG, INK, MUTED = "#0e2a22", "#e9efe9", "#a7bdb2"
M = 0.055
DCOL = {"mecfs": "#f2b880", "long_covid": "#7fb2f0"}           # diseases: peach, blue
DALPHA = {"mecfs": 0.5, "long_covid": 0.38}
DNAME = {"mecfs": "ME/CFS", "long_covid": "Long Covid"}
FCOL = {"us": INK, "nl": "#9fd8b5", "eu": MUTED}               # funders: ink, mint, muted
FNAME = {"us": "US", "nl": "Netherlands", "eu": "EU"}
PANEL = {"us": "United States (NIH)", "nl": "Netherlands (ZonMw)", "eu": "European Union (Horizon)"}
SHARE_END = 2025          # the share chart stops at the last year with funding and budget for all three
plt.rcParams.update({"font.family": ["Inter", "DejaVu Sans"], "text.color": INK})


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


def save(fig, path, transparent=True):
    """A transparent PNG (for the page) and a copy on the page's glow in solid/. Square copies are for downloads
    only, so they get the solid copy alone."""
    if transparent:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        fig.savefig(path, dpi=300, transparent=True)
    solid = os.path.join(os.path.dirname(path), "solid", os.path.basename(path))
    os.makedirs(os.path.dirname(solid), exist_ok=True)
    bg = glow(fig)
    fig.savefig(solid, dpi=300, facecolor=BG)
    bg.remove()
    plt.close(fig)


def smooth_steps(x, x0, values, trans=0.32):
    """One value per year (year y spans [y, y+1)), with S-shaped changes at the year boundaries (framing/plot_frames.py)."""
    v = np.full_like(x, values[0], dtype=float)
    for k in range(1, len(values)):
        t = np.clip((x - (x0 + k)) / trans / 2 + 0.5, 0, 1)
        v += (values[k] - values[k - 1]) * t * t * (3 - 2 * t)
    return v


def spread(ys, hs, lo, hi, pad):
    """Positions for labels of heights hs near ys, kept apart and inside [lo, hi] (framing/plot_lines.py)."""
    order = sorted(range(len(ys)), key=lambda i: ys[i])
    out = dict(zip(order, [ys[i] for i in order]))
    prev = None
    for i in order:
        y = max(out[i], lo + hs[i] / 2)
        if prev is not None:
            y = max(y, out[prev] + (hs[prev] + hs[i]) / 2 + pad)
        out[i] = y; prev = i
    if prev is not None and out[prev] + hs[prev] / 2 > hi:
        out[prev] = hi - hs[prev] / 2
        for a, b in zip(reversed(order[:-1]), reversed(order[1:])):
            out[a] = min(out[a], out[b] - (hs[a] + hs[b]) / 2 - pad)
    return [out[i] for i in range(len(ys))]


def nice_ticks(top):
    raw = top / 4
    mag = 10 ** np.floor(np.log10(raw))
    step = next(m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw)
    return [i * step for i in range(int(top / step + 1e-9) + 1)]


# Three shapes: tall (phone, on the page), wide (desktop topic pages) and square (download only).
SHAPES = {
    "tall": dict(size=(5.2, 6.6), fs=12.5, title=(0.955, 19), sub=(0.918, 12), ax=(0.2, 0.63), lab=(104, 112),
                 foot=(0.075, 10), one_line=False, step1=5, pad=0),
    "wide": dict(size=(14, 7.6), fs=15, title=(0.93, 26), sub=(0.885, 15), ax=(0.17, 0.64), lab=(150, 150),
                 foot=(0.06, 12), one_line=True, step1=99, pad=0.02),
    "square": dict(size=(8, 8), fs=14.5, title=(0.94, 24), sub=(0.902, 14), ax=(0.19, 0.64), lab=(150, 150),
                   foot=(0.078, 11), one_line=False, step1=9, pad=0.01),
}


def frame(shape, title, sub):
    S = SHAPES[shape]
    fig = plt.figure(figsize=S["size"])
    fs = S["fs"]
    t = fig.text(M, S["title"][0], title, fontsize=S["title"][1], fontweight="bold", va="baseline")
    avail = (1 - 2 * M) * fig.get_figwidth() * fig.dpi
    tw = t.get_window_extent(fig.canvas.get_renderer()).width
    if tw > avail:
        t.set_fontsize(t.get_fontsize() * avail / tw)
    fig.text(M, S["sub"][0], sub, fontsize=S["sub"][1], color=MUTED, va="baseline")
    return fig, fs


def axes(fig, fs, shape, ticks, fmt, lab_w):
    S = SHAPES[shape]
    W = fig.get_figwidth() * 72
    ylab = max(len(fmt(t)) for t in ticks) * (fs - 1.5) * 0.6 + 10
    ax = fig.add_axes([M + ylab / W, S["ax"][0], 1 - 2 * M - ylab / W - lab_w / W - S["pad"], S["ax"][1]])
    return ax, W


def finish(ax, fig, fs, x0, x1, ticks, fmt, shape, foot):
    S = SHAPES[shape]
    top = ax.get_ylim()[1]
    for t in ticks:
        ax.axhline(t, color="#ffffff1f", lw=1, zorder=0)
        ax.annotate(fmt(t), (M, t), xycoords=("figure fraction", "data"), fontsize=fs - 1.5, color=MUTED,
                    va="center", annotation_clip=False)
    pos = ax.get_position(); unit = top / (pos.height * fig.get_figheight() * 72)
    step = 1 if x1 - x0 <= S["step1"] else 2   # step1: most years labelled one by one
    for y in range(x0, x1, step):
        ax.text(y + 0.5, -6 * unit, "’" + str(y)[2:] if step == 2 else str(y), ha="center", va="top",
                fontsize=fs - 1, color=INK)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_facecolor("none")
    fig.text(M, S["foot"][0], foot.replace("\n", " ") if S["one_line"] else foot, fontsize=S["foot"][1],
             color=MUTED, va="baseline", linespacing=1.35)
    add_credit(fig, VERSION)
    return unit


def right_labels(ax, fig, fs, x1, ends, unit, W, lo=None):
    """ends: (y of the line or layer middle, text, colour). Names at the right end, kept apart."""
    top = ax.get_ylim()[1]
    hs = [(t.count("\n") + 1) * (fs - 1) * 1.18 * unit for _, t, _ in ends]
    ys = spread([y for y, _, _ in ends], hs, -(6 + fs) * unit if lo is None else lo, top, 5 * unit)
    pos = ax.get_position()
    dx = (x1 - ax.get_xlim()[0]) / (pos.width * W)
    for (yv, t, c), y in zip(ends, ys):
        ax.text(x1 + 9 * dx, y, t, color=c, fontsize=fs - 1, fontweight="semibold", va="center", ha="left",
                linespacing=1.12, zorder=6)


def money(v):
    return f"€{v:,.0f}M" if v >= 20 else f"€{v:.1f}M" if v >= 0.05 else "€0"


# The Dutch funder's chart in Dutch, for docs/country-nl-nl.html (amounts_nl_dutch.png): English text -> Dutch. Numbers
# by dutch_num().
DUTCH = {"ME/CFS + long COVID funding": "Geld voor ME/CVS + Long Covid",
         "Netherlands (ZonMw) · € million per year": "Nederland (ZonMw) · miljoen euro per jaar",
         "Committed\nso far": "Al\ntoegezegd",
         "Lighter: budget already set for later years. Without ZonMw's\n8% overhead. ZonMw PAIS budget.":
             "Lichter: budget dat al vastligt voor latere jaren. Zonder de\n8% overhead van ZonMw. Bron: PAIS-budget van ZonMw.",
         "No dedicated money before 2021": "Geen apart budget vóór 2021", "Committed so far": "Al toegezegd",
         "ME/CFS": "ME/CVS", "Total": "Totaal"}


def dutch_num(t):
    """€3.20M -> € 3,20 mln"""
    t = re.sub(r"(\d)\.(\d)", r"\1,\2", t)
    return re.sub(r"€(?=\d)", "€\u00a0", re.sub(r"(\d)M\b", "\\1\u00a0mln", t))


def amounts(rows, f, shape="tall", dutch=False):
    """One funder: ME/CFS with long COVID stacked on top, € million per year. Later years (lighter, dashed): only
    money already committed. The US stops at its last RCDC year: NIH sets each year's budget, so a later stack would
    show only RECOVER and look like a cut."""
    tr = (lambda t: DUTCH[t]) if dutch else (lambda t: t)
    num = dutch_num if dutch else (lambda t: t)
    dname = {k: DUTCH.get(v, v) for k, v in DNAME.items()} if dutch else DNAME
    name = f"amounts_{f}{'_dutch' if dutch else ''}.png"
    val = {(r["year"], r["disease"]): r["eur_m"] for r in rows if r["funder"] == f}
    x0 = 2018
    x1 = (LAST["us"] if f == "us" else max(y for y, _ in val)) + 1
    years = list(range(x0, x1))
    me = [val.get((y, "mecfs"), 0) for y in years]
    lc = [val.get((y, "long_covid"), 0) for y in years]
    fig, fs = frame(shape, tr("ME/CFS + long COVID funding"), tr(f"{PANEL[f]} · € million per year"))
    tot = max(a + b for a, b in zip(me, lc))
    ticks = nice_ticks(tot * 1.08)
    top = max(ticks[-1], tot * 1.06)
    fmt = lambda t: "0" if not t else num(f"€{t:,.0f}M" if ticks[1] >= 1 else f"€{t:g}M")
    ax, W = axes(fig, fs, shape, ticks, fmt, SHAPES[shape]["lab"][0])
    ax.set_xlim(x0, x1); ax.set_ylim(0, top)
    x = np.linspace(x0, x1, 1600)
    cut = LAST[f] + 1                       # first committed-only year starts here
    a = smooth_steps(x, x0, me)
    b = a + smooth_steps(x, x0, lc)
    now, later = x <= cut + 1e-9, x >= cut - 1e-9
    for lo, hi, d in ((0 * a, a, "mecfs"), (a, b, "long_covid")):
        c = DCOL[d]
        ax.fill_between(x, lo, hi, where=now, color=c, alpha=DALPHA[d], lw=0, zorder=1)
        ax.plot(x[now], hi[now], color=c, lw=2.6, solid_capstyle="butt", zorder=5)
        if later.sum() > 1:
            ax.fill_between(x, lo, hi, where=later, color=c, alpha=DALPHA[d] * 0.4, lw=0, zorder=1)
            ax.plot(x[later], hi[later], color=c, lw=2.2, ls=(0, (2, 1.6)), zorder=5)
    if cut < x1:
        ax.axvline(cut, color=MUTED, lw=1, ls=(0, (3, 3)), zorder=2)
        ax.text(cut + 0.1, top * 0.99, tr("Committed\nso far"), fontsize=fs - 2.5, color=MUTED, va="top", ha="left",
                linespacing=1.1)
    unit = finish(ax, fig, fs, x0, x1, ticks, fmt, shape, tr({
        "us": "Long COVID includes RECOVER, spread evenly; RECOVER plans\n\\$662M for 2025–2029. NIH RCDC; \\$ at ECB rates.",
        "nl": "Lighter: budget already set for later years. Without ZonMw's\n8% overhead. ZonMw PAIS budget.",
        "eu": "Lighter: signed grants running into later years. EU contribution,\nspread over each project's dates. CORDIS."}[f]))
    ends = []
    for d, vals, base in (("mecfs", me, [0] * len(me)), ("long_covid", lc, me)):
        last = vals[-1]
        if last > 0 or not any(vals):
            t = f"{dname[d]}\n{num(money(last))}" if shape == "tall" else f"{dname[d]}\n{num(money(last))} in {years[-1]}"
        else:
            t = f"{dname[d]}\n{'tot en met' if dutch else 'until'} {max(y for y, v in zip(years, vals) if v > 0)}"
        ends.append((base[-1] + last / 2, t, DCOL[d]))
    right_labels(ax, fig, fs, x1, ends, unit, W)
    by = {(r["year"], r["disease"]): r for r in rows if r["funder"] == f}
    tips = []
    for y, a_, b_ in zip(years, me, lc):
        later = y > LAST[f]
        note = ("No dedicated money before 2021" if f == "nl" and y < 2021 else
                "Committed so far" if later else "")
        if f == "us" and not later:
            usd = sum(by[(y, d)]["amount_m"] for d in DIS if (y, d) in by)
            note = f"Fiscal year (Oct–Sep) · ${usd:,.0f}M" + (" · long COVID incl. RECOVER" if y in RECOVER else "")
        tips.append([str(y), [[dname["mecfs"], num(tip_money(a_)), DCOL["mecfs"]],
                              [dname["long_covid"], num(tip_money(b_)), DCOL["long_covid"]],
                              [tr("Total"), num(tip_money(a_ + b_)), INK]], tr(note) if note else ""])
    hotspots(fig, ax, shape, name, x0, years, tips)
    save_shape(fig, shape, name)


VIEWS = {"both": ("ME/CFS + long COVID funding", DIS), "mecfs": ("ME/CFS funding", ("mecfs",)),
         "long_covid": ("Long COVID funding", ("long_covid",))}


def share(rows, view, shape="tall"):
    """Lines: funding as a % of each funder's grants budget for health research, 2018-2025."""
    title, dis = VIEWS[view]
    fig, fs = frame(shape, title, "% of the grants budget for health research")
    x0, x1 = 2018, SHARE_END + 1
    data = {}
    for f in ("us", "nl", "eu"):
        by = {}
        for r in rows:
            if r["funder"] == f and r["disease"] in dis and r["pct_of_grants"] != "" and x0 <= r["year"] < x1:
                by[r["year"]] = by.get(r["year"], 0) + r["pct_of_grants"]
        ys = sorted(by)
        data[f] = (ys, [by[y] for y in ys])
    mx = max(max(v) for _, v in data.values())
    ticks = nice_ticks(mx * 1.08)
    top = max(ticks[-1], mx * 1.06)
    fmt = lambda t: "0" if not t else (f"{t:.1f}%" if ticks[1] >= 0.1 else f"{t:.2f}%")
    ax, W = axes(fig, fs, shape, ticks, fmt, SHAPES[shape]["lab"][1])
    ax.set_xlim(x0, x1); ax.set_ylim(0, top)
    ends = []
    for f in ("eu", "us", "nl"):
        ys, vs = data[f]
        x = np.linspace(ys[0], x1, 1200)
        y = smooth_steps(x, ys[0], vs)
        ax.plot(x, y, color=FCOL[f], lw=2.8, solid_capstyle="butt", zorder=5 if f == "nl" else 4)
        last = vs[-1]
        ends.append((last, f"{FNAME[f]} {last:.1f}%" if last >= 1 else f"{FNAME[f]} {last:.2f}%", FCOL[f]))
    unit = finish(ax, fig, fs, x0, x1, ticks, fmt, shape,
                  "Grants budget: Eurostat GBARD, health (NABS07); EU\n€2bn a year to 2020, €2.5bn after. US: NIH + RECOVER.")
    right_labels(ax, fig, fs, x1, ends, unit, W, lo=0)
    tips = []
    for y in range(x0, x1):
        line = []
        for f in ("nl", "us", "eu"):
            rr = [r for r in rows if r["funder"] == f and r["disease"] in dis and r["year"] == y and r["pct_of_grants"] != ""]
            if rr:
                pct, eur = sum(r["pct_of_grants"] for r in rr), sum(r["eur_m"] for r in rr)
                line.append([FNAME[f], f"{tip_pct(pct)} ({tip_money(eur)})", FCOL[f]])
        tips.append([str(y), line, "EU budget before 2021: an estimate" if y < 2021 else ""])
    hotspots(fig, ax, shape, f"grants_share_{view}.png", x0, list(range(x0, x1)), tips)
    save_shape(fig, shape, f"grants_share_{view}.png")


HS = {}   # chart image path -> year columns and tap pop-ups, for the page (chart_years.json)


def tip_money(v):
    return "€0" if v == 0 else f"€{v:,.0f}M" if v >= 100 else f"€{v:.1f}M" if v >= 10 else \
        f"€{v:.2f}M" if v >= 0.005 else "<€0.01M"


def tip_pct(v):
    return "0%" if v == 0 else f"{v:.2f}%" if v >= 0.1 else f"{v:.3f}%" if v >= 0.001 else "<0.001%"


def hotspots(fig, ax, shape, name, x0, years, tips):
    """Where each year's column sits in the image (fractions of its width; plot top and bottom as fractions of its
    height from the top), and what a tap on it shows: [year, [[name, value, colour], ...], note]. Tall and wide only
    (square copies are downloads)."""
    if shape == "square":
        return
    fig.canvas.draw()
    to = ax.transData + fig.transFigure.inverted()
    xs = [round(float(to.transform((x, 0))[0]), 4) for x in range(x0, x0 + len(years) + 1)]
    p = ax.get_position()
    path = "funding_over_time/" + ("" if shape == "tall" else shape + "/") + name
    HS[path] = {"x": xs, "top": round(1 - p.y1, 4), "bottom": round(1 - p.y0, 4), "tips": tips}


def save_shape(fig, shape, name):
    """tall: <name> (+ solid/); wide: wide/<name> (+ wide/solid/); square: square/solid/<name> only."""
    save(fig, os.path.join(HERE, "" if shape == "tall" else shape, name), transparent=shape != "square")


def dutch_only():
    """--dutch: redraw only the Dutch copy of the Netherlands chart, from the saved table (no download)."""
    with open(os.path.join(HERE, "funding_by_year_2018-2030.csv")) as fh:
        rows = [dict(r, year=int(r["year"]), eur_m=float(r["eur_m"])) for r in csv.DictReader(fh)]
    with open(os.path.join(HERE, "chart_years.json")) as fh:
        HS.update(json.load(fh))
    for shape in SHAPES:
        amounts(rows, "nl", shape, dutch=True)
    with open(os.path.join(HERE, "chart_years.json"), "w") as fh:
        json.dump(HS, fh, ensure_ascii=False, separators=(",", ":"))


def main():
    if "--dutch" in sys.argv:
        return dutch_only()
    rows = table()
    for shape in SHAPES:
        for f in ("us", "nl", "eu"):
            amounts(rows, f, shape)
        amounts(rows, "nl", shape, dutch=True)
        for view in VIEWS:
            share(rows, view, shape)
    with open(os.path.join(HERE, "chart_years.json"), "w") as fh:
        json.dump(HS, fh, ensure_ascii=False, separators=(",", ":"))
    for f in ("us", "nl", "eu"):
        for y in (2018, 2021, 2023, 2024, 2025, 2026, 2028, 2030):
            rr = [r for r in rows if r["funder"] == f and r["year"] == y]
            print(f, y, {r["disease"]: (r["eur_m"], r["pct_of_grants"]) for r in rr})


if __name__ == "__main__":
    main()
