"""Label every Horizon Europe project with the diseases it targets (the 120 of the papers-vs-burden scatterplot, ME/CFS and long COVID).

Run from the repo root, after fetch.py:
  python3 -I horizon_europe/pipeline.py chunks   # labels list and input chunks in horizon_europe/cache/work/
  (label each chunk: one agent per chunk, following labelling_rule.md; output in cache/work/out/<chunk>.jsonl)
  python3 -I horizon_europe/pipeline.py check    # every chunk complete, every label on the list
  python3 -I horizon_europe/pipeline.py merge    # -> labels_<pull date>.csv
Then horizon_europe/analyse.py.

Update (first done 2026-12-13): fetch.py --since <a day before the zip was last refreshed> saves the projects CORDIS added
since then. Go back far enough: a project in neither the zip nor this list counts as "no longer in CORDIS". newchunks takes
only those added since the last pull (the date of the last labels file):
  python3 -I horizon_europe/pipeline.py newchunks   # the same pre-filter, chunks in cache/work_<pull date>/
  (label them as above; check and merge read that folder when given --update)
  python3 -I horizon_europe/pipeline.py check --update
  python3 -I horizon_europe/pipeline.py merge --update   # earlier labels + new ones -> labels_<pull date>.csv
merge --update also takes each listed project's amount, status and signing date from the new download.

How the projects were read (see README): CORDIS lists the projects in a fixed order; it was cut into chunks of 150.
The first chunks were labelled in full, project by project. When the usage limit of the plan ran out, 43 of them were
complete: c001-c040, c042, c044 and c046 (FULL below). The other projects went through a pre-filter first: a project
was read if CORDIS tags it with a medical field (EuroSciVoc "medical and health sciences"), if it came from a health
call (HORIZON-HLTH), or if its title, keywords or summary match FILTER; the rest (9,862) count as unlabelled. On the
6,450 projects read in full, the filter kept 577 of the 578 that got a label.
"""
import csv, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = (sorted(glob.glob(os.path.join(HERE, "cache", "20??-??-??"))) or [None])[-1]   # the latest download
UPDATE = "--update" in sys.argv or sys.argv[1:2] == ["newchunks"]
WORK = os.path.join(HERE, "cache", "work_" + os.path.basename(SRC) if UPDATE else "work")
N = 150
FULL = [f"c{k:03d}" for k in list(range(1, 41)) + [42, 44, 46]]
FILTER = re.compile(
    r"disease|disorder|patient|clinical|cancer|tumou?r|carcinom|leukaem|leukem|lymphom|melanom|myelom|infection|syndrome"
    r"|diabet|dementia|alzheimer|parkinson|sclerosis|epilep|stroke|asthma|\bcopd\b|hepatitis|\bhiv\b|malaria|tubercul"
    r"|sepsis|covid|sars-cov|myalgic|encephal|arthritis|psoria|dermatitis|depress|anxiety|schizophren|bipolar|autis"
    r"|adhd|alcohol|substance use|addict|opioid|migraine|glaucom|cataract|macular|hearing loss|deaf|otitis|kidney"
    r"|renal|liver|cirrhos|pancrea|cardiac|cardio|heart|aneurysm|fibrillation|pregnan|maternal|neonat|preterm"
    r"|endometrio|polycystic|fibroid|prostat|gout|osteoarth|lung|pulmonary|respiratory|pneumon|dengue|measles"
    r"|pertussis|rabies|yellow fever|leishman|chagas|trypanosom|schistosom|filaria|onchocerc|trachoma|helminth"
    r"|hookworm|ascari|scabies|lepros|syphilis|gonorr|herpes|zoster|typhoid|diarrh|meningit|thalass|sickle"
    r"|down syndrome|neural tube|congenital|eating disorder|anorexia|acne|alopecia|urticaria|peptic|reflux|gallstone"
    r"|biliary|hernia|appendic|crohn|colitis|inflammatory bowel|mesothelioma|sarcoid|interstitial|cysticerc"
    r"|echinococ|trematod|motor neuron|amyotrophic|thyroid|ovarian|cervical|testicular|bladder|colorectal|gastric"
    r"|stomach|oesophag|esophag|glioblastoma|glioma|neurodegener|myocard|endocard|hypertens|eclampsia|haemorrhage"
    r"|hemorrhage|hepatocell|vaccine|therap|diagnos", re.I)
csv.field_size_limit(10 ** 9)


def projects():
    return list(csv.DictReader(open(os.path.join(SRC, "project.csv"), encoding="utf-8"), delimiter=";"))


def labels():
    """The 120 diseases of the papers-vs-burden scatterplot, plus ME/CFS and long COVID, sorted ignoring case."""
    L = [r["label"] for r in csv.DictReader(open(os.path.join(ROOT, "expanded", "burden_vs_research_expanded_2021-2025.csv")))]
    return sorted(L + ["ME/CFS", "Long COVID"], key=str.lower)


