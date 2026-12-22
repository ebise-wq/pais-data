"""GBD disability weights for the site's diseases (173 GBD diseases, ME/CFS and long COVID).

Source: supplementary appendices 1 and 2 of the GBD 2021 paper (Lancet 2024; 403: 2133-61, doi 10.1016/S0140-6736(24)00757-8,
CC BY), from the open PMC copy. Appendix 1, Table S6: every sequela with its health state, lay description and disability
weight. Appendix 2, Tables 4 and 26: people living with each cause and years lived with disability (YLDs), world, 2021.

Per disease:
- the weights of its health states (one row per health state in health_states_gbd2021.csv);
- the average weight per patient = YLDs / people living with it (all ages, both sexes, world, 2021).

Rules for the health states:
- States without symptoms (weight 0) are not listed, only flagged (`symptom_free` = 1).
- Combined states (a disease state plus anaemia, heart failure and so on) are left out, unless a disease has no single
  state with a weight, or is in COMBO (its own main states are combinations).
- GBD gives epilepsy after another disease no weight in this table (it is modelled apart; the table shows 0). Those rows are
  left out; cysticercosis, which only has epilepsy, gets the weights of idiopathic epilepsy.

Run from the repo root: python3 -I disability_weights/build.py (downloads 270 MB into cache/ once; needs pdfplumber, openpyxl)
"""
import csv, glob, json, os, re, sys, urllib.request
from concurrent.futures import ProcessPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); CACHE = os.path.join(HERE, "cache")
sys.path.insert(0, os.path.join(ROOT, "expanded"))
URL = "https://pmc-oa-opendata.s3.amazonaws.com/PMC11122111.1/"
PAGES = (1285, 1384)          # Table S6 in appendix 1; the last page starts Table S8

# ---------- reading the appendices ----------
def get(name):
    p = os.path.join(CACHE, name)
    if not os.path.exists(p):
        os.makedirs(CACHE, exist_ok=True); urllib.request.urlretrieve(URL + name, p + ".part"); os.replace(p + ".part", p)
    return p

def read_pages(rng):
    import pdfplumber
    out = []
    with pdfplumber.open(get("mmc1.pdf"), pages=list(range(*rng))) as pdf:
        for pg in pdf.pages:                       # thin upright rectangles mark the exact top and bottom of each row
            v = sorted((r for r in pg.rects if r["width"] < 1.6 and r["height"] > 3), key=lambda r: r["top"])
            rows = []
            for r in v:
                if not any(abs(r["top"] - a) < 2 for a, _ in rows): rows.append((r["top"], r["bottom"]))
            xs = sorted({round(r["x0"]) for r in v}); xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > 5] + [560]
            if len(xs) != 5: xs = [50, 194.5, 315, 436, 560]
            words = pg.extract_words()
            for a, b in rows:
                row = []
                for l, r in zip(xs, xs[1:]):
                    c = [w for w in words if a <= (w["top"] + w["bottom"]) / 2 < b and l <= (w["x0"] + w["x1"]) / 2 < r]
                    c.sort(key=lambda w: (round(w["top"] / 3), w["x0"])); row.append(" ".join(w["text"] for w in c))
                out.append(row)
            pg.close()
    return out

def sequelae():
    """[sequela, health state, lay description, weight, low, high, combined?]"""
    p = os.path.join(CACHE, "sequelae.json")
    if os.path.exists(p): return json.load(open(p))
    get("mmc1.pdf"); a, b = PAGES
    with ProcessPoolExecutor() as ex:
        rows = sum(ex.map(read_pages, [(x, min(x + 25, b + 1)) for x in range(a, b + 1, 25)]), [])
    out = []
    for s, h, lay, dw in rows:
        m = re.fullmatch(r"(0(?:\.\d+)?)\s*\((\d[\d.]*)\s*[-–]\s*(\d[\d.]*)\)", dw)
        if not (m and s and h): continue
        if h.startswith("Often has a burning"): h, lay = "Severe reflux (GERD), symptomatic", h   # columns shifted in the appendix
        out.append([s, h, lay, *map(float, m.groups()), "combined" in lay or ";" in h or bool(re.search(r"and anemia", h))])
    json.dump(out, open(p, "w")); return out

