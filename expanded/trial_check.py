"""Trials search check (user's request, 2026-12-17). Written down and committed before any of its counts or samples.

The papers searches were checked by search_check.py (rule 3 in diseases_more.py). This does the same for the
ClinicalTrials.gov searches, with the same steps and thresholds:

Which diseases: the 8 furthest below and the 8 furthest above the trials trend (176 diseases, after the papers check,
each against its default trend), ME/CFS, and the two causes the papers check added (tension-type headache, conduct
disorder). Hypertensive heart disease is among the 8 below.

How a trial is counted now ("base"): ClinicalTrials.gov's condition search (query.cond) finds candidates; an
interventional study that started in 2021-2025 counts if one of its listed conditions matches the disease's pattern
(and not only conditions that match its exclusion pattern). The 14 original diseases (ME/CFS, MS, Crohn's ...) use the
rule in clinicaltrials/fetch_counts.py, where for ME/CFS the brief title may match too.

Wider search (fixed here, per disease in WIDE and WIDE_Q): candidates also from the search over all fields
(query.term) with the base words and the wider terms (WIDE_Q), and a trial counts if the disease's pattern OR its wider pattern matches its listed conditions (joined), its
keywords (joined), its brief title or its official title. A trial is left out if the exclusion pattern matches every
one of those fields that the pattern matched. The wider patterns add the terms of the wider paper searches where
there was one, otherwise the next most common ways trials name the condition: subtypes and stages, abbreviations,
the parasite or pathogen, and named vaccines.

Steps (as for papers):
  a. Precision: 25 random trials from the base set (all of them if there are 25 or fewer) are labelled; at least 80%
     must be about the condition (borderline counts half).
  b. Completeness: if the wider search finds more than half again as many trials, 25 random trials of those only it
     finds (all if 25 or fewer) are labelled. If at least 80% are about the condition, the wider search replaces the
     base; if fewer, the base stands.
  c. A search that fails (a) gets one fix, written down before its counts. If no search passes, the cause fails
     rule 3 for trials. With five or fewer trials in a set the share is noisy; the labels are reported in full.

Round 2 (2026-12-17, the user's choices after seeing round 1, written down before its numbers): in round 1, 7 of 19
searches fell below 80%, mostly because trials enrol several conditions at once, which no search can change. So:
  - Trials are counted with weights for every disease (the rule of clean_trials.py, tested there on 171 labelled
    trials): a trial whose brief title names the disease counts 1; otherwise it counts the share of its listed
    conditions that match the disease ("hearing loss; dementia; cognitive impairment" counts 1/3 for dementia). For
    the wider search the pattern is the base pattern OR the wider one; a trial it finds only through keywords or the
    official title counts 0.
  - Precision is then weighted the same way: the labelled trials of round 1 (same samples), each counting by its
    weight; on topic 1, borderline 1/2, off topic 0.
  - The bar for trials is 70% (papers stay at 80%), because trials enrol mixed groups far more often than titles
    name them. The user chose it after the round 1 results were seen; reported as such.
  - Completeness: the wider search replaces the base if its weighted count is more than half again the base's and
    its added trials are at least 70% on topic (weighted).
  - Fix of a bug in round 1: the hypertensive heart disease wider pattern now starts with ^, so its "not pulmonary"
    look-ahead works as intended (sampled trials no longer in the wider set are left out of its share).
  Step c stands: a search that still fails gets its one fix (round 3), written down before its numbers.
Round 3 (written before its numbers): the one fix of step c for the searches that fail round 2, where a search fix can
help (FIX). Lymphatic filariasis and measles get none: their trials are mixed by design (drugs for several worm
diseases, combined vaccines), which no search can change, so they fail. Shares on topic come from the round 1 labels
of the sampled trials still in the fixed sets. Rule for HHD and others: a cause passes if its base search passes, or
if its wider search (base + added) is at least 70% on topic (weighted) and finds more than half again.

Final scoring (user's choice after rounds 2-3, 2026-12-17): with weights, a mixed trial already counts only its share,
so scoring it borderline (half) as well penalised it twice. A trial labelled "b" now counts as on topic when its
weight is below 1 (its listed conditions show the mix, so the weight already takes it into account); with weight 1 (a
mixed group named as one condition, such as "inflammatory bowel disease" or "measles-mumps-rubella") it still counts
half. "x" still counts 0. The searches used are the last ones written for each disease: the round 3 fixes for melanoma, invasive
non-typhoidal Salmonella and conduct disorder (they leave out clear false positives), otherwise round 2's.

Labelling guide: "o" on topic = the trial enrols people with the condition, or people at risk of it in a prevention or
vaccine trial aimed at it; "b" borderline = partly about it (a mixed group of conditions such as a basket trial of
solid tumours, "inflammatory bowel disease" for Crohn's, a combined vaccine against several diseases, or a closely
related condition GBD counts elsewhere); "x" off topic = the condition is only a comorbidity, outcome, exclusion or
setting, another condition with a similar name, healthy volunteers for something else, or veterinary.

Outcome applies to the 176-disease comparison (more_diseases.py) and to the later switch of the site to the full list.

Run from the repo root:
  python3 -I expanded/trial_check.py --sample   fetch, count, draw samples -> cache/trial_samples.json (prints them)
  python3 -I expanded/trial_check.py            with VERDICTS filled in -> trial_checks_<date>.csv
  python3 -I expanded/trial_check.py --sample-extra   round 4: samples for the 4 diseases in EXTRA (prints them)
  python3 -I expanded/trial_check.py --extra          with VERDICTS_EXTRA filled in: round 4 tables added to the CSV
"""
import csv, datetime, glob, json, os, re, secrets, sys, time, urllib.parse, urllib.request
import random

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from diseases import D
from diseases_more import M

