"""Registered ME/CFS and long COVID trials (ClinicalTrials.gov, interventional, started 2020-2026) for frame labelling.

The same 662 trials as the trials chart (../clinicaltrials/sponsor_all_types_2026-11-26.csv). Full records are
fetched again by NCT ID for the text the labels need (summary, interventions, arms). Design comes straight
from the registry: allocation (randomised or not), intervention model, masking, phase.

Writes framing/trials_frames_<date>.csv (one row per trial per disease; the label columns are added later by
merge_trial_labels.py) and framing/cache/tbatch_XX.json (50 trials per batch, shuffled with seed 6418).
Run from repo root: python3 -I framing/trials_sample.py
"""
import csv, datetime, json, os, random, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
API = "https://clinicaltrials.gov/api/v2/studies"
SRC = os.path.join(HERE, "..", "clinicaltrials", "sponsor_all_types_2026-11-26.csv")


def get(params):
    for i in range(6):
        try:
            return json.load(urllib.request.urlopen(API + "?" + urllib.parse.urlencode(params), timeout=120))
        except Exception:
            time.sleep(2 ** i)
    raise RuntimeError("ClinicalTrials.gov did not answer")


def design(ps):
    d = ps.get("designModule", {}); di = d.get("designInfo", {})
    alloc, model = di.get("allocation", ""), di.get("interventionModel", "")
    arms = len(ps.get("armsInterventionsModule", {}).get("armGroups", []))
    if alloc == "RANDOMIZED":
        kind = "randomised"
    elif alloc == "NON_RANDOMIZED" and arms > 1:
        kind = "non-randomised, controlled"
    else:
        kind = "single group"
    return {"design": kind, "allocation": alloc, "model": model, "masking": di.get("maskingInfo", {}).get("masking", ""),
            "arms": arms, "phase": "|".join(d.get("phases", []))}


def main():
    src = list(csv.DictReader(open(SRC)))
    ids = sorted({r["nct_id"] for r in src})
    os.makedirs(CACHE, exist_ok=True)
    fn = os.path.join(CACHE, "trials_full.json")
    if os.path.exists(fn):
        studies = json.load(open(fn))
    else:
        studies = {}
        for i in range(0, len(ids), 100):
            for s in get({"filter.ids": ",".join(ids[i:i + 100]), "pageSize": 100})["studies"]:
                studies[s["protocolSection"]["identificationModule"]["nctId"]] = s
            time.sleep(0.3)
        json.dump(studies, open(fn, "w"))
    print(f"{len(studies)} of {len(ids)} trials fetched")
    rows, recs = [], {}
    for r in src:
        ps = studies[r["nct_id"]]["protocolSection"]
        aim = ps.get("armsInterventionsModule", {})
        rows.append({**{k: r[k] for k in ("disease", "nct_id", "start_year", "intervention_types", "lead_class", "title")},
                     **design(ps)})
        recs[r["nct_id"]] = {
            "nct_id": r["nct_id"], "title": ps["identificationModule"].get("officialTitle") or r["title"],
            "summary": ps.get("descriptionModule", {}).get("briefSummary", "")[:2500],
            "interventions": [f'{x.get("type", "")}: {x.get("name", "")}. {x.get("description", "")[:400]}' for x in aim.get("interventions", [])],
            "arms": [f'{x.get("label", "")} ({x.get("type", "")}): {x.get("description", "")[:300]}' for x in aim.get("armGroups", [])],
            "primary_outcomes": [x.get("measure", "") for x in ps.get("outcomesModule", {}).get("primaryOutcomes", [])][:5]}
    order = sorted(recs)
    random.Random(6418).shuffle(order)
    for b in range(0, len(order), 50):
        json.dump([recs[k] for k in order[b:b + 50]], open(os.path.join(CACHE, f"tbatch_{b // 50 + 1:02d}.json"), "w"), indent=1, ensure_ascii=False)
    out = os.path.join(HERE, f"trials_frames_{datetime.date.today()}.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    print(f"{len(rows)} rows ({len(recs)} trials) -> {out}; {(len(order) + 49) // 50} batches")


main()
