"""Merge the Haiku and Opus labels into frames_<date>.csv and measure how well they agree.

Reads framing/cache/labels/haiku_XX.json (all papers) and opus_XX.json (the blind check batches), checks
every label against the codebook's allowed values, and adds columns to the table:
  haiku_type, haiku_frame, haiku_conf, haiku_reason, opus_type, opus_frame, opus_reason (check batches only),
  opus_check ("random": one of the 4 random check batches; "targeted": Haiku said psychosomatic or mixed),
  citations (NIH iCite, 2026-11-29), study_type, frame (final: Opus where it labelled the paper, else Haiku).
Prints agreement (share and Cohen's kappa) on the random check only, a confusion table, the disagreements,
and how often Opus kept Haiku's label in the targeted check.
Run from repo root: python3 -I framing/merge_labels.py
"""
import collections, csv, glob, json, os, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
LAB = os.path.join(HERE, "cache", "labels")
TYPES = {"epidemiological", "biological", "treatment", "clinical", "psychological", "qualitative", "review_opinion", "other"}
FRAMES = {"biomedical", "psychosomatic", "mixed", "neutral", "unclear"}
CONFS = {"high", "medium", "low"}
TABLE = sorted(glob.glob(os.path.join(HERE, "frames_*.csv")))[-1]
BASE = ["pmid", "disease", "stratum", "stratum_papers", "year", "title", "journal", "pubtypes", "has_abstract", "citations"]
ICITE = os.path.join(HERE, "cache", "icite.json")


def citations(pmids):
    """Citation counts from NIH iCite (cached; pulled 2026-11-29)."""
    if not os.path.exists(ICITE):
        out = {}
        for i in range(0, len(pmids), 200):
            url = "https://icite.od.nih.gov/api/pubs?fl=pmid,citation_count&pmids=" + ",".join(pmids[i:i + 200])
            for p in json.load(urllib.request.urlopen(url, timeout=60))["data"]:
                out[str(p["pmid"])] = p
        json.dump(out, open(ICITE, "w"))
    return {k: v.get("citation_count") or 0 for k, v in json.load(open(ICITE)).items()}


def load(who):
    out, bad = {}, []
    for fn in sorted(glob.glob(os.path.join(LAB, f"{who}_*.json"))):
        batch = json.load(open(os.path.join(HERE, "cache", "batch_" + fn[-7:-5] + ".json")))
        labs = json.load(open(fn))
        ids = [p["pmid"] for p in batch]
        if sorted(l["pmid"] for l in labs) != sorted(ids):
            bad.append(f"{os.path.basename(fn)}: pmids differ from the batch")
        for l in labs:
            if l["study_type"] not in TYPES or l["frame"] not in FRAMES or l.get("confidence") not in CONFS:
                bad.append(f"{os.path.basename(fn)} {l['pmid']}: {l['study_type']}/{l['frame']}/{l.get('confidence')}")
            l["check"] = "targeted" if "_r" in os.path.basename(fn) else "random"
            out[str(l["pmid"])] = l
    return out, bad



def activity_labels():
    """Activity-as-treatment decisions (cache/labels/ahaiku_*.json for all candidates, aopus_*.json for the blind
    Opus check; Opus wins where both exist). Candidates were picked by keyword; others count as "no"."""
    out = {}
    for who in ("ahaiku", "aopus"):
        for fn in sorted(glob.glob(os.path.join(LAB, who + "_*.json"))):
            for l in json.load(open(fn)):
                out[str(l["id"])] = {**l, "who": who[1:]}
    return out

def kappa(pairs):
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


def main():
    haiku, bh = load("haiku")
    opus, bo = load("opus")
    for b in bh + bo:
        print("PROBLEM", b)
    rows = list(csv.DictReader(open(TABLE)))
    act = activity_labels()
    cit = citations([r["pmid"] for r in rows])
    for r in rows:
        r["citations"] = cit.get(r["pmid"], 0)
    missing = [r["pmid"] for r in rows if r["pmid"] not in haiku]
    if missing:
        print(f"{len(missing)} papers have no Haiku label yet", file=sys.stderr)
    for r in rows:
        h, o = haiku.get(r["pmid"], {}), opus.get(r["pmid"], {})
        r.update({"haiku_type": h.get("study_type", ""), "haiku_frame": h.get("frame", ""), "haiku_conf": h.get("confidence", ""),
                  "haiku_reason": h.get("reason", ""), "opus_type": o.get("study_type", ""), "opus_frame": o.get("frame", ""),
                  "opus_reason": o.get("reason", ""), "opus_check": o.get("check", "")})
        r["study_type"] = o.get("study_type") or h.get("study_type", "")
        r["frame"] = o.get("frame") or h.get("frame", "")
        a = act.get(r["pmid"], {})
        r["activity_treatment"] = a.get("activity_treatment", "")
        r["override"] = ""
        if r["activity_treatment"] == "yes" and r["frame"] != "psychosomatic":
            r["override"] = f"{r['frame']} -> psychosomatic (activity as treatment)"; r["frame"] = "psychosomatic"
    cols = BASE + ["study_type", "frame", "override", "activity_treatment", "haiku_type", "haiku_frame", "haiku_conf", "haiku_reason", "opus_type", "opus_frame", "opus_reason", "opus_check"]
    with open(TABLE, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader(); w.writerows(rows)

    both = [r for r in rows if r["opus_check"] == "random" and r["haiku_frame"]]
    if not both:
        return
    for key, name in (("frame", "Frame"), ("type", "Study type")):
        po, k = kappa([(r["haiku_" + key], r["opus_" + key]) for r in both])
        print(f"{name}: Haiku and Opus agree on {po:.0%} of {len(both)} papers, kappa {k:.2f}")
    fr = sorted(FRAMES)
    print("\nFrame (rows Haiku, columns Opus)\n" + " " * 14 + "".join(f"{c[:8]:>9s}" for c in fr))
    for a in fr:
        print(f"{a:14s}" + "".join(f"{sum(1 for r in both if r['haiku_frame'] == a and r['opus_frame'] == b):9d}" for b in fr))
    # psychosomatic vs not, the comparison that matters most
    ps = [(r["haiku_frame"] == "psychosomatic", r["opus_frame"] == "psychosomatic") for r in both]
    print(f"\nPsychosomatic: Opus {sum(b for _, b in ps)}, Haiku {sum(a for a, _ in ps)}, both {sum(a and b for a, b in ps)}")
    print("\nFrame disagreements:")
    for r in both:
        if r["haiku_frame"] != r["opus_frame"]:
            print(f"{r['pmid']:>9s} {r['haiku_frame']:>13s} -> {r['opus_frame']:13s} {r['title'][:90]}\n{'':10s}H: {r['haiku_reason']}\n{'':10s}O: {r['opus_reason']}")


main()


tg = [r for r in csv.DictReader(open(TABLE)) if r["opus_check"] == "targeted"]
if tg:
    print(f"\nTargeted check of {len(tg)} papers Haiku called psychosomatic or mixed:")
    for a in ("psychosomatic", "mixed"):
        sub = [r for r in tg if r["haiku_frame"] == a]
        print(f"  Haiku {a} ({len(sub)}): Opus " + ", ".join(f"{k} {v}" for k, v in collections.Counter(r["opus_frame"] for r in sub).most_common()))