def write_chunk(name, ps):
    with open(os.path.join(WORK, "in", name + ".txt"), "w") as f:
        for p in ps:
            f.write(f"### {p['id']}\nTITLE: {p['title']}\nKEYWORDS: {p['keywords']}\nSUMMARY: {p['objective']}\n\n")


def chunks():
    os.makedirs(os.path.join(WORK, "in"), exist_ok=True)
    os.makedirs(os.path.join(WORK, "out"), exist_ok=True)
    open(os.path.join(WORK, "labels.txt"), "w").write("\n".join(labels()))
    P = projects()
    full = set()
    for k in range(0, len(P), N):
        name = f"c{k // N + 1:03d}"
        if name in FULL:
            write_chunk(name, P[k:k + N])
            full.update(p["id"] for p in P[k:k + N])
    med = {e["projectID"] for e in csv.DictReader(open(os.path.join(SRC, "euroSciVoc.csv"), encoding="utf-8"), delimiter=";")
           if e["euroSciVocPath"].startswith("medical and health sciences")}
    rest = [p for p in P if p["id"] not in full]
    keep = [p for p in rest if p["id"] in med or p["masterCall"].startswith("HORIZON-HLTH")
            or FILTER.search(p["title"] + " " + p["objective"] + " " + p["keywords"])]
    kept = {p["id"] for p in keep}
    open(os.path.join(WORK, "filtered_out.txt"), "w").write("\n".join(p["id"] for p in rest if p["id"] not in kept))
    for k in range(0, len(keep), N):
        write_chunk(f"f{k // N + 1:03d}", keep[k:k + N])
    print(f"{len(P)} projects: {len(full)} read in full ({len(FULL)} chunks), {len(keep)} kept by the filter "
          f"({-(-len(keep) // N)} chunks), {len(rest) - len(keep)} filtered out")


def read_out():
    """{chunk: ({id: object} or None, problem)} for every input chunk."""
    labs, res = set(labels()), {}
    for f in sorted(os.listdir(os.path.join(WORK, "in"))):
        k = f[:-4]
        ids = re.findall(r"^### (\S+)", open(os.path.join(WORK, "in", f)).read(), re.M)
        o = os.path.join(WORK, "out", k + ".jsonl")
        if not os.path.exists(o):
            res[k] = (None, "missing")
            continue
        got, err = {}, 0
        for line in open(o):
            if line.strip():
                try:
                    j = json.loads(line); got[str(j["id"])] = j
                except Exception:
                    err += 1
        miss = [i for i in ids if i not in got]
        extra = [i for i in got if i not in set(ids)]
        bad = [x for j in got.values() for x in j.get("labels", []) if x not in labs]
        res[k] = (got, f"missing {len(miss)}, extra {len(extra)}, bad JSON {err}, unknown labels {bad[:3]}"
                  if miss or extra or err or bad else "")
    return res


def check():
    res = read_out()
    bad = {k: v[1] for k, v in res.items() if v[1]}
    print(f"{len(res) - len(bad)} chunks ok, {len(bad)} not")
    for k, v in bad.items():
        print(" ", k, v)
    return not bad


def api_new():
    """The projects in the list of fetch.py --since, in the shape of project.csv rows,
    with "med" (a EuroSciVoc field under medical and health sciences)."""
    f = sorted(glob.glob(os.path.join(SRC, "api_since_*.json")))[-1]
    out = []
    for h in json.load(open(f)):
        rel = h.get("relations", {})
        call = [a["identifier"] for a in rel.get("associations", []) if a.get("contenttype") == "call"
                and a.get("attributes", {}).get("type") == "relatedMasterCall"]
        med = any(c.get("attributes", {}).get("classification") == "euroSciVoc"
                  and c.get("displayCode", "").startswith("/medical and health sciences") for c in rel.get("categories", []))
        out.append({"id": h["id"], "acronym": h["acronym"], "title": h["title"], "objective": h.get("objective", ""),
                    "keywords": h.get("keywords", ""), "status": h["status"], "ecSignatureDate": h.get("ecSignatureDate", ""),
                    "ecMaxContribution": h.get("ecMaxContribution", "0"), "masterCall": (call or [""])[0], "med": med,
                    "added": h["contentCreationDate"][:10]})
    return out


def previous():
    """The labels file of the last pull (the newest one older than this download)."""
    L = [f for f in sorted(glob.glob(os.path.join(HERE, "labels_20??-??-??.csv")))
         if os.path.basename(f)[7:17] < os.path.basename(SRC)]
    return L[-1]


