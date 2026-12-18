"""Drug/biologic trials by sponsor type: long COVID, ME/CFS and diseases with 10-30M DALYs.

Sponsor type comes from ClinicalTrials.gov's lead sponsor class. INDUSTRY = commercial.
Every other class (OTHER = universities, hospitals, charities; NIH; FED; OTHER_GOV; NETWORK;
INDIV; UNKNOWN) = non-commercial. We also record whether a non-commercial trial lists an
industry collaborator (often a company that supplies the drug or money).

Trial selection matches the earlier work:
- Long COVID, ME/CFS, schizophrenia, epilepsy: the NCT IDs in nct_ids_2026-11-08.json
  (same selection as drug_trials_per_year.py and the long COVID chart).
- The other 22 comparators: expanded/diseases.py query and condition regex, as in expanded/fetch.py.
- Drug/biologic = interventional with a DRUG, BIOLOGICAL or GENETIC intervention. Start years 2020-2026.

Comparators = causes in expanded/burden_vs_research_expanded_2021-2025.csv with 10-30M DALYs (GBD 2023).
That was the pull of 25 Nov 2026 (sponsor_trials_2026-11-25.csv), still the input of the per-year drug trial charts:
    python3 -I clinicaltrials/sponsor_class.py --first-120

Default since 2026-12-18 (the site's switch to 176 diseases; user's go-ahead): the comparison chart uses the same
trials as the 176-disease page, for every row alike.
- Comparators: the 173 diseases with 10-30M DALYs (GBD 2023, expanded/counts_all_2026-12-17.csv, minus the 3 the match check left out), except measles,
  whose trial search failed the check (25). Plus all ME/CFS and long COVID (incl. post-COVID ME), as on that page.
- Trials: the ones counted there (expanded/build_data.py trial_weights: the checked searches, interventional, start
  2021-2025, cached from the 2026-12-17 pull), each with its weight (1 if the brief title names the disease, else the
  share of its listed conditions that match). Their sponsors and interventions are fetched again by NCT id.
- Drug/biologic: a DRUG, BIOLOGICAL or GENETIC intervention, as before.
    python3 -I clinicaltrials/sponsor_class.py
Writes clinicaltrials/sponsor_trials_<date>.csv (one row per trial per disease; the 176 version has a weight column).
"""
import csv, datetime, json, os, re, sys, time, urllib.parse, urllib.request
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "expanded"))
from diseases import D

API = "https://clinicaltrials.gov/api/v2/studies"
FIELDS = ("NCTId,BriefTitle,Condition,StudyType,StartDate,InterventionType,Phase,"
          "LeadSponsorName,LeadSponsorClass,CollaboratorName,CollaboratorClass")
DRUG = {"DRUG", "BIOLOGICAL", "GENETIC"}
YEARS = range(2020, 2027)
CACHE = os.path.join(ROOT, "clinicaltrials", "cache_sponsor")
# Manual corrections where the registry's lead sponsor hides the company that runs and funds the trial.
OVERRIDES = {
    # CT38 (Cortene Inc.). Registry lead sponsor is the site PI (Lucinda Bateman, class OTHER), no company
    # listed. Cortene developed CT38 and funded the trial (Health Rising, 3 Sep 2021). Started 2018.
    "NCT03613129": {"lead_sponsor": "Cortene Inc. (registry: Lucinda Bateman, MD)", "lead_class": "INDUSTRY"},
}


def get(params):
    err = None
    for i in range(6):
        try:
            return json.load(urllib.request.urlopen(API + "?" + urllib.parse.urlencode(params), timeout=120))
        except Exception as e:
            err = e; time.sleep(2 ** i)
    raise err


def cached(name, fn):
    path = os.path.join(CACHE, re.sub(r"\W+", "_", name) + ".json")
    if os.path.exists(path):
        return json.load(open(path))
    out = fn()
    os.makedirs(CACHE, exist_ok=True)
    json.dump(out, open(path, "w"))
    return out


def by_ids(ids):
    out = []
    for i in range(0, len(ids), 100):
        out += get({"filter.ids": ",".join(ids[i:i + 100]), "fields": FIELDS, "pageSize": 100})["studies"]
        time.sleep(0.2)
    return out


def by_query(cond):
    out, tok = [], None
    while True:
        p = {"query.cond": cond, "pageSize": 1000, "fields": FIELDS,
             "filter.advanced": "AREA[StudyType]INTERVENTIONAL AND AREA[StartDate]RANGE[2020-01-01,2026-12-31]"}
        if tok:
            p["pageToken"] = tok
        d = get(p); out += d.get("studies", []); tok = d.get("nextPageToken")
        if not tok:
            return out


def keep(ps, spec):  # same rule as expanded/fetch.py
    inc = re.compile(spec["inc"], re.I); exc = re.compile(spec["exc"], re.I) if spec["exc"] else None
    hits = [c for c in ps.get("conditionsModule", {}).get("conditions", []) if inc.search(c)]
    if not hits:
        return False
    title = ps["identificationModule"].get("briefTitle", "")
    return not (exc and all(exc.search(c) for c in hits) and not inc.search(title))


