"""Fetch the trials for the FDA guidance study (protocol: README.md). Run from the repo root:
    python3 -I fda_guidance/fetch.py      -> fda_guidance/cache/trials_<date>.json.gz (not in git; about 5 minutes)
ClinicalTrials.gov, interventional, phase 1/2 to 3, drug / biological / genetic intervention, start 2006-01 to 2026-09.
"""
import concurrent.futures as cf, datetime, gzip, json, os, time, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__))
DATE = os.environ.get("PULL_DATE", datetime.date.today().isoformat())
API = "https://clinicaltrials.gov/api/v2/studies"
FIELDS = ("NCTId,BriefTitle,Condition,StartDate,Phase,LeadSponsorName,LeadSponsorClass,DesignPrimaryPurpose,"
          "ConditionMeshTerm,ConditionAncestorTerm,PrimaryOutcomeMeasure,PrimaryOutcomeTimeFrame,EnrollmentCount,LocationCountry")


def get(p):
    for i in range(7):
        try:
            return json.load(urllib.request.urlopen(API + "?" + urllib.parse.urlencode(p), timeout=120))
        except Exception as e:
            err = e; time.sleep(2 ** i)
    raise err


def quarter(a):
    y, q = a
    lo, hi = f"{y}-{3*q+1:02d}-01", f"{y}-{3*q+3:02d}-31" if q in (0, 3) else f"{y}-{3*q+3:02d}-30"
    out, tok = [], None
    while True:
        p = {"pageSize": 1000, "fields": FIELDS, "filter.advanced":
             f"AREA[StudyType]INTERVENTIONAL AND AREA[StartDate]RANGE[{lo},{hi}] AND (AREA[Phase]PHASE2 OR AREA[Phase]PHASE3)"
             " AND (AREA[InterventionType]DRUG OR AREA[InterventionType]BIOLOGICAL OR AREA[InterventionType]GENETIC)"}
        if tok: p["pageToken"] = tok
        d = get(p)
        for s in d["studies"]:
            s = s["protocolSection"] | s.get("derivedSection", {})
            b, de = s.get("conditionBrowseModule", {}), s.get("designModule", {})
            sp = s.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {})
            out.append(dict(id=s["identificationModule"]["nctId"], t=s["identificationModule"].get("briefTitle", ""),
                            c=s.get("conditionsModule", {}).get("conditions", []), d=s["statusModule"]["startDateStruct"]["date"],
                            p=de.get("phases", []), s=sp.get("name", ""), k=sp.get("class", ""),
                            pu=de.get("designInfo", {}).get("primaryPurpose", ""), n=de.get("enrollmentInfo", {}).get("count"),
                            m=[x["term"] for x in b.get("meshes", [])], a=[x["term"] for x in b.get("ancestors", [])],
                            us=any(l.get("country") == "United States" for l in s.get("contactsLocationsModule", {}).get("locations", [])),
                            o=" || ".join(o.get("measure", "") + " [" + o.get("timeFrame", "") + "]" for o in
                                          s.get("outcomesModule", {}).get("primaryOutcomes", []))[:3000]))
        tok = d.get("nextPageToken")
        if not tok: return out


if __name__ == "__main__":
    q = [(y, k) for y in range(2006, 2027) for k in range(4) if (y, k) <= (2026, 2)]
    L = []
    with cf.ThreadPoolExecutor(4) as ex:
        for r in ex.map(quarter, q): L += r
    os.makedirs(os.path.join(HERE, "cache"), exist_ok=True)
    with gzip.open(os.path.join(HERE, "cache", f"trials_{DATE}.json.gz"), "wt") as f: json.dump(L, f)
    print(len(L), "trials,", sum(r["k"] == "INDUSTRY" for r in L), "with a company as lead sponsor")
