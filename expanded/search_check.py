"""Search check of rule 3 in diseases_more.py (precision and completeness), 2026-12-17.

The wider searches below were written down and committed before any of them was counted or sampled (except the
hypertensive heart disease, invasive Salmonella and presbyopia ones, counted once on 2026-12-17 before the rule existed;
see ../expanded/README.md).

Run from the repo root:
  python3 -I expanded/search_check.py --sample [--round2]   counts + random samples -> cache/, titles printed
  python3 -I expanded/search_check.py            samples + verdicts (VERDICTS below) -> search_checks_2026-12-17.csv

Labelling guide (fixed with the searches): "o" on topic = research on the condition itself (cause, mechanism, lab or
animal model, diagnosis, treatment, prevention aimed at it, epidemiology, burden, care, patients' experience);
"b" borderline = partly about it (a mixed group of conditions, or a closely related condition that GBD counts
elsewhere); "x" off topic = the condition only as context or time period ("during the COVID-19 pandemic"), another
condition with a similar name, or veterinary (farm and pet animals). Borderline counts half.
"""
import csv, json, os, random, secrets, sys, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from diseases import D
from diseases_more import M0 as M
from fetch import pubmed_count

ORIG = {r["disease"]: r["title_query"] for r in csv.DictReader(open(os.path.join(HERE, "..", "pubmed", "queries_2026-11-08.csv")))}
YRS = "2021:2025[edat]"
N = 25


def q(*terms):
    return " OR ".join(f'"{t}"[ti]' if " " in t or "-" in t or "'" in t else f"{t}[ti]" for t in terms)


