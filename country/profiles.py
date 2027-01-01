"""One row per country for the "ME/CFS in <country>" pages: people with ME/CFS and long COVID (from the ME/CFS
burden model), the ME/CFS papers shortfall (from burden_countries/), dedicated research money (from
funding_over_time/) and the public biomedical R&D budget (from funding/).

Nothing here is typed in by hand: every number is read from the newest output of those folders, so the country
pages follow when any of them is re-run. tools/build_catalog.py calls build() on every build and writes
country/country_profiles.csv; it can also be run alone:

    python3 -I country/profiles.py

Severity: the model draws ME/CFS disability weights over a fixed severity mix (MIX in global_burden/me_model.py),
the same in every country and at every age; it is read from that file. Long COVID by limitation is the model's
lv_share (ONS survey). Children under 15 are the model's first age band ("u15" in the model output).
"""
import ast, csv, datetime, glob, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "country", "country_profiles.csv")

# The model's country names -> ISO codes. China, India and Brazil get no page: the model has no national
# estimate for them (user's choice: no population-share estimates).
ISO = {"United States": "US", "Japan": "JP", "Germany": "DE", "United Kingdom": "GB", "France": "FR", "Italy": "IT",
       "South Korea": "KR", "Spain": "ES", "Canada": "CA", "Poland": "PL", "Australia": "AU", "Netherlands": "NL",
       "Belgium": "BE", "Sweden": "SE", "Greece": "GR", "Portugal": "PT", "Israel": "IL", "Austria": "AT",
       "Switzerland": "CH", "Denmark": "DK", "Norway": "NO", "Finland": "FI", "Ireland": "IE", "New Zealand": "NZ"}
THE = {"US", "GB", "NL"}  # "the Netherlands"
MECFS = "All ME/CFS (classic + post-COVID)"
LC = "Long COVID, incl. post-COVID ME"
SEVERITY = ["mild", "moderate", "severe", "very_severe"]
LIMITS = ["not", "little", "lot"]   # long COVID: activities not limited / limited a little / a lot


def newest(pattern):
    files = sorted(glob.glob(os.path.join(ROOT, pattern)))
    if not files:
        raise SystemExit(f"country/profiles.py: no file matches {pattern}")
    return files[-1]


def rel(path):
    return os.path.relpath(path, ROOT)


def severity_mix(crit="CCC"):
    src = open(os.path.join(ROOT, "global_burden", "me_model.py")).read()
    m = re.search(r"^MIX\s*=\s*(\{.*?\})", src, flags=re.M)
    return ast.literal_eval(m.group(1))[crit]


def model_version():
    """The version the global burden page shows (data-dl-ver of its panels)."""
    frag = open(os.path.join(ROOT, "global_burden", "burden_interactive.html")).read()
    return re.search(r'data-dl-ver="(v[\d.]+)"', frag).group(1)