CTG = "https://clinicaltrials.gov/api/v2/studies"
FIELDS = "NCTId,BriefTitle,OfficialTitle,Condition,Keyword,StudyType,StartDate"
FILTER = "AREA[StudyType]INTERVENTIONAL AND AREA[StartDate]RANGE[2021-01-01,2025-12-31]"
CACHE = os.path.join(HERE, "cache", "trial_check")
YEARS = range(2021, 2026)


def orig(name):
    """Searches of the 14 original diseases, as in clinicaltrials/fetch_counts.py."""
    src = open(os.path.join(REPO, "clinicaltrials", "fetch_counts.py")).read()
    m = re.search(r'^ "' + re.escape(name) + r'":\((.*)\),\s*$', src, re.M)
    q, inc, exc, title_ok = eval("(" + m.group(1) + ")")
    return dict(cond=q, inc=inc, exc=exc, title_ok=title_ok)


def spec(name):
    if name in ("ME/CFS", "Multiple sclerosis", "Crohn's disease"):
        return orig(name)
    s = M.get(name) or D[name]
    return dict(cond=s["cond"], inc=s["inc"], exc=s["exc"], title_ok=False)


# Wider patterns (added to the base pattern; case-insensitive unless marked (?-i:...)).
WIDE = {
    # 8 furthest below the trials trend
    "Acute glomerulonephritis": r"acute nephritis|nephritic syndrome|glomerulonephritis.{0,60}(streptococ|infect|acute)|"
                                r"(streptococ|infect|acute).{0,60}glomerulonephritis",
    "Hypertensive heart disease": r"^(?=.*(hypertensi))(?=.*(left ventricular hypertrophy|\bLVH\b|heart failure|"
                                  r"cardiac remodel|cardiac hypertrophy|diastolic dysfunction))(?!.*pulmonary)",
    "Invasive non-typhoidal Salmonella": r"non.?typhoid(al)? salmonell|(?-i:\bNTS\b)|salmonella (enteritidis|typhimurium)",
    "Lymphatic filariasis": r"filari|diethylcarbamazine|triple.?drug (therapy|treatment|MDA)|hydrocele|lymph(o)?edema",
    "Hepatitis A": r"hep(atitis)?.?a vaccin|havrix|vaqta|twinrix|epaxal|healive|hepatitis a (and|/|&) ?b|(?-i:\bHepA\b)",
    "Cysticercosis": r"taenia|taeniasis|tapeworm",
    "Measles": r"morbilli|rubeola|(?-i:\bMMR|\bMR\b|MMRV)|measles.?rubella|priorix|m-m-r",
    "Food-borne trematodiases": r"liver fluke|lung fluke|trematod|triclabendazole|\bflukes?\b",
    # 8 furthest above
    "Multiple sclerosis": r"relapsing.?remitting|(?-i:\bRRMS\b|\bSPMS\b|\bPPMS\b|\bRMS\b)|radiologically isolated|demyelinat",
    "Breast cancer": r"mammary (carcinoma|tumou?r)|(?-i:\bTNBC\b)|breast malignan|(?-i:HER2).{0,3}positive",
    "Non-Hodgkin lymphoma": r"(?-i:DLBCL)|diffuse large b|follicular lymph|mantle cell|marginal zone|burkitt|t.?cell lymph|"
                            r"small lymphocytic|lymphoplasmacytic|waldenstr|mycosis fungoides|sezary",
    "Crohn's disease": r"inflammatory bowel disease|(?-i:\bIBD\b)|perianal fistul",
    "Melanoma": r"melanocytic (neoplasm|tumou?r)",
    "Prostate cancer": r"castrat.{0,20}resistant|(?-i:mCSPC|nmCRPC)|prostatic (adeno)?carcinoma|prostatic neoplasm|"
                       r"(?-i:\bPSMA\b)",
    "Infertility": r"embryo transfer|ovarian stimulation|fertility treatment|male factor|azoospermi|"
                   r"recurrent implantation failure|poor ovarian response|intrauterine insemination|(?-i:\bIUI\b)|"
                   r"frozen.?thawed embryo|oocyte",
    "Multiple myeloma": r"plasma cell (myeloma|neoplasm)|(?-i:\bRRMM\b|\bNDMM\b)|smou?ldering",
    # others
    "ME/CFS": r"chronic fatigue|post.?viral fatigue|(?-i:\bSEID\b)",
    "Tension-type headache": r"(?=.*headache)(?=.*(tension|muscle contraction|pericranial|myofascial))",
    "Conduct disorder": r"conduct problem|conduct disorders|antisocial behavio|callous.?unemotional|disruptive behavio",
}
# Text of the all-fields search for the wider candidates (ClinicalTrials.gov search syntax).
WIDE_Q = {
    "Acute glomerulonephritis": "acute glomerulonephritis OR post-streptococcal glomerulonephritis OR "
                                "postinfectious glomerulonephritis OR acute nephritis OR nephritic syndrome",
    "Hypertensive heart disease": "hypertensive heart disease OR (hypertension AND (left ventricular hypertrophy OR "
                                  "heart failure OR diastolic dysfunction OR cardiac remodeling OR cardiac hypertrophy))",
    "Invasive non-typhoidal Salmonella": "invasive salmonella OR salmonella bacteremia OR non-typhoidal salmonella OR "
                                         "salmonella enteritidis OR salmonella typhimurium",
    "Lymphatic filariasis": "lymphatic filariasis OR filarial OR diethylcarbamazine OR hydrocele OR lymphedema",
    "Hepatitis A": "hepatitis A OR Havrix OR Vaqta OR Twinrix OR Epaxal OR Healive",
    "Cysticercosis": "cysticercosis OR neurocysticercosis OR taeniasis OR taenia OR tapeworm",
    "Measles": "measles OR MMR OR MMRV OR measles-rubella OR Priorix OR rubeola",
    "Food-borne trematodiases": "clonorchiasis OR opisthorchiasis OR fascioliasis OR paragonimiasis OR liver fluke OR "
                                "lung fluke OR trematode OR triclabendazole",
    "Multiple sclerosis": "multiple sclerosis OR relapsing-remitting OR demyelinating",
    "Breast cancer": "breast cancer OR mammary carcinoma OR TNBC OR breast malignancy OR HER2-positive",
    "Non-Hodgkin lymphoma": "lymphoma OR DLBCL OR Waldenstrom OR mycosis fungoides OR Sezary",
    "Crohn's disease": "crohn disease OR inflammatory bowel disease OR perianal fistula",
    "Melanoma": "melanoma OR melanocytic neoplasm",
    "Prostate cancer": "prostate cancer OR castration-resistant OR prostatic neoplasm OR PSMA",
    "Infertility": "infertility OR subfertility OR in vitro fertilization OR embryo transfer OR ovarian stimulation OR "
                   "azoospermia OR intrauterine insemination OR oocyte OR recurrent implantation failure OR "
                   "poor ovarian response",
    "Multiple myeloma": "multiple myeloma OR plasma cell myeloma OR plasma cell neoplasm OR smoldering myeloma",
    "ME/CFS": "chronic fatigue syndrome OR myalgic encephalomyelitis OR chronic fatigue OR post-viral fatigue OR SEID",
    "Tension-type headache": "tension-type headache OR tension headache OR (headache AND (pericranial OR myofascial OR "
                             "muscle contraction))",
    "Conduct disorder": "conduct disorder OR conduct problems OR antisocial behavior OR callous-unemotional OR "
                        "disruptive behavior",
}
CHECK = list(WIDE)
# Round 4 (2026-12-17, user's request; written before its numbers): with weighted counts, 4 diseases the check had not
# read moved into the 10 furthest from the trials trend (176 diseases, each against its default trend): ascariasis and
# neonatal sepsis below, glaucoma and macular degeneration above. Same steps as before, with the final scoring from the
# start: (a) 25 random base trials, at least 70% on topic (weighted; "b" counts as on topic when its weight is below 1,
# else half); (b) if the wider search finds more than half again (weighted), 25 random trials only it finds, at least
# 70% on topic, for it to replace the base; (c) one fix for a search that fails, written down before its numbers.
EXTRA = {
    "Ascariasis": (r"soil.?transmitted helminth|(?-i:\bSTH\b)|intestinal (helminth|worm|parasit)|roundworm|deworm",
                   "ascariasis OR soil-transmitted helminth OR intestinal helminth OR roundworm OR deworming"),
    "Neonatal sepsis": (r"(neonat|newborn|preterm).{0,40}(sepsis|bacter(a)?emia|infection)|omphalitis|"
                        r"possible serious bacterial infection|(?-i:\bPSBI\b)",
                        "neonatal sepsis OR newborn sepsis OR neonatal infection OR neonatal bacteremia OR "
                        "possible serious bacterial infection OR omphalitis"),
    "Glaucoma": (r"intraocular pressure|(?-i:\bIOP\b|\bPOAG\b|\bOAG\b)|trabecul",
                 "glaucoma OR ocular hypertension OR intraocular pressure OR trabeculectomy OR POAG"),
    "Macular degeneration": (r"neovascular|wet (age|AMD)|(?-i:\bCNV\b)|drusen|macular atrophy",
                             "macular degeneration OR neovascular AMD OR geographic atrophy OR "
                             "choroidal neovascularization OR drusen"),
}
WIDE.update({k: v[0] for k, v in EXTRA.items()})
WIDE_Q.update({k: v[1] for k, v in EXTRA.items()})
FIX = {  # round 3: base pattern, exclusion, and title_exc (a trial whose brief title matches it is left out)
    "Melanoma": dict(inc=r"(?<!non-)(?<!non )melanoma", exc=r"uveal|ocular|choroidal|conjunctival|mucosal",
                     title_exc=r"uveal|ocular|choroidal|conjunctival|mucosal"),
    "Invasive non-typhoidal Salmonella": dict(title_exc=r"tumou?r|cancer|carcinoma|effusion|malignan"),
    "Conduct disorder": dict(inc=r"conduct disorder|conduct problem|disruptive behavio(u)?r disorder",
                             exc=r"attention.deficit and disruptive|dementia|alzheimer",
                             title_exc=r"dementia|alzheimer"),
}
WIDE_ROUND1 = dict(WIDE, **{"Hypertensive heart disease": WIDE["Hypertensive heart disease"][1:]})

