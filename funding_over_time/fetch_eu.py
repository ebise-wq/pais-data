"""EU research projects on ME/CFS and long COVID, from CORDIS (Horizon Europe, Horizon 2020, FP7).

Run from the repo root: python3 -I funding_over_time/fetch_eu.py
Downloads CORDIS's full project tables (about 125 MB, kept in funding_over_time/cache/), searches every project's
title, keywords and summary, and writes funding_over_time/eu_projects_<date>.csv: the projects counted, with the
share of their EU contribution given to ME/CFS and to long COVID.

Rule:
1. A project whose main subject is long COVID (post-COVID condition) or ME/CFS counts in full.
2. A project that studies a stated list of separate diseases (or pilots), one or more of them ME/CFS or long COVID,
   counts with an equal share per disease.
3. A project whose summary lists its aims (or the outcomes it studies), one of them about long COVID (or the
   long-term effects of COVID-19) or ME/CFS, counts with an equal share per listed aim; if that aim also covers
   something else, its share is halved. (Until 2026-12-04 these projects were left out; the user asked for the more
   accurate figure for the funding-over-time charts. The README lists each share.)
Left out: projects where long COVID is only a setting, an example or a test case, and networking or twinning grants.
Every search hit not in INCLUDE, LEFT_OUT or NOT_ABOUT is printed, so a new project shows up on the next run.
The CORDIS zips lag the website by weeks, so Horizon Europe projects that CORDIS's search API lists but the zip does
not yet hold are searched too: the newest horizon_europe/cache/<date>/api_since_<date>.json (made by
horizon_europe/fetch.py --since), if there is one.
"""
import csv
import datetime
import glob
import io
import json
import os
import re
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
PROGRAMMES = {"HORIZON": "Horizon Europe", "h2020": "Horizon 2020", "fp7": "FP7"}
URL = "https://cordis.europa.eu/data/cordis-{}projects-csv.zip"
SEARCH = re.compile(r"long[- ]?covid|post[- ]?covid|post[- ]acute (sequelae|covid|phase)|\bPASC\b|myalgic|chronic fatigue"
                    r"|\bME/CFS\b|post[- ]?infect|post[- ]?viral|long[- ]term (effects?|consequences?|sequelae) of"
                    r" (the )?(covid|sars)|post[- ]exertional", re.I)

# id: (share ME/CFS, share long COVID, why)
INCLUDE = {
    "101057553": (0, 1, "Main subject long COVID"),
    "101057775": (0, 1, "Main subject the brain and cognitive effects of post-COVID (NeuroCOVID)"),
    "101101051": (0, 1, "Main subject long COVID (UVB treatment trial)"),
    "101137196": (0, 1, "Main subject the post-acute phase of COVID-19 and the organ disease that follows it"),
    "101287766": (1, 0, "Main subject ME/CFS"),
    "867223": (1, 0, "Main subject ME/CFS (feasibility study of a probiotic)"),
    "101130866": (0.5, 0.5, "Two diseases: autobiographies of long COVID and ME/CFS"),
    "101136582": (1 / 6, 1 / 6, "Six diseases, among them post-COVID condition and ME/CFS"),
    "101310280": (0, 1 / 3, "Three pilots: type 2 diabetes, long COVID recovery, nutrition literacy"),
    "101342991": (0, 1, "Main subject long COVID, with comparator post-infection conditions (REALIGN, signed 2026-11-14)"),
    "101344224": (0, 1 / 2, "Rule 2, two conditions: post-COVID and post-sepsis (RESTART, signed 2026-12-15)"),
    # Rule 3: COVID-19 projects with long COVID or long-term effects as one listed aim
    "101016167": (0, 1 / 4, "Rule 3, 4 aims: risk factors and progression, long-term consequences, vaccine response, variants"),
    "101046314": (0, 1 / 4, "Rule 3, 4 aims: variants' spread, vaccines, treatment, long-term sequelae (with a long COVID prediction tool)"),
    "101046016": (0, 1 / 6, "Rule 3, 3 aims: immunity, clinical course and long-term follow-up incl. long COVID (half), schools"),
    "101057302": (0, 1 / 2, "Rule 3, 2 outcomes: severe COVID-19 and its long-term complications"),
    "101057100": (0, 1 / 4, "Rule 3, 4 outcomes: critical COVID-19, MIS-C/A, long COVID, vaccine failure"),
    "101142834": (1 / 4, 0, "Rule 3, 2 aims: antibodies to gut-bacteria flagellins in a panel of conditions incl. ME (half), "
                            "silent flagellin's role in the gut and immunity"),
}
# Long COVID or ME/CFS only as a setting, example or test case; networking grants
LEFT_OUT = {
    "101046041": "CoVICIS: COVID-19 variant surveillance; long COVID only as the setting of one reinfection question",
    "101178806": "AI4Deliberation: long COVID only as a topic of a deliberation pilot",
    "101079001": "BRAINN: twinning network on COVID-19 and the brain (networking and training, like EUROMENE)",
    "101106986": "MAHOD: data-analysis methods, tested on long COVID and narcolepsy data",
}
# Hits that are not about either disease (CFS as an abbreviation, "post-COVID" economy or education, post-infectious IBS ...)
NOT_ABOUT = set("""101060905 101051287 101040311 101096275 101095303 101113968 101081377 101178806 101177484 101177543
    101202847 101209539 101210204 101171856 101221279 768728 821926 835987 848228 101017857 964270 101007417
    101034321 101029512 101036038 101036006 101035820 249154 322693 260895 607652 655067 638898 655676 679068 844391
    886474 952376 101029972 101032906 275813 604168 604248 685844 725825 760779 769140 878000 946174 190167125
    101148781 101209410 101113131 101296177 101192581 101172825 101343622 101303128 101344053""".split()) - set(LEFT_OUT)