US = [("aemia", "emia"), ("Oeso", "Eso"), ("Ischaem", "Ischem"), ("haemorrhage", "hemorrhage"), ("tumours", "tumors"), ("labour", "labor"),
      ("Gonorrhoea", "Gonococcal infection"), ("GERD", "Gastroesophageal reflux disease"), ("Diarrhoeal", "Diarrheal"),
      ("Periodontal diseases", "Periodontal disease"), ("Leukaemia", "Leukemia"), ("non-typhoidal", "Non-typhoidal")]
def key(n):
    for a, b in US: n = n.replace(a, b)
    return n.strip().lower()

def counts():
    p = os.path.join(CACHE, "counts.json")
    if os.path.exists(p): return json.load(open(p))
    import openpyxl
    wb = openpyxl.load_workbook(get("mmc2.xlsx"), read_only=True)
    val = lambda x: float(re.match(r"[\d,.]+", str(x)).group().replace(",", "")) if x and re.match(r"\d", str(x)) else None
    out = {}
    for tab, col, k in (("Supplementary Table 4", 6, "prev"), ("Supplementary Table 26", 4, "yld")):
        for r in wb[tab].iter_rows(min_row=3, values_only=True):
            if r[1] and val(r[col]) is not None: out.setdefault(key(r[1]), {})[k] = val(r[col])
    json.dump(out, open(p, "w")); return out