# Labels, one letter per sampled trial in order (filled in after sampling).
VERDICTS = {
    "Acute glomerulonephritis": {"base_sample": "", "added_sample": "b"},
    "Hypertensive heart disease": {"base_sample": "bbbbb", "added_sample": "xxxxxxooxxxobxoxxxxxxxxxx"},
    "Invasive non-typhoidal Salmonella": {"base_sample": "ox", "added_sample": "xxoo"},
    "Lymphatic filariasis": {"base_sample": "bbb", "added_sample": "xxxxxxxxxxxxxxxxxxxxxxxxx"},
    "Hepatitis A": {"base_sample": "ooooboo"},
    "Cysticercosis": {"base_sample": "ooo"},
    "Measles": {"base_sample": "bbbbbobbbbbob", "added_sample": "xxxxbbxbxoxxbxxxbxxxxxxxx"},
    "Food-borne trematodiases": {"base_sample": "ooo", "added_sample": "xx"},
    "Multiple sclerosis": {"base_sample": "ooooooooboooooooooooooooo"},
    "Breast cancer": {"base_sample": "booobobooobbbooooobbooooo"},
    "Non-Hodgkin lymphoma": {"base_sample": "obooooobooobobbboboxooboo"},
    "Crohn's disease": {"base_sample": "booobboobooooooobboboobbb", "added_sample": "bbbbbbxxxbobxbbxxbbbbbbxb"},
    "Melanoma": {"base_sample": "bbbbobbbbboxxoobxxbbbbbbx"},
    "Prostate cancer": {"base_sample": "obobooobooooobooooooooboo"},
    "Infertility": {"base_sample": "ooooooooboooooooooooboobo", "added_sample": "oooobooxoooooxoxooboooooo"},
    "Multiple myeloma": {"base_sample": "oboooobobooooooboxboooobo"},
    "ME/CFS": {"base_sample": "obooboooxoobbbboooboooobb", "added_sample": "bxbbxxxbbbxxbbbxxxbbxbxxx"},
    "Tension-type headache": {"base_sample": "oooboobooooobooooobobbobo"},
    "Conduct disorder": {"base_sample": "bxoxobbbbbboxbbobbbbbxboo", "added_sample": "bbxbbbbbbxxxbbbxxbxbbxxbx"},
}