# base search, wider search (None: none written; the check is then precision only)
CHECK = {
    # furthest above the trend (176 diseases, papers, default trend)
    "COVID-19": (M["COVID-19"]["pm"], M["COVID-19"]["pm"] + " OR coronavirus[ti] OR nCoV[ti]"),
    "Multiple sclerosis": (ORIG["Multiple sclerosis"], ORIG["Multiple sclerosis"] + " OR " +
        q("relapsing-remitting", "RRMS", "SPMS", "PPMS", "radiologically isolated syndrome", "demyelinating disease")),
    "Leprosy": (D["Leprosy"]["pm"], D["Leprosy"]["pm"] + " OR " +
        q("Hansen disease", "lepromatous", "erythema nodosum leprosum", "Mycobacterium lepromatosis")),
    "Breast cancer": (D["Breast cancer"]["pm"], D["Breast cancer"]["pm"] + " OR " +
        q("mammary carcinoma", "mammary tumor", "mammary tumors", "mammary tumour", "TNBC", "breast malignancy",
          "breast malignancies")),
    "Fatty liver disease (NAFLD/MASLD)": (D["Fatty liver disease (NAFLD/MASLD)"]["pm"],
        D["Fatty liver disease (NAFLD/MASLD)"]["pm"] + " OR " +
        q("hepatic steatosis", "liver steatosis", "metabolic dysfunction-associated")),
    "Melanoma": (D["Melanoma"]["pm"], D["Melanoma"]["pm"] + " OR " +
        q("melanocytic neoplasm", "melanocytic neoplasms", "melanocytic tumor", "melanocytic tumors", "melanocytic tumours")),
    "Infertility": (M["Infertility"]["pm"], M["Infertility"]["pm"] + " OR " +
        q("embryo transfer", "ovarian stimulation", "fertility treatment", "fertility treatments", "male factor",
          "azoospermia", "recurrent implantation failure", "poor ovarian response")),
    "Glaucoma": (D["Glaucoma"]["pm"], D["Glaucoma"]["pm"] + " OR " + q("ocular hypertension", "intraocular pressure")),
    # furthest below
    "Hypertensive heart disease": (M["Hypertensive heart disease"]["pm"],
        M["Hypertensive heart disease"]["pm"] + ' OR ((hypertensive[ti] OR hypertension[ti]) AND (' +
        q("left ventricular hypertrophy", "heart failure", "cardiac remodeling", "cardiac remodelling",
          "cardiac hypertrophy", "diastolic dysfunction") + ") NOT (" +
        q("pulmonary hypertension", "pulmonary arterial hypertension") + "))"),
    "Invasive non-typhoidal Salmonella": (M["Invasive non-typhoidal Salmonella"]["pm"],
        M["Invasive non-typhoidal Salmonella"]["pm"] + " OR ((" +
        q("non-typhoidal Salmonella", "nontyphoidal Salmonella", "non-typhoidal salmonellosis") +
        ") AND (invasive[ti] OR bacteremia[ti] OR bacteraemia[ti] OR bloodstream[ti] OR sepsis[ti] OR Africa*[ti] OR "
        "child*[ti] OR vaccine*[ti]))"),
    "Presbyopia": (M["Presbyopia"]["pm"], M["Presbyopia"]["pm"] + " OR " +
        q("near vision", "reading glasses", "near visual acuity")),
    "Sudden infant death syndrome": (M["Sudden infant death syndrome"]["pm"], M["Sudden infant death syndrome"]["pm"] +
        " OR " + q("SUDI", "SUID", "sudden unexplained infant death", "sudden unexplained infant deaths",
                   "sudden unexpected postnatal collapse", "sudden unexpected early neonatal death")),
    "Premenstrual syndrome": (M["Premenstrual syndrome"]["pm"], "premenstrual*[ti] OR PMDD[ti] OR PMS[ti]"),
    "Neonatal encephalopathy": (D["Neonatal encephalopathy"]["pm"], D["Neonatal encephalopathy"]["pm"] + " OR " +
        q("HIE", "asphyxiated neonates", "asphyxiated newborns", "asphyxiated infants", "perinatal hypoxia") +
        " OR (hypothermia[ti] AND (neonat*[ti] OR newborn*[ti]))"),
    "Acute glomerulonephritis": (M["Acute glomerulonephritis"]["pm"], M["Acute glomerulonephritis"]["pm"] +
        " OR (glomerulonephritis[ti] AND (streptococc*[ti] OR infection*[ti] OR infectious[ti] OR acute[ti])) OR " +
        q("acute nephritis", "nephritic syndrome")),
    "Pyoderma (impetigo, skin abscess)": (M["Pyoderma (impetigo, skin abscess)"]["pm"],
        M["Pyoderma (impetigo, skin abscess)"]["pm"] + " OR " +
        q("skin and soft tissue infection", "skin and soft tissue infections", "SSTI", "SSTIs",
          "bacterial skin infection", "bacterial skin infections")),
    # ME/CFS and the doubtful cases
    "ME/CFS": (ORIG["ME/CFS"], ORIG["ME/CFS"] + " OR " +
        q("post-viral fatigue syndrome", "postviral fatigue syndrome", "SEID", "CFS", "chronic fatigue")),
    "Tension-type headache": (D["Tension-type headache"]["pm"], D["Tension-type headache"]["pm"] +
        ' OR (headache*[ti] AND (tension[ti] OR "muscle contraction"[ti] OR pericranial[ti] OR myofascial[ti]))'),
    "Conduct disorder": (D["Conduct disorder"]["pm"], D["Conduct disorder"]["pm"] + " OR " +
        q("conduct problem", "conduct disorders", "conduct-disordered", "antisocial behavior", "antisocial behaviour",
          "callous-unemotional", "disruptive behavior", "disruptive behaviour")),
}

