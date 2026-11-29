"""Registered ME/CFS and long COVID trials for frame labelling, from ClinicalTrials.gov and ISRCTN.

1. The 2020-2026 trials of the trials chart (../clinicaltrials/sponsor_all_types_2026-11-26.csv, 638 trials).
   Batches tbatch_01..13 (shuffled with seed 6418).
2. ME/CFS interventional trials on ClinicalTrials.gov that started before 2020 (from the ME/CFS NCT IDs in
   ../clinicaltrials/nct_ids_2026-11-08.json, same condition rule as the trials chart).
3. ISRCTN (www.isrctn.com API, pulled 2026-11-29): ME/CFS trials of any year and long COVID trials started
   2020-2026, interventional, whose title, scientific title or condition matches the same condition patterns as
   ../clinicaltrials/fetch_counts.py. Trials that list a ClinicalTrials.gov number already in the set are left out.
   Many UK and some Dutch trials are registered only here.
Parts 2 and 3 go in batches tbatch_e1.. so the labels of part 1 stay valid.

Design comes from the registry (randomised or not, arms, masking, phase). Full records are cached in cache/.
Writes framing/trials_frames_<date>.csv (one row per trial per disease; labels are added by
merge_trial_labels.py). Run from repo root: python3 -I framing/trials_sample.py
"""
import csv, datetime, json, os, random, re, sys, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
API = "https://clinicaltrials.gov/api/v2/studies"
ISRCTN = "https://www.isrctn.com/api/query/format/default"
NS = "{http://www.67bricks.com/isrctn}"
SRC = os.path.join(HERE, "..", "clinicaltrials", "sponsor_all_types_2026-11-26.csv")
IDS = os.path.join(HERE, "..", "clinicaltrials", "nct_ids_2026-11-08.json")
PAT = {"ME/CFS": re.compile(r"chronic fatigue syndrome|myalgic|ME/CFS|CFS/ME|\bCFS\b|systemic exertion intolerance", re.I),
       "Long COVID": re.compile(r"long.?covid|post.?acute (sequelae|covid)|\bPASC\b|post.?covid|post.?acute.{0,20}(sars|covid)|"
                                r"long.?haul|persistent covid|chronic covid|sequelae of (covid|sars)|covid.?19 sequelae|post.?sars.?cov", re.I)}
QUERIES = {"ME/CFS": ["chronic fatigue syndrome", "myalgic encephalomyelitis", "ME/CFS", "CFS/ME"],
           "Long COVID": ['"long covid"', '"post-COVID"', '"post COVID-19 condition"', '"post-COVID-19"', '"post-acute COVID"',
                          '"PASC"', '"long-haul"', '"post-acute sequelae"', '"persistent COVID"']}
COLS = ["registry", "disease", "nct_id", "start_year", "intervention_types", "lead_class", "title", "design", "allocation",
        "model", "masking", "arms", "phase"]


def fetch(url, tries=6):
    for i in range(tries):
        try:
            return urllib.request.urlopen(url, timeout=180).read()
        except Exception:
            time.sleep(2 ** i)
    raise RuntimeError("no answer from " + url[:60])


def cached(name, fn):
    path = os.path.join(CACHE, name)
    if not os.path.exists(path):
        json.dump(fn(), open(path, "w"))
    return json.load(open(path))


def ctg_by_ids(ids):
    out = {}
    for i in range(0, len(ids), 100):
        js = json.loads(fetch(API + "?" + urllib.parse.urlencode({"filter.ids": ",".join(ids[i:i + 100]), "pageSize": 100})))
        for s in js["studies"]:
            out[s["protocolSection"]["identificationModule"]["nctId"]] = s
        time.sleep(0.3)
    return out


def ctg_row(disease, ps, title=None):
    d = ps.get("designModule", {}); di = d.get("designInfo", {}); aim = ps.get("armsInterventionsModule", {})
    alloc, arms = di.get("allocation", ""), len(aim.get("armGroups", []))
    kind = "randomised" if alloc == "RANDOMIZED" else "non-randomised, controlled" if alloc == "NON_RANDOMIZED" and arms > 1 else "single group"
    row = {"registry": "ClinicalTrials.gov", "disease": disease, "nct_id": ps["identificationModule"]["nctId"],
           "start_year": ps.get("statusModule", {}).get("startDateStruct", {}).get("date", "")[:4],
           "intervention_types": "|".join(sorted({x.get("type", "") for x in aim.get("interventions", [])})),
           "lead_class": ps.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("class", ""),
           "title": title or ps["identificationModule"].get("briefTitle", ""), "design": kind, "allocation": alloc,
           "model": di.get("interventionModel", ""), "masking": di.get("maskingInfo", {}).get("masking", ""), "arms": arms,
           "phase": "|".join(d.get("phases", []))}
    rec = {"nct_id": row["nct_id"], "title": ps["identificationModule"].get("officialTitle") or row["title"],
           "summary": ps.get("descriptionModule", {}).get("briefSummary", "")[:2500],
           "interventions": [f'{x.get("type", "")}: {x.get("name", "")}. {x.get("description", "")[:400]}' for x in aim.get("interventions", [])],
           "arms": [f'{x.get("label", "")} ({x.get("type", "")}): {x.get("description", "")[:300]}' for x in aim.get("armGroups", [])],
           "primary_outcomes": [x.get("measure", "") for x in ps.get("outcomesModule", {}).get("primaryOutcomes", [])][:5]}
    return row, rec