def get(p):
    for i in range(6):
        try:
            return json.load(urllib.request.urlopen(CTG + "?" + urllib.parse.urlencode(p), timeout=120))
        except Exception as e:
            err = e; time.sleep(2 ** i)
    raise err


def fetch(name, how, q):
    fn = os.path.join(CACHE, re.sub(r"\W+", "_", name) + f"_{how}.json")
    if os.path.exists(fn):
        return json.load(open(fn))
    out, tok = [], None
    while True:
        p = {f"query.{how}": q, "pageSize": 1000, "fields": FIELDS, "filter.advanced": FILTER}
        if tok:
            p["pageToken"] = tok
        d = get(p); out += d.get("studies", []); tok = d.get("nextPageToken")
        if not tok:
            break
    os.makedirs(CACHE, exist_ok=True); json.dump(out, open(fn, "w"))
    return out


def parts(s):
    ps = s["protocolSection"]; idm = ps["identificationModule"]
    return {"cond": ps.get("conditionsModule", {}).get("conditions", []),
            "kw": ps.get("conditionsModule", {}).get("keywords", []),
            "brief": idm.get("briefTitle", ""), "official": idm.get("officialTitle", "") or ""}


def in_range(s):
    ps = s["protocolSection"]
    sd = ps.get("statusModule", {}).get("startDateStruct", {}).get("date")
    return ps.get("designModule", {}).get("studyType") == "INTERVENTIONAL" and sd and int(sd[:4]) in YEARS