# ---------- which sequelae belong to a disease (regular expression on the sequela name) ----------
CANCER = lambda n: rf"(phase of|Stoma from|from|disfigurement due to) ({n})\b"
SEQ = {
 "Neonatal encephalopathy": "neonatal encephalopathy", "Rheumatic heart disease": "rheumatic heart disease",
 "Neonatal sepsis": "neonatal sepsis", "Ascariasis": "ascariasis", "Scabies": "^Scabies", "Lymphatic filariasis": "lymphatic filariasis",
 "Onchocerciasis": "onchocerciasis", "Typhoid & paratyphoid": "typhoid", "Pertussis": "Whooping cough", "Measles": "measles",
 "Peptic ulcer disease": r"\bPUD\b", "Hookworm": "hookworm", "Anxiety disorders": "anxiety disorders", "Trachoma": "trachoma",
 "Cysticercosis": "^Idiopathic, .*epilepsy", "Neural tube defects": "anencephaly|encephalocele|spina bifida", "Genital herpes": "genital herpes|herpes simplex virus-2",
 "Urticaria": "urticaria", "Otitis media": "otitis media", "GERD": r"\bGERD\b", "Alcohol use disorders": "alcohol dependence|fetal alcohol syndrome",
 "Food-borne trematodiases": "food-borne trematodiases|clonorchiasis|fascioliasis|fluke|opisthorchiasis|paragonimiasis",
 "Yellow fever": "yellow fever", "Meningitis": "meningitis", "Maternal hemorrhage": "maternal hemorrhage", "Syphilis": "syphilis",
 "Hearing loss": "due to age-related and other hearing loss", "Migraine": "migraine", "Gallstones & biliary disease": "gallbladder and biliary diseases",
 "Benign prostatic hyperplasia": "benign prostatic", "Opioid use disorders": "opioid dependence", "Rabies": "^Rabies", "African trypanosomiasis": "Trypanosoma brucei",
 "Encephalitis": "encephalitis", "Lower respiratory infections": "lower respiratory infections", "Diarrheal diseases": "diarrheal diseases",
 "Schistosomiasis": "schistosomiasis", "Gout": "gout", "COPD": "chronic obstructive pulmonary", "Down syndrome": "Down syndrome", "Cataract": "cataract",
 "Preterm birth complications": "preterm birth|retinopathy of prematurity", "Malaria": "malaria", "Bipolar disorder": "bipolar",
 "Congenital heart disease": "^Congenital heart disease.* due to (?!Turner)|ventricular septal defect", "Hepatitis C": "(acute|^chronic) hepatitis C|liver diseases due to hepatitis C", "Hepatitis B": "(acute|^chronic) hepatitis B|liver diseases due to hepatitis B",
 "Acne": r"\bacne\b", "Abdominal hernia": "abdominal hernia", "Appendicitis": "appendicitis", "Atopic dermatitis": "atopic dermatitis",
 "Sickle cell disease": "hemoglobin SC disease|sickle cell(?! trait)", "Ischemic heart disease": "ischemic heart disease|myocardial infarction",
 "Thalassemia": "hemoglobin E/beta|hemoglobin H disease|beta-thalassemia major|due to thalassemias", "Peripheral arterial disease": "peripheral arterial", "Endocarditis": "endocarditis",
 "Uterine fibroids": "uterine fibroids", "Dengue": "dengue", "Varicella & herpes zoster": "chickenpox|herpes zoster", "Eating disorders": "nervosa",
 "Pulmonary arterial hypertension": "pulmonary arterial hypertension", "Kidney stones": "urolithiasis", "Schizophrenia": "schizophrenia",
 "Alopecia areata": "alopecia", "Asthma": "asthma", "Pancreatitis": "pancreatitis",
 "Pre-eclampsia & hypertensive disorders of pregnancy": "eclampsia|hypertensive disorders of pregnancy", "Osteoarthritis": "osteoarthritis",
 "ADHD": "attention-deficit", "Chagas disease": "chagas", "Type 2 diabetes": "diabetes mellitus type 2", "Type 1 diabetes": "diabetes mellitus type 1",
 "Endometriosis": "endometriosis", "Tuberculosis": "^(Drug-susceptible|Multidrug-resistant|Extensively drug-resistant) tuberculosis", "Leishmaniasis": "leishmaniasis",
 "Gonorrhea": "gonococcal", "Cardiomyopathy & myocarditis": "cardiomyopathy|myocarditis", "Stroke": "stroke severity|chronic ischemic stroke|(intracerebral|subarachnoid) hemorrhage",
 "Cystic echinococcosis": "echinococcosis", "ALS / motor neuron disease": "motor neuron disease", "Chronic kidney disease": "kidney disease|end-stage renal",
 "Interstitial lung disease & sarcoidosis": "interstitial lung disease", "Macular degeneration": "macular degeneration", "Ulcerative colitis": "ulcerative colitis",
 "Crohn's disease": "crohn", "Autism": "autism", "Atrial fibrillation": "^(Symptomatic|Asymptomatic) atrial fibril", "HIV/AIDS": r"\bHIV\b|\bAIDS\b",
 "Polycystic ovary syndrome": "polycystic ovar", "Epilepsy": "^Idiopathic, .*epilepsy", "Rheumatoid arthritis": "rheumatoid arthritis", "Psoriasis": "psoriasis",
 "Depressive disorders": "major depressive|dysthymia", "Leprosy": "leprosy", "Alzheimer's & other dementias": "alzheimer", "Parkinson's disease": "parkinson",
 "Glaucoma": "glaucoma", "Fatty liver disease (NAFLD/MASLD)": "liver diseases due to NASH|^Non-alcoholic fatty liver", "Multiple sclerosis": "multiple sclerosis", "Iron deficiency": "iron-deficiency anemia",
 "Malnutrition (protein-energy)": "^(Moderate|Severe) wasting with", "Edentulism (tooth loss)": "edentulism", "Alcohol-related liver disease": "liver diseases due to alcohol",
 "Premenstrual syndrome": "premenstrual", "Intestinal obstruction & ileus": "paralytic ileus", "Periodontal disease": "periodontal", "Urinary tract infections": "^(Mild|Moderate) urinary tract infections$",
 "Invasive non-typhoidal Salmonella": r"\biNTS\b", "Presbyopia": "near vision loss", "Refractive error (myopia etc.)": "refractive error", "Conduct disorder": "conduct disorder",
 "Neonatal jaundice": "neonatal jaundice", "Tension-type headache": "tension-type headache", "Contact dermatitis": "contact dermatitis",
 "Valvular heart disease (non-rheumatic)": "calcific aortic|degenerative mitral|other non-rheumatic valve", "Gastritis & duodenitis": "gastritis/duodenitis",
 "Dental caries": "caries of", "Hepatitis A": "hepatitis A$", "Hepatitis E": "hepatitis E$", "Iodine deficiency": "goiter", "Amphetamine use disorders": "amphetamine dependence",
 "Cocaine use disorders": "cocaine dependence", "Cannabis use disorders": "cannabis dependence", "Maternal sepsis": "puerperal sepsis|other maternal infections",
 "Miscarriage & abortion complications": "maternal abortive", "Tetanus": "tetanus", "Cellulitis": "cellulitis", "Obstructed labour & uterine rupture": "obstructed labor|vaginal fistula",
 "Vitamin A deficiency": "vitamin A deficiency", "Infertility": "^Idiopathic (primary|secondary) (fe)?male infertility", "Ectopic pregnancy": "ectopic pregnancy",
 "Cleft lip & palate": "orofacial clefts", "G6PD deficiency": "^G6PD deficiency", "Pneumoconiosis": "silicosis|asbestosis|pneumoconiosis", "Pelvic organ prolapse": "genital prolapse",
 "Seborrhoeic dermatitis": "seborrhoeic", "Diphtheria": "diphtheria", "Acute glomerulonephritis": "acute glomerulonephritis", "Trichuriasis": "trichuriasis",
 "Trichomoniasis": "trichomoniasis", "Chlamydia": "chlamydial",
 # cancers
 "Testicular cancer": CANCER("testicular cancer"), "Mesothelioma": CANCER("mesothelioma"), "Esophageal cancer": CANCER("esophageal cancer"), "Cervical cancer": CANCER("cervical cancer"),
 "Stomach cancer": CANCER("stomach cancer"), "Pancreatic cancer": CANCER("pancreatic cancer"), "Ovarian cancer": CANCER("ovarian cancer"), "Kidney cancer": CANCER("kidney cancer|kidney and .*"),
 "Multiple myeloma": CANCER("multiple myeloma"), "Bladder cancer": CANCER("bladder cancer"), "Leukemia": CANCER(".*leukemia"), "Thyroid cancer": CANCER("thyroid cancer"),
 "Non-Hodgkin lymphoma": CANCER("(other )?non- ?Hodgkin.*|Burkitt.*"), "Lung cancer": CANCER("lung, bronchus.*"), "Prostate cancer": CANCER("prostate cancer"),
 "Colorectal cancer": CANCER("colon and rectum cancers?|colorectal cancer"), "Liver cancer": CANCER("liver cancer|hepatoblastoma"), "Brain & CNS cancer": CANCER("brain.*"),
 "Melanoma": CANCER("(malignant skin )?melanoma"), "Breast cancer": CANCER("breast cancer"), "Lip & oral cavity cancer": CANCER("mouth cancer|lip.*"),
 "Gallbladder & biliary tract cancer": CANCER("gallbladder.*cancer"), "Laryngeal cancer": CANCER("larynx cancer"), "Bone cancer": CANCER(".*bone.*"), "Uterine cancer": CANCER("uterine cancer"),
 "Nasopharyngeal cancer": CANCER("nasopharynx cancer"), "Soft tissue sarcoma": CANCER("soft tissue.*"), "Non-melanoma skin cancer": "squamous.cell carcinoma|basal cell carcinoma",
 "Hodgkin lymphoma": CANCER("Hodgkin disease"), "Eye cancer": CANCER("retinoblastoma|.*eye cancers?.*"), "Neuroblastoma": CANCER("neuroblastoma.*"),
}
# Main states that are combinations, kept (regular expression on the sequela name).
COMBO = {"Pre-eclampsia & hypertensive disorders of pregnancy": ".", "Pancreatitis": "^Acute", "Sickle cell disease": "crises|^Stroke", "Iodine deficiency": ".",
         "Cleft lip & palate": ".", "Malnutrition (protein-energy)": "."}
