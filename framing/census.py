"""Keyword census: label every paper that matches psychosomatic or rehab keywords; estimate the rest from the sample.

Design (two strata within each period). Psychosomatic/rehab papers are rare and almost all use one of the words
below, so in each period every paper whose title or abstract matches KEYWORDS is labelled (a full count, no
sampling error), and the papers that do not match are estimated from the random sample (frames_<date>.csv) that
falls outside the keyword set. In the random sample the keywords catch 115 of the 125 psychosomatic/rehab papers.
Estimate for a category in a period of N papers, K of them keyword papers:
    share = (keyword papers in the category + (N - K) * share among non-keyword sample papers) / N
and its 95% range comes only from the non-keyword part (Wilson interval, scaled by (N - K) / N).

Steps. `python3 -I framing/census.py batches` writes framing/cache/kbatch_XXX.json (50 unlabelled keyword papers
each, shuffled with seed 6418) for labelling. `python3 -I framing/census.py merge` reads the labels
(cache/labels/khaiku_*.json, kopus_*.json: frame plus activity_treatment), applies the activity rule, and writes
framing/census_frames_<date>.csv (one row per keyword paper per disease) and framing/census_estimates_<date>.csv
(per period and category: share, 95% range, total citations and citation-weighted share).
Records come from census_fetch.py (cache/all_papers.json).
"""
import collections, csv, datetime, glob, json, math, os, random, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "cache")
LAB = os.path.join(CACHE, "labels")
KEYWORDS = ["psychosomat", "psychogen", "psycholog", "psychotherap", r"somati[sz]", "somatic symptom", "functional somatic",
            "functional neurolog", "functional disorder", "bodily distress", "medically unexplained",
            r"persistent (physical|somatic) symptom", r"illness (belief|perception|representation|cognition)", "cognitive.behavio",
            r"\bCBT\b", "mindfulness", "acceptance and commitment", "neurasthen", "hysteri", "nocebo", "catastroph", "fear.avoid",
            "kinesiophob", "perfectionis", "neuroticism", "personality", "attribution", "symptom focus", "self.efficacy",
            "decondition", "recondition", "graded", "exercis", "physical training", "rehabilit", "physiotherap",
            "physical therap", "yoga", r"tai.?chi", "qigong", "pilates", "baduanjin", "walking", "aerobic", "resistance training",
            "lightning process", "amygdala", "mind.body", "pacing", "activity management"]
KW = re.compile("|".join(KEYWORDS), re.I)
FRAMES = ["psychosomatic", "mixed", "neutral", "unclear", "biomedical"]


def is_kw(rec):
    return bool(KW.search(rec["title"] + " " + rec["abstract"]))


def load_all():
    return json.load(open(os.path.join(CACHE, "all_papers.json")))


def sample_rows():
    return list(csv.DictReader(open(sorted(glob.glob(os.path.join(HERE, "frames_*.csv")))[-1])))


def batches():
    allp = load_all()
    labelled = {r["pmid"] for r in sample_rows()}
    todo = {}
    for key, recs in allp.items():
        for p, v in recs.items():
            if is_kw(v) and p not in labelled:
                todo[p] = {"pmid": p, "title": v["title"], "abstract": v["abstract"], "pubtypes": v["pubtypes"]}
    order = sorted(todo)
    random.Random(6418).shuffle(order)
    for fn in glob.glob(os.path.join(CACHE, "kbatch_*.json")):
        os.remove(fn)
    for b in range(0, len(order), 50):
        json.dump([todo[k] for k in order[b:b + 50]], open(os.path.join(CACHE, f"kbatch_{b // 50 + 1:03d}.json"), "w"),
                  indent=1, ensure_ascii=False)
    print(f"{len(order)} keyword papers to label in {(len(order) + 49) // 50} batches")


def wilson(k, n, z=1.96):
    if n == 0:
        return 0, 0
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, c - h), c + h