def base_keep(s, sp):
    """The current counting rule (expanded/fetch.py keep(); clinicaltrials/fetch_counts.py for the originals)."""
    P = parts(s); I = re.compile(sp["inc"], re.I); E = re.compile(sp["exc"], re.I) if sp["exc"] else None
    hit = any(I.search(c) for c in P["cond"]) or (sp["title_ok"] and I.search(P["brief"]))
    if hit and E and all(E.search(c) for c in P["cond"] if I.search(c)) and not I.search(P["brief"]):
        hit = False
    return bool(hit)


def wide_keep(s, sp, wide):
    P = parts(s); I = re.compile(f"(?:{sp['inc']})|(?:{wide})", re.I)
    E = re.compile(sp["exc"], re.I) if sp["exc"] else None
    fields = ["; ".join(P["cond"]), "; ".join(P["kw"]), P["brief"], P["official"]]
    hits = [f for f in fields if f and I.search(f)]
    return bool(hits) and not (E and all(E.search(f) for f in hits))


def sets(name, sp=None):
    sp = sp or spec(name)
    te = re.compile(sp["title_exc"], re.I) if sp.get("title_exc") else None
    cond = [s for s in fetch(name, "cond", sp["cond"]) if in_range(s)]
    term = [s for s in fetch(name, "term", WIDE_Q[name]) if in_range(s)]
    byid = {s["protocolSection"]["identificationModule"]["nctId"]: s for s in cond + term
            if not (te and te.search(parts(s)["brief"]))}
    cond = [s for s in cond if s["protocolSection"]["identificationModule"]["nctId"] in byid]
    base = sorted({k for k, s in byid.items() if s in cond and base_keep(s, sp)})
    wider = sorted(set(base) | {k for k, s in byid.items() if wide_keep(s, sp, WIDE[name])})
    return byid, base, wider