def unread():
    """The projects added to CORDIS since the last pull that the last labels file does not hold."""
    old = {r["project_id"] for r in csv.DictReader(open(previous()))}
    day = os.path.basename(previous())[7:17]
    return [p for p in api_new() if p["added"] >= day and p["id"] not in old]


def newchunks():
    os.makedirs(os.path.join(WORK, "in"), exist_ok=True)
    os.makedirs(os.path.join(WORK, "out"), exist_ok=True)
    open(os.path.join(WORK, "labels.txt"), "w").write("\n".join(labels()))
    P = unread()
    keep = [p for p in P if p["med"] or p["masterCall"].startswith("HORIZON-HLTH")
            or FILTER.search(p["title"] + " " + p["objective"] + " " + p["keywords"])]
    kept = {p["id"] for p in keep}
    open(os.path.join(WORK, "filtered_out.txt"), "w").write("\n".join(p["id"] for p in P if p["id"] not in kept))
    for k in range(0, len(keep), N):
        write_chunk(f"n{k // N + 1:03d}", keep[k:k + N])
    print(f"{len(P)} new projects: {len(keep)} kept by the filter ({-(-len(keep) // N)} chunks), "
          f"{len(P) - len(keep)} filtered out")


def merge_update():
    if not check():
        sys.exit("fix the chunks above first")
    new = {p["id"] for p in unread()}
    P = {p["id"]: p for p in projects()}
    P.update({p["id"]: p for p in api_new() if p["id"] not in P})
    lab = {}
    for got, _ in read_out().values():
        lab.update(got)
    filt = set(open(os.path.join(WORK, "filtered_out.txt")).read().split())
    if set(lab) | filt != new or set(lab) & filt:
        sys.exit("labelled + filtered out must be every new project exactly once")
    rows = []
    for r in csv.DictReader(open(previous())):
        p = P.get(r["project_id"])
        if p is None:
            print("no longer in CORDIS, dropped:", r["project_id"], r["acronym"])
            continue
        rows.append([r["project_id"], p["acronym"], p["ecSignatureDate"], p["status"],
                     f"{float(p['ecMaxContribution'].replace(',', '.') or 0):.2f}", r["labels"], r["hard"], r["why"]])
    for i, j in lab.items():
        if j["labels"] or j.get("hard"):
            p = P[i]
            rows.append([i, p["acronym"], p["ecSignatureDate"], p["status"],
                         f"{float(p['ecMaxContribution'].replace(',', '.') or 0):.2f}",
                         "; ".join(j["labels"]), "yes" if j.get("hard") else "", j.get("why", "")])
    out = os.path.join(HERE, f"labels_{os.path.basename(SRC)}.csv")
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["project_id", "acronym", "signed", "status", "eu_contribution_eur", "labels", "hard", "why"])
        w.writerows(sorted(rows, key=lambda x: (not x[5], x[0])))
    n = sum(1 for j in lab.values() if j["labels"])
    print(f"{len(new)} new projects: {len(lab)} read, {len(filt)} filtered out; {n} with a label; "
          f"{len(rows)} rows of {len(P)} projects -> {os.path.relpath(out, ROOT)}")


def merge():
    if not check():
        sys.exit("fix the chunks above first")
    P = {p["id"]: p for p in projects()}
    lab = {}
    for got, _ in read_out().values():
        for i, j in got.items():
            if i in lab:
                sys.exit(f"{i} labelled twice")
            lab[i] = j
    filt = set(open(os.path.join(WORK, "filtered_out.txt")).read().split())
    if set(lab) | filt != set(P) or set(lab) & filt:
        sys.exit("labelled + filtered out must be every project exactly once")
    out = os.path.join(HERE, f"labels_{os.path.basename(SRC)}.csv")
    rows = [(i, j) for i, j in lab.items() if j["labels"] or j.get("hard")]
    with open(out, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["project_id", "acronym", "signed", "status", "eu_contribution_eur", "labels", "hard", "why"])
        for i, j in sorted(rows, key=lambda x: (not x[1]["labels"], x[0])):
            p = P[i]
            w.writerow([i, p["acronym"], p["ecSignatureDate"], p["status"],
                        f"{float(p['ecMaxContribution'].replace(',', '.') or 0):.2f}",
                        "; ".join(j["labels"]), "yes" if j.get("hard") else "", j.get("why", "")])
    n = sum(1 for _, j in rows if j["labels"])
    print(f"{len(P)} projects: {len(lab)} read, {len(filt)} filtered out; {n} with a label, "
          f"{sum(1 for _, j in rows if j.get('hard'))} flagged hard -> {os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    {"chunks": chunks, "newchunks": newchunks, "check": check,
     "merge": merge_update if UPDATE else merge}[sys.argv[1]]()