def build(write=True):
    model_f = newest("global_burden/model_output_*.json")
    inputs_f = newest("global_burden/model_inputs_*.json")
    papers_f = newest("burden_countries/countries_interactive_*.json")
    counts_f = newest("burden_countries/papers_by_country_*.csv")
    money_f = newest("funding_over_time/funding_by_year_*.csv")
    rnd_f = os.path.join(ROOT, "funding", "biomedical_rnd_2024.csv")
    M = json.load(open(model_f))
    P = json.load(open(papers_f))
    nat_me, nat_lc = M["criteria"]["CCC"]["nat"], M["lc"]["nat"]
    mix = severity_mix()
    lim = [M["lc"]["lv_share"][i][3] for i in (2, 1, 0)]   # model order: a lot, a little, not -> not, little, lot
    lim = [x / sum(lim) for x in lim]

    # papers: ME/CFS shortfall against each country's own trend; national burden where GBD has it (as the
    # 120-disease page does when a country is picked), else global
    gaps = {}
    for iso in P["n"]:
        if iso in ("WORLD", "EU"):   # EU: 14 members as one, not a country to rank
            continue
        view = "national" if iso in P["res"]["national"] else "global"
        g = P["res"][view].get(iso, {}).get("groups", {})
        if MECFS in g and g[MECFS][0] > 0:
            gaps[iso] = (view, g[MECFS], g.get(LC))
    order = sorted(gaps, key=lambda c: gaps[c][1][0])
    counts = {}
    for r in csv.DictReader(open(counts_f)):
        if r["disease"] == MECFS:
            counts[r["country_code"]] = int(r["papers"])

    # money: the current year (budgets are mostly set the year before; user's request, 2027-01-01), or the newest
    # earlier year with an ME/CFS figure (the US: NIH reports it only after the year; later rows hold RECOVER alone)
    this_year = datetime.date.today().year
    money = {}
    money_rows = [r for r in csv.DictReader(open(money_f)) if r["funder"] != "eu" and int(r["year"]) <= this_year]
    has_me = {(r["funder"], r["year"]) for r in money_rows if r["disease"] == "mecfs"}
    for r in money_rows:
        y = int(r["year"])
        if (r["funder"], r["year"]) not in has_me:
            continue
        iso = r["funder"].upper()
        cur = money.setdefault(iso, {})
        if y > cur.get("year", 0):
            cur.clear(); cur["year"] = y
        if y == cur["year"]:
            cur[r["disease"]] = r

    rnd = {r["iso2"]: r for r in csv.DictReader(open(rnd_f)) if r["iso2"] and r["budget_pct_gdp"]}
    rnd_order = sorted(rnd, key=lambda c: -float(rnd[c]["budget_pct_gdp"]))

    rows = []
    for name, iso in ISO.items():
        if name not in nat_me:
            continue
        me, lc = nat_me[name]["2026"], nat_lc[name]
        pop = lc["pop"][0]
        tot, A, B = me["tot"]["both"], me["A"], me["B"]["both"]
        lcc = lc["2026"]["cases"]
        Ad, Bd, Td, Ld = me["A_daly"], me["B_daly"]["both"], me["tot_daly"]["both"], me["lc_daly"]["both"]
        r = {"iso2": iso, "country": name, "name_in": ("the " if iso in THE else "") + name,
             "population_2026": round(pop),
             "me_cases": round(tot[1]), "me_lo": round(tot[0]), "me_hi": round(tot[2]),
             "me_pct_of_people": round(100 * tot[1] / pop, 2),
             "me_classic": round(A[1]), "me_post_covid": round(B[1])}
        for k, s in zip(SEVERITY, mix):
            r[f"sev_{k}_pct"] = s
        # children under 15 (the model's first age band): ME/CFS (classic + post-COVID) and long COVID
        ku, lu = nat_me[name]["u15"], nat_lc[name]["u15"]
        r.update({"children_u15": round(ku["pop"]), "me_u15": round(ku["tot"][1]), "me_u15_lo": round(ku["tot"][0]),
                  "me_u15_hi": round(ku["tot"][2]), "lc_u15": round(lu[1]), "lc_u15_lo": round(lu[0]), "lc_u15_hi": round(lu[2])})
        r.update({"lc_cases": round(lcc[1]), "lc_lo": round(lcc[0]), "lc_hi": round(lcc[2]),
                  "lc_pct_of_people": round(100 * lcc[1] / pop, 2),
                  "lc_without_me": max(0, round(lcc[1] - B[1]))})
        for k, s in zip(LIMITS, lim):
            r[f"lc_{k}_pct"] = round(100 * s, 1)
        # disease burden (DALYs a year): all long COVID counts post-COVID ME at the ME/CFS weight, as the model does
        r.update({"me_daly": round(Td[1]), "me_daly_lo": round(Td[0]), "me_daly_hi": round(Td[2]),
                  "me_classic_daly": round(Ad[1]), "me_post_covid_daly": round(Bd[1]),
                  "lc_daly": round(Ld[1]), "lc_daly_lo": round(Ld[0]), "lc_daly_hi": round(Ld[2]),
                  "lc_without_me_daly": max(0, round(Ld[1] - Bd[1])),
                  "both_daly": round(me["mix_daly"]["both"][1])})   # ME/CFS + long COVID, post-COVID ME counted once
        if iso in gaps:
            view, g, l = gaps[iso]
            r.update({"papers_mecfs_2021_2025": counts.get(iso), "papers_burden": view,
                      "papers_gap": g[0], "papers_gap_lo": g[1], "papers_gap_hi": g[2],
                      "papers_gap_rank": order.index(iso) + 1, "papers_gap_of": len(order),
                      "papers_gap_lc": l[0] if l else None})
        if iso in money and "mecfs" in money[iso]:
            m = money[iso]
            r.update({"money_year": m["year"], "money_currency": m["mecfs"]["currency"],
                      "money_mecfs_m": float(m["mecfs"]["amount_m"]),
                      "money_mecfs_pct_of_grants": round(float(m["mecfs"]["pct_of_grants"]), 2),
                      "money_mecfs_per_patient": round(float(m["mecfs"]["amount_m"]) * 1e6 / tot[1])})
            if "long_covid" in m:
                r.update({"money_lc_m": float(m["long_covid"]["amount_m"]),
                          "money_lc_pct_of_grants": round(float(m["long_covid"]["pct_of_grants"]), 2)})
        if iso in rnd:
            r.update({"rnd_pct_gdp": float(rnd[iso]["budget_pct_gdp"]), "rnd_rank": rnd_order.index(iso) + 1,
                      "rnd_of": len(rnd_order)})
        rows.append(r)
    rows.sort(key=lambda r: r["country"])
    meta = {"model": rel(model_f), "model_inputs": rel(inputs_f), "model_version": model_version(),
            "model_year": re.search(r"(\d{4})-\d\d-\d\d", model_f).group(1),
            "papers": rel(papers_f), "money": rel(money_f), "rnd": rel(rnd_f)}
    if write:
        cols = []
        for r in rows:
            cols += [k for k in r if k not in cols]
        text = ",".join(cols) + "\n" + "".join(
            ",".join("" if r.get(k) is None else str(r[k]) for k in cols) + "\n" for r in rows)
        if not os.path.exists(OUT) or open(OUT).read() != text:
            open(OUT, "w").write(text)
    return rows, meta


if __name__ == "__main__":
    rows, meta = build()
    print(f"{len(rows)} countries -> {rel(OUT)}")
    for k, v in meta.items():
        print(f"  {k}: {v}")