def weight(s, pattern, exc):
    """Round 2 weight: 1 if the brief title names the disease, else the share of listed conditions that match."""
    P = parts(s); I = re.compile(pattern, re.I); E = re.compile(exc, re.I) if exc else None
    if I.search(P["brief"]) and not (E and E.search(P["brief"])):
        return 1.0
    return sum(1 for c in P["cond"] if I.search(c)) / len(P["cond"]) if P["cond"] else 0.0


FINAL = False  # set by --final: weighted "b" trials count as on topic


def weighted(fix=False):
    """Round 2 (fix=False) or 3 (fix=True): weighted counts per year and weighted shares on topic, from the cached
    trials and the round 1 labels."""
    S = json.load(open(os.path.join(HERE, "cache", "trial_samples.json")))["diseases"]
    score = {"o": 1.0, "b": 0.5, "x": 0.0}
    out = {}
    for n in (FIX if fix else CHECK):
        sp = dict(spec(n), **FIX[n]) if fix else spec(n); byid, base, wider = sets(n, sp)
        both = f"(?:{sp['inc']})|(?:{WIDE[n]})"
        wb = {k: weight(byid[k], sp["inc"], sp["exc"]) for k in base}
        added = set(wider) - set(base)
        wa = {k: weight(byid[k], both, sp["exc"]) for k in added}
        v = VERDICTS.get(n, {}); e = S[n]; r = {}
        for tag, W in (("base_sample", wb), ("added_sample", wa)):
            pairs = [(W[k], 1.0 if FINAL and c == "b" and W[k] < 1 else score[c])
                     for k, c in zip(e.get(tag, []), v.get(tag, "")) if k in W]
            tot = sum(w for w, _ in pairs)
            r[tag] = round(sum(w * c for w, c in pairs) / tot, 2) if tot else ""
        out[n] = {"base_w": round(sum(wb.values()) / 5, 2), "wider_w": round((sum(wb.values()) + sum(wa.values())) / 5, 2),
                  "base_on_topic_w": r["base_sample"], "added_on_topic_w": r["added_sample"]}
    return out


def show(s):
    P = parts(s)
    return f"{P['brief'][:110]}  [{'; '.join(P['cond'])[:90]}]"


def do_sample():
    seed = secrets.randbits(32); rnd = random.Random(seed)
    out = {"seed": seed, "diseases": {}}
    for n in CHECK:
        byid, base, wider = sets(n)
        added = sorted(set(wider) - set(base))
        b = len(base) / 5; w = len(wider) / 5
        e = {"base_per_year": b, "wider_per_year": w,
             "base_sample": rnd.sample(base, 25) if len(base) > 25 else base}
        if len(wider) > 1.5 * len(base):
            e["added_sample"] = rnd.sample(added, 25) if len(added) > 25 else added
        e["titles"] = {k: show(byid[k]) for k in e["base_sample"] + e.get("added_sample", [])}
        out["diseases"][n] = e
        print(f"\n== {n}: base {b:.1f}/yr, wider {w:.1f}/yr ({w / b if b else float('inf'):.2f}x)", flush=True)
        for tag in ("base_sample", "added_sample"):
            for i, k in enumerate(e.get(tag, []), 1):
                print(f"  {tag[0]}{i:02d} {k} {e['titles'][k]}")
    json.dump(out, open(os.path.join(HERE, "cache", "trial_samples.json"), "w"), indent=1)