def merge():
    allp = load_all()
    rows = sample_rows()
    sample = {r["pmid"]: r for r in rows}
    cites = json.load(open(os.path.join(CACHE, "icite_all.json")))   # NIH iCite, pulled 2026-12-02
    labs = {}
    for who in ("khaiku", "kopus"):                     # Opus wins where both labelled a paper
        for fn in sorted(glob.glob(os.path.join(LAB, who + "_*.json"))):
            for l in json.load(open(fn)):
                labs[str(l["pmid"])] = {**l, "who": who[1:]}
    out, est = [], []
    for key, recs in allp.items():
        disease, stratum = key.split("|")
        N = int(next(r["stratum_papers"] for r in rows if r["disease"] == disease and r["stratum"] == stratum))
        kw = {p: v for p, v in recs.items() if is_kw(v)}
        counts = collections.Counter()
        for p, v in kw.items():
            if p in sample:                            # already labelled in the random sample (final labels)
                fr, act, src = sample[p]["frame"], sample[p].get("activity_treatment", ""), "sample"
            else:
                l = labs.get(p, {})
                fr, act, src = l.get("frame", ""), l.get("activity_treatment", ""), l.get("who", "")
                if act == "yes" and fr:
                    fr = "psychosomatic"               # the activity-as-treatment rule
            counts[fr] += 1
            out.append({"pmid": p, "disease": disease, "stratum": stratum, "title": v["title"], "frame": fr,
                        "activity_treatment": act, "label_source": src,
                        "haiku_frame": labs.get(p, {}).get("frame", "") if labs.get(p, {}).get("who") == "haiku" else "",
                        "reason": labs.get(p, {}).get("reason", "")})
        K = len(kw)
        # scale K to the PubMed count (a few records could not be downloaded)
        Kn = K * N / max(len(recs), 1)
        non = [r for r in rows if r["disease"] == disease and r["stratum"] == stratum and not is_kw(allp[key].get(r["pmid"], r_rec(r)))]
        # citations: keyword papers counted exactly; non-keyword papers by the citation-weighted share in the sample
        kw_lab = {p: o["frame"] for o in out if o["disease"] == disease and o["stratum"] == stratum for p in [o["pmid"]]}
        c_kw = collections.Counter()
        for p, fr in kw_lab.items():
            c_kw[fr] += cites.get(p, 0)
        c_non_total = sum(cites.get(p, 0) for p, v in recs.items() if not is_kw(v)) * N / max(len(recs), 1)
        c_total = sum(c_kw.values()) * N / max(len(recs), 1) + c_non_total
        s_non_c = sum(int(r["citations"]) for r in non) or 1
        for f in FRAMES:
            k_non = sum(1 for r in non if r["frame"] == f)
            p_non = k_non / len(non) if non else 0
            share = (counts[f] / max(K, 1) * Kn + p_non * (N - Kn)) / N
            lo, hi = wilson(k_non, len(non))
            lo_s = (counts[f] / max(K, 1) * Kn + lo * (N - Kn)) / N
            hi_s = (counts[f] / max(K, 1) * Kn + hi * (N - Kn)) / N
            pc_non = sum(int(r["citations"]) for r in non if r["frame"] == f) / s_non_c
            c_share = (c_kw[f] * N / max(len(recs), 1) + pc_non * c_non_total) / max(c_total, 1)
            est.append({"disease": disease, "stratum": stratum, "papers": N, "keyword_papers": K, "keyword_labelled": K - counts[""],
                        "non_keyword_sample": len(non), "frame": f, "keyword_count": counts[f], "share": round(share, 4),
                        "low95": round(lo_s, 4), "high95": round(hi_s, 4), "citations_total": round(c_total),
                        "citation_share": round(c_share, 4)})
    day = datetime.date.today()
    with open(os.path.join(HERE, f"census_frames_{day}.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    with open(os.path.join(HERE, f"census_estimates_{day}.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(est[0])); w.writeheader(); w.writerows(est)
    unl = sum(1 for o in out if not o["frame"])
    print(f"{len(out)} keyword rows, {unl} without a label yet")
    for e in est:
        if e["frame"] == "psychosomatic":
            print(f"{e['disease']:10s} {e['stratum']:10s} N={e['papers']:5d} K={e['keyword_papers']:4d} "
                  f"psychosomatic {e['share'] * 100:5.1f}% ({e['low95'] * 100:.1f}-{e['high95'] * 100:.1f})")


def r_rec(r):
    """A sample row as a record (title only) when its abstract is not in the download."""
    return {"title": r["title"], "abstract": ""}


if __name__ == "__main__":
    {"batches": batches, "merge": merge}[sys.argv[1]]()