# verdicts per sample, one letter per title in sample order (o / b / x), filled in after reading the titles
VERDICTS = {
    "COVID-19": {"base_sample": "xxxooxxboxooooxobxooxoxoo"},
    "Multiple sclerosis": {"base_sample": "ooooooob" + "o" * 17},
    "Leprosy": {"base_sample": "o" * 25},
    "Breast cancer": {"base_sample": "o" * 25},
    "Fatty liver disease (NAFLD/MASLD)": {"base_sample": "o" * 25},
    "Melanoma": {"base_sample": "boooooooob" "oooxo" "oooxo" "ooboo"},
    "Infertility": {"base_sample": "oooooobooo" "ooooooooob" "booob"},
    "Glaucoma": {"base_sample": "oooob" + "o" * 20},
    "Hypertensive heart disease": {"base_sample": "o" * 23 + "bb", "added_sample": "oobooooooo" "boooxoooxo" "ooboo"},
    "Invasive non-typhoidal Salmonella": {"base_sample": "ooob" + "o" * 11 + "b" + "o" * 6 + "boo",
                                          "added_sample": "bbbooooobo" "bbbbbxbxob" "bboxo"},
    "Presbyopia": {"base_sample": "o" * 25},
    "Sudden infant death syndrome": {"base_sample": "ob" + "o" * 8 + "b" + "o" * 10 + "bxoo"},
    "Premenstrual syndrome": {"base_sample": "o" * 11 + "b" + "o" * 13},
    "Neonatal encephalopathy": {"base_sample": "o" * 25},
    "Acute glomerulonephritis": {"base_sample": "o" * 25, "added_sample": "bxobxboxox" "xoboxoboox" "xxoxx"},
    "Pyoderma (impetigo, skin abscess)": {"base_sample": "oxooxxxoxo" "bxboxxxxxo" "xxooo",
                                          "added_sample": "bbbbbbbbbb" "bbbxbbbbbx" "bxbbb"},
    "ME/CFS": {"base_sample": "o" * 10 + "bb" + "o" * 13},
    "Tension-type headache": {"base_sample": "ooooooooob" "oooobbbb" "ooooo" "bb"},
    "Conduct disorder": {"base_sample": "o" * 21 + "bb" + "oo", "added_sample": "xbbbobbbxb" "bbbbbbxxob" "obbox"},
}

# Round 2 (rule 3c): one fix for each search that failed precision in round 1, written before counting. COVID-19:
# most off-topic titles named the pandemic as a time or setting; pyoderma: non-infectious folliculitis, impetigo
# herpetiformis (a form of psoriasis) and dogs.
COVID_CTX = ("pandemic*[ti] OR lockdown*[ti] OR \"COVID-19 era\"[ti] OR \"COVID era\"[ti] OR \"COVID-19 outbreak\"[ti] OR "
             "\"COVID-19 crisis\"[ti] OR \"post-COVID-19 world\"[ti]")
PYO2 = ("(" + q("impetigo", "skin abscess", "skin abscesses", "cutaneous abscess", "cutaneous abscesses",
                "bacterial folliculitis", "staphylococcal folliculitis") +
        " OR furuncul*[ti] OR carbuncle*[ti] OR (pyoderma[ti] NOT gangrenosum[ti])) NOT (herpetiformis[ti] OR "
        "canine[ti] OR dog[ti] OR dogs[ti] OR \"impetigo-like\"[ti])")
CHECK2 = {
    "COVID-19": (f"({M['COVID-19']['pm']}) NOT ({COVID_CTX})",
                 f"({M['COVID-19']['pm']} OR coronavirus[ti] OR nCoV[ti]) NOT ({COVID_CTX})"),
    "Pyoderma (impetigo, skin abscess)": (PYO2, PYO2 + " OR " + q(
        "skin and soft tissue infection", "skin and soft tissue infections", "SSTI", "SSTIs",
        "bacterial skin infection", "bacterial skin infections")),
}
VERDICTS2 = {
    "COVID-19": {"base_sample": "xooxbooooboxoobooobxoboob"},
    "Pyoderma (impetigo, skin abscess)": {"base_sample": "xooxxxxbxobo" "xoooxbooobxbo",
                                          "added_sample": "bbbbbbbbbbxbbbbbbbbbbbbbb"},
}

E = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
SAMPLES = {1: os.path.join(HERE, "cache", "search_samples.json"), 2: os.path.join(HERE, "cache", "search_samples2.json")}


def get(url):
    for i in range(7):
        try:
            d = json.loads(urllib.request.urlopen(url, timeout=90).read().decode(), strict=False)
            if "error" in d or "ERROR" in d.get("esearchresult", {}):
                raise ValueError(str(d)[:200])
            return d
        except Exception:
            time.sleep(2 ** i)
    raise RuntimeError(url[:200])