def isrctn_download(disease):
    out = {}
    for q in QUERIES[disease]:
        root = ET.fromstring(fetch(ISRCTN + "?" + urllib.parse.urlencode({"q": q, "limit": 1000})))
        for f in root.findall(NS + "fullTrial"):
            out[f.find(NS + "trial").findtext(NS + "isrctn")] = ET.tostring(f, encoding="unicode")
    return out


def txt(t, path):
    e = t.find(path)
    return " ".join(e.itertext()).strip() if e is not None else ""


def isrctn_row(disease, iid, xml):
    t = ET.fromstring(xml).find(NS + "trial")
    title = txt(t, f"{NS}trialDescription/{NS}title"); sci = txt(t, f"{NS}trialDescription/{NS}scientificTitle")
    cond = " ".join(" ".join(c.itertext()) for c in t.iter(NS + "condition"))
    if not PAT[disease].search(" ".join([title, sci, cond])) or txt(t, f"{NS}trialDesign/{NS}primaryStudyDesign") != "Interventional":
        return None, None, ""
    td = f"{NS}trialDesign/{NS}interventionalTrialDesign/"
    alloc = txt(t, td + f"{NS}allocation") or txt(t, f"{NS}trialDesign/{NS}secondaryStudyDesign")
    sd = txt(t, f"{NS}trialDesign/{NS}studyDesign")
    if re.search(r"non.?randomi", alloc, re.I):
        kind = "non-randomised, controlled" if re.search(r"control", sd, re.I) else "single group"
    elif re.search(r"randomi", alloc, re.I):
        kind = "randomised"
    else:
        kind = "single group"
    start = txt(t, f"{NS}trialDesign/{NS}overallStartDate") or txt(t, f"{NS}participants/{NS}recruitmentStart")
    ivs = list(t.iter(NS + "intervention"))
    row = {"registry": "ISRCTN", "disease": disease, "nct_id": "ISRCTN" + iid, "start_year": start[:4],
           "intervention_types": "|".join(sorted({txt(i, NS + "interventionType") for i in ivs} - {""})),
           "lead_class": "INDUSTRY" if "Commercial" == txt(t, f".//{NS}commercialStatus") else "OTHER",
           "title": title, "design": kind, "allocation": alloc, "model": txt(t, td + f"{NS}assignment"),
           "masking": txt(t, td + f"{NS}masking"), "arms": "", "phase": " ".join(txt(i, NS + "phase") for i in ivs)}
    rec = {"nct_id": row["nct_id"], "title": sci or title,
           "summary": (txt(t, f"{NS}trialDescription/{NS}plainEnglishSummary") or txt(t, f"{NS}trialDescription/{NS}studyHypothesis"))[:2500],
           "interventions": [f'{txt(i, NS + "interventionType")}: {txt(i, NS + "description")[:500]}' for i in ivs],
           "arms": [], "primary_outcomes": [txt(o, NS + "variable") for o in t.iter(NS + "primaryOutcome")][:5]}
    return row, rec, txt(t, f"{NS}externalRefs/{NS}clinicalTrialsGovNumber")


def main():
    os.makedirs(CACHE, exist_ok=True)
    src = list(csv.DictReader(open(SRC)))
    studies = cached("trials_full.json", lambda: ctg_by_ids(sorted({r["nct_id"] for r in src})))
    rows, recs = [], {}
    for r in src:
        row, rec = ctg_row(r["disease"], studies[r["nct_id"]]["protocolSection"], r["title"])
        row.update({k: r[k] for k in ("start_year", "intervention_types", "lead_class")})
        rows.append(row); recs[r["nct_id"]] = rec
    order = sorted(recs)
    random.Random(6418).shuffle(order)
    for b in range(0, len(order), 50):
        json.dump([recs[k] for k in order[b:b + 50]], open(os.path.join(CACHE, f"tbatch_{b // 50 + 1:02d}.json"), "w"), indent=1, ensure_ascii=False)

    extra = {}
    ids = json.load(open(IDS))
    me = cached("mecfs_all.json", lambda: ctg_by_ids(ids["ME/CFS"]))
    for nct, s in me.items():
        ps = s["protocolSection"]; y = ps.get("statusModule", {}).get("startDateStruct", {}).get("date", "")[:4]
        if ps.get("designModule", {}).get("studyType") == "INTERVENTIONAL" and y and int(y) < 2020:
            row, rec = ctg_row("ME/CFS", ps); rows.append(row); extra[nct] = rec
    known = set(ids["ME/CFS"]) | set(ids["Long COVID"]) | {r["nct_id"] for r in rows}
    for disease, fn in (("ME/CFS", "isrctn_raw.json"), ("Long COVID", "isrctn_lc_raw.json")):
        raw = cached(fn, lambda: isrctn_download(disease))
        for iid, xml in raw.items():
            row, rec, nct = isrctn_row(disease, iid, xml)
            if row is None or (nct and nct in known) or not row["start_year"]:
                continue
            if disease == "Long COVID" and not 2020 <= int(row["start_year"]) <= 2026:
                continue
            rows.append(row); extra[row["nct_id"]] = rec
    order = sorted(extra)
    random.Random(6418).shuffle(order)
    for b in range(0, len(order), 50):
        json.dump([extra[k] for k in order[b:b + 50]], open(os.path.join(CACHE, f"tbatch_e{b // 50 + 1}.json"), "w"), indent=1, ensure_ascii=False)
    out = os.path.join(HERE, f"trials_frames_{datetime.date.today()}.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} rows: {len(recs)} trials 2020-2026 (tbatch_01..), {len(extra)} added (tbatch_e1..) -> {out}")


main()