def row(disease, group, dalys, ps):
    sp = ps.get("sponsorCollaboratorsModule", {})
    lead = dict(sp.get("leadSponsor", {}))
    nct = ps["identificationModule"]["nctId"]
    if nct in OVERRIDES:
        lead.update(name=OVERRIDES[nct]["lead_sponsor"], **{"class": OVERRIDES[nct]["lead_class"]})
    collab = sp.get("collaborators", [])
    return {"disease": disease, "group": group, "dalys": dalys,
            "nct_id": ps["identificationModule"]["nctId"],
            "start_year": int(ps["statusModule"]["startDateStruct"]["date"][:4]),
            "lead_sponsor": lead.get("name", ""), "lead_class": lead.get("class", ""),
            "commercial": int(lead.get("class") == "INDUSTRY"),
            "industry_collaborator": int(any(c.get("class") == "INDUSTRY" for c in collab)),
            "phases": "|".join(ps.get("designModule", {}).get("phases", [])),
            "title": ps["identificationModule"].get("briefTitle", "")}


def is_drug(ps):
    if ps.get("designModule", {}).get("studyType") != "INTERVENTIONAL":
        return False
    it = {x.get("type") for x in ps.get("armsInterventionsModule", {}).get("interventions", [])}
    sd = ps.get("statusModule", {}).get("startDateStruct", {}).get("date", "")
    return bool(it & DRUG) and sd and int(sd[:4]) in YEARS


def site_176():
    """The comparison with the 176-disease page's trials (default since 2026-12-18)."""
    import build_data as B
    S = B.diseases()
    dal = {r["disease"]: float(r["dalys_2023"]) for r in csv.DictReader(open(os.path.join(ROOT, "expanded",
                                                                                         "counts_all_2026-12-17.csv")))}
    G = {lab: d for lab, _, (d, lo, hi) in B.GROUPS}
    jobs = [("Long COVID", "Long COVID", G["Long COVID, incl. post-COVID ME"],
             B.trial_weights("Long COVID", B.T.orig("Long COVID"))),
            ("ME/CFS", "ME/CFS", G["All ME/CFS (classic + post-COVID)"], B.trial_weights("ME/CFS", B.T.orig("ME/CFS")))]
    excl = set(json.load(open(B.CORR))["exclude"])   # match check rule 7: left out of the scatterplot too
    for lab, sp in S.items():
        if 10e6 <= dal[lab] <= 30e6 and lab not in B.TRIALS_NONE and lab not in excl:
            jobs.append((lab, sp["group"] or "", dal[lab],
                         B.trial_weights(sp.get("src", lab), sp["tr"], wide=lab in B.TRIALS_WIDE)))
    groups = {r["label"]: r["cat"] for r in json.load(open(os.path.join(ROOT, "expanded", "burden_interactive_2021-2025.json")))["rows"]}
    today = str(datetime.date.today())
    rows = []
    for name, group, dalys, W in jobs:
        S2 = cached(f"site176_{today}_{name}", lambda: by_ids(sorted(W)))
        K = [s["protocolSection"] for s in S2]
        R = []
        for ps in K:
            if not is_drug(ps):
                continue
            nct = ps["identificationModule"]["nctId"]
            r = row(name, group or groups.get(name, ""), int(dalys), ps)
            r["start_year"] = W[nct][0]   # the year the page counted it in (same start date, pulled a day earlier)
            r["weight"] = round(W[nct][1], 4)
            R.append(r)
        rows += R
        miss = len(W) - len(K)
        print(f"{name:32s} trials {len(W):5d} (refetched {len(K)}{', missing ' + str(miss) if miss else ''})  "
              f"drug {len(R):5d}  weighted {sum(r['weight'] for r in R):7.1f}  commercial "
              f"{sum(r['weight'] for r in R if r['commercial']):7.1f}", flush=True)
    out = os.path.join(ROOT, "clinicaltrials", f"sponsor_trials_{today}.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("wrote", out, len(rows))


def first_120():
    """The pull of 25 Nov 2026: comparators from the first 120 diseases, the searches of that time."""
    ids = json.load(open(os.path.join(ROOT, "clinicaltrials", "nct_ids_2026-11-08.json")))
    burden = {r["label"]: r for r in csv.DictReader(open(os.path.join(ROOT, "expanded",
              "burden_vs_research_expanded_2021-2025.csv")))}
    model = {r["label"]: r for r in csv.DictReader(open(os.path.join(ROOT, "analysis", "plot_data_2021-2025.csv")))}
    comps = [r for r in burden.values() if 10e6 <= float(r["dalys"]) <= 30e6]
    jobs = [("Long COVID", "Long COVID", model["Long COVID, incl. post-COVID ME"]["dalys"], "ids", "Long COVID"),
            ("ME/CFS", "ME/CFS", model["All ME/CFS (classic + post-COVID)"]["dalys"], "ids", "ME/CFS")]
    for r in comps:
        src = ("ids", r["label"]) if r["label"] in ids else ("query", r["label"])
        jobs.append((r["label"], r["group"], r["dalys"], *src))
    rows = []
    for name, group, dalys, how, key in jobs:
        if how == "ids":
            S = cached(name, lambda: by_ids(ids[key]))
            K = [s["protocolSection"] for s in S]
        else:
            S = cached(name, lambda: by_query(D[key]["cond"]))
            K = [s["protocolSection"] for s in S if keep(s["protocolSection"], D[key])]
        R = [row(name, group, dalys, ps) for ps in K if is_drug(ps)]
        rows += R
        n = [r for r in R if 2021 <= r["start_year"] <= 2025]
        print(f"{name:32s} drug trials 2021-25: {len(n):5d}  commercial {sum(r['commercial'] for r in n):5d}", flush=True)
    out = os.path.join(ROOT, "clinicaltrials", f"sponsor_trials_{datetime.date.today()}.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)
    print("wrote", out, len(rows))


if __name__ == "__main__":
    first_120() if "--first-120" in sys.argv else site_176()