def sample(term, rng):
    term = f"({term}) AND {YRS}"
    n = int(get(E + "esearch.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "term": term, "retmode": "json",
                                                               "retmax": 0}))["esearchresult"]["count"])
    picks = sorted(rng.sample(range(n), min(N, n)))
    parts = [(term, 0, n)]
    if n > 9999:   # PubMed pages only to 9,999: split into months; a pick's position is mapped into its month
        parts, start = [], 0
        for y in range(2021, 2026):
            for m in range(1, 13):
                t = f"({term}) AND {y}/{m:02d}[edat]"
                time.sleep(0.4)
                k = int(get(E + "esearch.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "term": t, "retmode": "json",
                                                                           "retmax": 0}))["esearchresult"]["count"])
                parts.append((t, start, k)); start += k
        picks = sorted(rng.sample(range(start), min(N, start)))
    ids = []
    for p in picks:
        t, s0, _ = next(x for x in parts if x[1] <= p < x[1] + x[2])
        time.sleep(0.4)
        ids += get(E + "esearch.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "term": t, "retmode": "json",
                                                                 "retmax": 1, "retstart": p - s0}))["esearchresult"]["idlist"]
    time.sleep(0.4)
    s = get(E + "esummary.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "id": ",".join(ids), "retmode": "json"}))
    return [(i, s["result"][i]["title"]) for i in ids]


def do_sample(rnd):
    seed = secrets.randbits(32)
    rng = random.Random(seed)
    out = {"seed": seed, "diseases": {}}
    for name, (base, wide) in (CHECK if rnd == 1 else CHECK2).items():
        nb = pubmed_count(f"({base}) AND {YRS}") / 5
        nw = pubmed_count(f"({wide}) AND {YRS}") / 5 if wide else None
        rec = {"base": base, "wide": wide, "base_per_year": nb, "wide_per_year": nw,
               "base_sample": sample(base, rng)}
        if nw and nw > 1.5 * nb:   # rule 3b: only when the wider search adds more than half again
            rec["added_sample"] = sample(f"({wide}) NOT ({base})", rng)
        out["diseases"][name] = rec
        json.dump(out, open(SAMPLES[rnd], "w"), indent=1)
        print(f"\n== {name}: base {nb:.1f}/yr, wider {nw:.1f}/yr ({nw / nb:.2f}x)", flush=True)
        for part in ("base_sample", "added_sample"):
            for k, (pmid, t) in enumerate(rec.get(part, []), 1):
                print(f"  {part[0]}{k:02d} {t[:120]}")


def write():
    rows, summ = [], []
    for rnd, verdicts in ((1, VERDICTS), (2, VERDICTS2)):
        if not os.path.exists(SAMPLES[rnd]):
            continue
        S = json.load(open(SAMPLES[rnd]))
        for name, rec in S["diseases"].items():
            res = {}
            for part in ("base_sample", "added_sample"):
                if part not in rec:
                    continue
                v = verdicts[name][part]
                assert len(v) == len(rec[part]), (name, part)
                res[part] = (v.count("o") + 0.5 * v.count("b")) / len(v)
                for (pmid, t), x in zip(rec[part], v):
                    rows.append([name, rnd, part.split("_")[0], pmid, t,
                                 {"o": "on topic", "b": "borderline", "x": "off topic"}[x]])
            summ.append([name, rnd, rec["base_per_year"], rec["wide_per_year"], round(res["base_sample"], 2),
                         "" if "added_sample" not in res else round(res["added_sample"], 2), rec["base"], rec["wide"],
                         S["seed"]])
    with open(os.path.join(HERE, "search_checks_2026-12-17.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["disease", "round", "base_per_year", "wider_per_year", "base_on_topic", "added_on_topic",
                    "base_search", "wider_search", "seed"])
        w.writerows(summ)
        w.writerow([])
        w.writerow(["disease", "round", "sample", "pmid", "title", "verdict"])
        w.writerows(rows)
    for s in summ:
        print(s[:6])


if __name__ == "__main__":
    if "--sample" in sys.argv:
        do_sample(2 if "--round2" in sys.argv else 1)
    else:
        write()