# People counted for the average, where the GBD cause itself is too wide or not split in GBD 2021.
CAUSE = {"Tuberculosis": ["Drug-susceptible tuberculosis", "Multidrug-resistant tuberculosis without extensive drug resistance", "Extensively drug-resistant tuberculosis"],
         "Ulcerative colitis": ["Inflammatory bowel disease"], "Crohn's disease": ["Inflammatory bowel disease"]}
NOTE = {"Tuberculosis": "Average for active tuberculosis; people with a latent infection are not counted.",
        "Ulcerative colitis": "The average is for ulcerative colitis and Crohn's disease together; GBD 2021 does not split them.",
        "Crohn's disease": "The average is for Crohn's disease and ulcerative colitis together; GBD 2021 does not split them.",
        "Congenital heart disease": "Many patients also have heart failure or an intellectual disability; GBD gives those combinations higher weights.",
        "Aortic aneurysm": "GBD only counts early deaths for this disease, so it has no weight.",
        "Cysticercosis": "GBD counts its harm as epilepsy, so these are the weights for epilepsy."}

SAY = [("Generic uncomplicated disease: worry and daily medication", "Worry and daily medication"), ("Generic uncomplicated disease: anxiety about diagnosis", "Worry about the diagnosis"),
       (r"Generic uncomplicated disease,? anxiety", "worry about the diagnosis"), ("Intellectual disability / mental retardation", "Intellectual disability"), (r"\bCrohn disease", "Crohn’s disease"),
       (r"\bParkinson disease", "Parkinson’s disease"), ("long- term", "long-term"), ("anemia", "anaemia"), ("Anemia", "Anaemia"), ("Diarrhea", "Diarrhoea"),
       (r"HIV/AIDS cases, receiving ARV treatment", "HIV/AIDS, receiving antiretroviral treatment"), (r"AIDS cases, not receiving ARV treatment", "AIDS, not receiving antiretroviral treatment"), ("HIV cases, symptomatic", "HIV, symptomatic")]
