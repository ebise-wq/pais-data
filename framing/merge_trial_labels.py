"""Merge the frame labels of registered trials, and the design labels of sampled treatment papers.

Trials: reads framing/cache/labels/thaiku_XX.json (all 638 trials) and topus_XX.json (blind Opus check of
random batches, plus topus_rN.json, Opus relabelling Haiku's psychosomatic and mixed trials). Adds to
trials_frames_<date>.csv: excluded (2 off-topic trials), haiku_frame, haiku_reason, opus_frame, opus_reason, opus_check, frame (final: Opus
where it labelled the trial, else Haiku).
Papers: reads dhaiku_N.json and dopus_N.json and adds design, haiku_design, opus_design to frames_<date>.csv
(treatment papers only).
Prints agreement on the random checks. Run from repo root: python3 -I framing/merge_trial_labels.py
"""
import collections, csv, glob, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.join(HERE, "cache", "labels")
# Not about long COVID: matched only because "PASC" is also the acronym of a nerve block and a surgical checklist.
EXCLUDE = {"NCT07320833": "PASC nerve block (knee surgery)", "NCT07713147": "PASC patient safety checklist (surgery)"}
# Exercise or rehabilitation treatments that the labellers called biomedical because they adapt to post-exertional
# malaise or measure physical markers. Set to neutral by hand (2026-11-29, user's call): the treatment itself is
# exercise or rehab. Exercise used only as a test, or combined with a drug, device, supplement, heat or oxygen, stays.
TO_NEUTRAL = ["NCT04514705", "NCT05094622", "NCT05204511", "NCT05196529", "NCT05530317", "NCT05398692", "NCT05566483",
              "NCT05699538", "NCT05817032", "NCT05877534", "NCT05855356", "NCT06073002", "NCT06065033", "NCT06091384",
              "NCT06172803", "NCT06095297", "NCT06128941", "NCT06404047", "NCT06404060", "NCT07454395", "NCT07523113"]
FRAMES = {"biomedical", "psychosomatic", "mixed", "neutral", "unclear"}
DESIGNS = {"rct", "controlled", "uncontrolled", "protocol", "other"}


def load(pattern, key, field, allowed):
    out = {}
    for fn in sorted(glob.glob(os.path.join(LAB, pattern))):
        for l in json.load(open(fn)):
            if l[field] not in allowed:
                print("PROBLEM", os.path.basename(fn), l[key], l[field])
            l["check"] = "targeted" if "_r" in os.path.basename(fn) else "random"
            out[str(l[key])] = l
    return out


def agree(pairs, name):
    if not pairs:
        return
    n = len(pairs); po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in ca) / n / n
    print(f"{name}: agree on {po:.0%} of {n}, kappa {(po - pe) / (1 - pe):.2f}")
    print("  disagreements:", collections.Counter(f"{a}->{b}" for a, b in pairs if a != b).most_common(8))


def write(path, rows, cols):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)


def trials():
    path = sorted(glob.glob(os.path.join(HERE, "trials_frames_*.csv")))[-1]
    rows = list(csv.DictReader(open(path)))
    base = [c for c in rows[0] if c not in ("excluded", "override", "frame", "haiku_frame", "haiku_reason", "opus_frame", "opus_reason", "opus_check")]
    h = load("thaiku_*.json", "nct_id", "frame", FRAMES)
    o = load("topus_*.json", "nct_id", "frame", FRAMES)
    for r in rows:
        a, b = h.get(r["nct_id"], {}), o.get(r["nct_id"], {})
        r.update({"haiku_frame": a.get("frame", ""), "haiku_reason": a.get("reason", ""), "opus_frame": b.get("frame", ""),
                  "opus_reason": b.get("reason", ""), "opus_check": b.get("check", ""), "frame": b.get("frame") or a.get("frame", ""),
                  "excluded": EXCLUDE.get(r["nct_id"], ""), "override": ""})
        if r["nct_id"] in TO_NEUTRAL and r["frame"] != "neutral":
            r["override"] = f"{r['frame']} -> neutral (exercise or rehab treatment)"; r["frame"] = "neutral"
    write(path, rows, base + ["excluded", "frame", "override", "haiku_frame", "haiku_reason", "opus_frame", "opus_reason", "opus_check"])
    seen, pairs = set(), []
    for r in rows:
        if r["opus_check"] == "random" and r["haiku_frame"] and r["nct_id"] not in seen:
            seen.add(r["nct_id"]); pairs.append((r["haiku_frame"], r["opus_frame"]))
    agree(pairs, "Trial frame (random check)")
    tg = {r["nct_id"]: r for r in rows if r["opus_check"] == "targeted"}
    for a in ("psychosomatic", "mixed"):
        sub = [r for r in tg.values() if r["haiku_frame"] == a]
        if sub:
            print(f"  targeted, Haiku {a} ({len(sub)}): Opus " + ", ".join(f"{k} {v}" for k, v in collections.Counter(r["opus_frame"] for r in sub).most_common()))
    print("Missing Haiku labels:", sum(1 for r in rows if not r["haiku_frame"]))


def designs():
    path = sorted(glob.glob(os.path.join(HERE, "frames_*.csv")))[-1]
    rows = list(csv.DictReader(open(path)))
    cols = [c for c in rows[0] if c not in ("design", "haiku_design", "opus_design")]
    h = load("dhaiku_*.json", "pmid", "design", DESIGNS)
    o = load("dopus_*.json", "pmid", "design", DESIGNS)
    for r in rows:
        r["haiku_design"] = h.get(r["pmid"], {}).get("design", "")
        r["opus_design"] = o.get(r["pmid"], {}).get("design", "")
        r["design"] = (r["opus_design"] or r["haiku_design"]) if r["study_type"] == "treatment" else ""
    i = cols.index("frame") + 1
    write(path, rows, cols[:i] + ["design"] + cols[i:] + ["haiku_design", "opus_design"])
    agree([(r["haiku_design"], r["opus_design"]) for r in rows if r["haiku_design"] and r["opus_design"]], "Paper design (random check)")
    print("Treatment papers without a design label:", sum(1 for r in rows if r["study_type"] == "treatment" and not r["design"]))


trials()
designs()