def load(prog):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, prog + ".zip")
    if not os.path.exists(path):
        urllib.request.urlretrieve(URL.format(prog), path)
    with zipfile.ZipFile(path) as z:
        csv.field_size_limit(10 ** 9)
        return list(csv.DictReader(io.TextIOWrapper(z.open("project.csv"), encoding="utf-8"), delimiter=";"))


def api_rows(have):
    """Horizon Europe projects from the latest API download of ../horizon_europe that the zip does not hold yet,
    in the shape of project.csv rows."""
    f = sorted(glob.glob(os.path.join(HERE, "..", "horizon_europe", "cache", "20??-??-??", "api_since_*.json")))
    rows = []
    for h in (json.load(open(f[-1])) if f else []):
        if h["id"] in have:
            continue
        scheme = [c["code"] for c in h.get("relations", {}).get("categories", [])
                  if c.get("attributes", {}).get("classification") == "projectFundingSchemeCategory"]
        rows.append({"id": h["id"], "acronym": h["acronym"], "title": h["title"], "keywords": h.get("keywords", ""),
                     "objective": h.get("objective", ""), "fundingScheme": (scheme or [""])[0],
                     "startDate": h["startDate"], "endDate": h["endDate"],
                     "ecMaxContribution": h.get("ecMaxContribution", "0")})
    return rows


def main():
    out, found = [], set()
    for prog, name in PROGRAMMES.items():
        R = load(prog)
        if prog == "HORIZON":
            R += api_rows({r["id"] for r in R})
        for r in R:
            if not SEARCH.search(" ".join([r["title"], r.get("keywords", ""), r["objective"]])) and r["id"] not in INCLUDE:
                continue
            found.add(r["id"])
            if r["id"] in INCLUDE:
                me, lc, why = INCLUDE[r["id"]]
                out.append({"id": r["id"], "acronym": r["acronym"], "programme": name, "scheme": r["fundingScheme"],
                            "start": r["startDate"], "end": r["endDate"],
                            "eu_contribution_eur": float(r["ecMaxContribution"].replace(",", ".")),
                            "share_mecfs": round(me, 4), "share_long_covid": round(lc, 4), "why": why,
                            "title": r["title"]})
            elif r["id"] not in LEFT_OUT and r["id"] not in NOT_ABOUT:
                print("not classified (check):", prog, r["id"], r["acronym"], r["title"][:80])
    missing = set(INCLUDE) - found
    if missing:
        print("in INCLUDE but not found:", missing)
    out.sort(key=lambda r: r["start"])
    path = os.path.join(HERE, f"eu_projects_{datetime.date.today()}.csv")
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader(); w.writerows(out)
    print("wrote", path, len(out), "projects")


if __name__ == "__main__":
    main()