def say(s):
    for a, b in SAY: s = re.sub(a, b, s)
    return s[0].upper() + s[1:]

def main():
    import build_data
    seq, cnt = sequelae(), counts()
    dis = build_data.diseases()
    page = [r["label"] for r in json.load(open(os.path.join(ROOT, "expanded/burden_interactive_2021-2025.json")))["rows"] if r["kind"] == "c"]
    states, rows, used = {}, [], {}
    def add(sel):
        ids = {}
        for s, h, lay, dw, lo, hi, comb in sel:
            h = say(h); k = (h, dw)
            lay = "" if re.search("combined|custom", lay) else re.sub(r"\s+([,.])", r"\1", re.sub(r"[ÃÂ‚\xa0\s]+", " ", lay))
            if k not in states: states[k] = [h, dw, lo, hi, lay]
            elif lay and not states[k][4]: states[k][4] = lay
            ids[k] = 1
        return sorted(ids, key=lambda k: k[1])
    for lab in page:
        pat = SEQ.get(lab); hit = [r for r in seq if pat and re.search(pat, r[0], re.I)]
        used[lab] = hit
        hit = [r for r in hit if not (r[3] == 0 and "epilepsy" in r[1].lower())]
        free = int(any(r[3] == 0 for r in hit)); hit = [r for r in hit if r[3] > 0]
        one = [r for r in hit if not r[6]]
        if lab in COMBO: one += [r for r in hit if r[6] and re.search(COMBO[lab], r[0], re.I)]
        ids = add(one or hit)
        cs = [cnt.get(key(c), {}) for c in CAUSE.get(lab, dis[lab]["gbd"])]
        ok = all(c.get("prev") and c.get("yld") for c in cs)
        prev, yld = (sum(c["prev"] for c in cs), sum(c["yld"] for c in cs)) if ok else (None, None)
        rows.append([lab, yld / prev if ok else None, prev, yld, ids, free, "GBD 2021", NOTE.get(lab, "")])
    # ME/CFS and long COVID: not from GBD. Averages (median, 90% range) from this site's model; long COVID's states are GBD's.
    out = json.load(open(sorted(glob.glob(os.path.join(ROOT, "global_burden/model_output_*.json")))[-1]))
    tiers = [float(x) for x in re.search(r"TIER_AN = np\.array\(\[([^\]]+)\]", open(os.path.join(ROOT, "global_burden/me_model.py")).read()).group(1).split(",")]
    ids = []
    for n, w in zip(("mild", "moderate", "severe", "very severe"), tiers):
        k = (f"ME/CFS, {n} (this site’s model)", w); states[k] = [k[0], w, None, None, "Borrowed from GBD 2010 weights for states with a similar loss of function."]; ids.append(k)
    rows.append(["ME/CFS", out["criteria"]["CCC"]["dw"][1], None, None, ids, 0, "Rozendal, 2026. ME/CFS burden model.",
                 "GBD has no weight for ME/CFS. These are estimates from this site’s model (90% range of the average: {:.2f}–{:.2f}).".format(*out["criteria"]["CCC"]["dw"][::2])])
    lc = [r for r in seq if re.match("Post-acute", r[0]) and not r[6] and r[3] > 0 and " and " not in r[0]]
    rows.append(["Long COVID", out["lc"]["dw"][1], None, None, add(lc), 0, "Rozendal, 2026. ME/CFS burden model.",
                 "The states and their weights are GBD’s, which borrows them from similar conditions. The average is an estimate from this site’s model (90% range: {:.2f}–{:.2f}).".format(*out["lc"]["dw"][::2])])
    order = {k: i + 1 for i, k in enumerate(sorted(states, key=lambda k: (k[1], k[0])))}
    with open(os.path.join(HERE, "health_states_gbd2021.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "health_state", "weight", "low", "high", "description"])
        for k, i in order.items(): w.writerow([i, *("" if x is None else x for x in states[k])])
    g3 = lambda x: "" if x is None else float(f"{x:.3g}")
    with open(os.path.join(HERE, "disability_weights_gbd2021.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["disease", "average_weight", "people_2021", "ylds_2021", "lowest_weight", "highest_weight", "state_ids", "symptom_free", "source", "note"])
        for lab, avg, prev, yld, ids, free, src, note in rows:
            w.writerow([lab, g3(avg), g3(prev), g3(yld), ids[0][1] if ids else "", ids[-1][1] if ids else "", " ".join(str(order[k]) for k in ids), free, src, note])
    if "--check" in sys.argv:
        for lab, hit in used.items(): print(f"\n## {lab} [{len(hit)}]:", "; ".join(sorted({re.sub(r' (due to|of|from) .*', '', r[0]) + '=' + str(r[3]) for r in hit if not r[6]}))[:600])
    for lab, avg, prev, yld, ids, *_ in rows:
        if avg is None or not ids: print("missing:", lab, "average" if avg is None else "", "states" if not ids else "")
        elif avg > ids[-1][1] * 1.02 or avg < 0: print("average outside range:", lab, round(avg, 4), ids[0][1], ids[-1][1])
    print(len(rows), "rows,", sum(r[1] is not None for r in rows), "averages,", len(states), "states")

if __name__ == "__main__":
    main()