def share(v):
    return round((v.count("o") + v.count("b") / 2) / len(v), 2) if v else ""


def write():
    S = json.load(open(os.path.join(HERE, "cache", "trial_samples.json")))
    word = {"o": "on topic", "b": "borderline", "x": "off topic"}
    out = os.path.join(HERE, f"trial_checks_{datetime.date.today().isoformat()}.csv")
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["disease", "base_per_year", "wider_per_year", "base_on_topic", "base_labelled", "added_on_topic",
                    "added_labelled", "base_weighted_per_year", "wider_weighted_per_year", "base_on_topic_weighted",
                    "added_on_topic_weighted", "wider_pattern", "seed"])
        Wt = weighted()
        for n, e in S["diseases"].items():
            v = VERDICTS.get(n, {}); x = Wt[n]
            w.writerow([n, e["base_per_year"], e["wider_per_year"], share(v.get("base_sample", "")),
                        len(e["base_sample"]), share(v.get("added_sample", "")), len(e.get("added_sample", [])),
                        x["base_w"], x["wider_w"], x["base_on_topic_w"], x["added_on_topic_w"], WIDE[n], S["seed"]])
            print(f"   weighted: {x}")
        w.writerow([])
        w.writerow(["round 3 (fixed search)", "base_weighted_per_year", "wider_weighted_per_year",
                    "base_on_topic_weighted", "added_on_topic_weighted", "fix"])
        for n, x in weighted(fix=True).items():
            w.writerow([n, x["base_w"], x["wider_w"], x["base_on_topic_w"], x["added_on_topic_w"], json.dumps(FIX[n])])
            print(f"   round 3 {n}: {x}")
        w.writerow([])
        w.writerow(["final scoring (weighted mixed trials on topic)", "search", "base_weighted_per_year",
                    "wider_weighted_per_year", "base_on_topic_weighted", "added_on_topic_weighted"])
        for r in final():
            w.writerow(r); print("   final", r)
            print(n, e["base_per_year"], e["wider_per_year"], share(v.get("base_sample", "")),
                  share(v.get("added_sample", "")))
        w.writerow([])
        w.writerow(["disease", "sample", "nct_id", "title [conditions]", "verdict"])
        for n, e in S["diseases"].items():
            for tag in ("base_sample", "added_sample"):
                for k, c in zip(e.get(tag, []), VERDICTS.get(n, {}).get(tag, "")):
                    w.writerow([n, tag.split("_")[0], k, e["titles"][k], word[c]])
    print("wrote", out)


def final():
    """Final scoring, written to trial_checks_<date>.csv as its last table."""
    global FINAL
    FINAL = True
    rows = []
    for fix in (False, True):
        for n, x in weighted(fix).items():
            if fix or n not in FIX:
                rows.append([n, "round 3 fix" if fix else "round 2", x["base_w"], x["wider_w"], x["base_on_topic_w"],
                             x["added_on_topic_w"]])
    FINAL = False
    return rows


VERDICTS_EXTRA = {   # round 4 labels, one letter per sampled trial (filled in after sampling)
    "Ascariasis": {"base_sample": "bbbb", "added_sample": "xxbxxbbbxbxbbbxbbbbbb"},
    "Neonatal sepsis": {"base_sample": "ooooooooooooooboxooooboxo", "added_sample": "obbooxxobbxbxxxbbxxxxboxo"},
    "Glaucoma": {"base_sample": "ooooooooooooooobooooobooo"},
    "Macular degeneration": {"base_sample": "ooboooooooobobooobooboxoo"},
}
SAMPLES_EXTRA = os.path.join(HERE, "cache", "trial_samples_extra.json")


def sample_extra():
    """Round 4: draw the samples (new random seed) and print them for labelling."""
    seed = secrets.randbits(32); rnd = random.Random(seed)
    out = {"seed": seed, "diseases": {}}
    for n in EXTRA:
        byid, base, wider = sets(n)
        added = sorted(set(wider) - set(base))
        e = {"base_per_year": len(base) / 5, "wider_per_year": len(wider) / 5,
             "base_sample": rnd.sample(base, 25) if len(base) > 25 else base}
        if len(wider) > 1.5 * len(base):
            e["added_sample"] = rnd.sample(added, 25) if len(added) > 25 else added
        e["titles"] = {k: show(byid[k]) for k in e["base_sample"] + e.get("added_sample", [])}
        out["diseases"][n] = e
        print(f"\n== {n}: base {e['base_per_year']:.1f}/yr, wider {e['wider_per_year']:.1f}/yr", flush=True)
        for tag in ("base_sample", "added_sample"):
            for i, k in enumerate(e.get(tag, []), 1):
                print(f"  {tag[0]}{i:02d} {k} {e['titles'][k]}")
    json.dump(out, open(SAMPLES_EXTRA, "w"), indent=1)


def extra():
    """Round 4 results (final scoring), as rows for the CSV."""
    global FINAL
    S = json.load(open(SAMPLES_EXTRA))
    score = {"o": 1.0, "b": 0.5, "x": 0.0}
    rows, labels = [], []
    for n, e in S["diseases"].items():
        sp = spec(n); byid, base, wider = sets(n, sp)
        both = f"(?:{sp['inc']})|(?:{WIDE[n]})"
        wb = {k: weight(byid[k], sp["inc"], sp["exc"]) for k in base}
        wa = {k: weight(byid[k], both, sp["exc"]) for k in set(wider) - set(base)}
        v = VERDICTS_EXTRA.get(n, {}); r = {}
        for tag, W in (("base_sample", wb), ("added_sample", wa)):
            pairs = [(W[k], 1.0 if c == "b" and W[k] < 1 else score[c]) for k, c in zip(e.get(tag, []), v.get(tag, ""))
                     if k in W]
            tot = sum(w for w, _ in pairs)
            r[tag] = round(sum(w * c for w, c in pairs) / tot, 2) if tot else ""
            labels += [[n, tag.split("_")[0], k, e["titles"][k], c] for k, c in zip(e.get(tag, []), v.get(tag, ""))]
        bw, ww = sum(wb.values()) / 5, (sum(wb.values()) + sum(wa.values())) / 5
        rows.append([n, e["base_per_year"], e["wider_per_year"], round(bw, 2), round(ww, 2), r["base_sample"],
                     r["added_sample"], WIDE[n], S["seed"]])
        print(rows[-1])
    return rows, labels


def write_extra():
    """Adds the round 4 tables to the newest trial_checks_<date>.csv (replacing earlier round 4 tables)."""
    path = sorted(glob.glob(os.path.join(HERE, "trial_checks_20??-??-??.csv")))[-1]
    old = open(path, newline="").read().split("round 4: added diseases")[0].rstrip("\r\n,") + "\r\n"
    rows, labels = extra()
    word = {"o": "on topic", "b": "borderline", "x": "off topic"}
    with open(path, "w", newline="") as f:
        f.write(old)
        w = csv.writer(f)
        w.writerow([])
        w.writerow(["round 4: added diseases", "base_per_year", "wider_per_year", "base_weighted_per_year",
                    "wider_weighted_per_year", "base_on_topic_weighted", "added_on_topic_weighted", "wider_pattern",
                    "seed"])
        w.writerows(rows)
        w.writerow([])
        w.writerow(["round 4 disease", "sample", "nct_id", "title [conditions]", "verdict"])
        w.writerows([r[:4] + [word[r[4]]] for r in labels])
    print("round 4 written to", path)


if __name__ == "__main__":
    if "--sample-extra" in sys.argv:
        sample_extra()
    elif "--extra" in sys.argv:
        write_extra()
    else:
        do_sample() if "--sample" in sys.argv else write()
