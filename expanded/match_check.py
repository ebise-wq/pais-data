"""Match check: do a disease's searches and its GBD burden cover the same thing? (rules 6-8, user's go-ahead 2026-12-18)

Written and committed before any count below was made. Rules 1-5 are at the top of diseases_more.py.

Rule 6. The search and the burden must cover the same thing.
  6a. Research filed under other names. For every disease, the headings where research that directly serves it is
      published without naming it are listed below (FIELDS for papers, TFIELDS for trials):
        name       the condition under another name, a defining form or its end stage (heart failure for hypertensive
                   heart disease, PTSD and OCD for anxiety disorders, which GBD includes);
        cause      its specific cause, where treating the cause treats the disease (H. pylori for peptic ulcer);
        treatment  treatments used mainly for it (arthroplasty for osteoarthritis);
        trials     conditions that trials list instead (meningococcal for meningitis).
      Not counted: shared risk factors and prevention alone (hypertension for hypertensive heart disease, safe sleep
      for SIDS), and general research: a field that serves more than five GBD causes (cancer in general, infection
      in general, chronic pain).
  6b. Burden that covers a different part of the condition. SLICES lists where GBD counts a condition's main harm
      under another cause. If GBD reports that part as its own cause and it is in our downloads, it can be added
      (as dental caries and infertility already sum their GBD causes).
  Measuring. Each field is counted for 2021-2025 without the titles the disease's own search already finds
  (papers: PubMed title search by [edat], as the chart; trials: ClinicalTrials.gov interventional studies started
  2021-2025, the field's condition query without the disease's own). Each field names the GBD causes it serves
  (`serves`). A field whose count, split equally among the causes it serves, could not move the dot outside its
  own 90% range (even if every title counted) is dropped unread. Otherwise a random sample of 40 titles (all, if
  fewer) is labelled: about this disease (1), shared (serves several causes and the title does not say which;
  counts 1/k with k the number of causes in `serves`), or about something else (0). Estimated extra = count x mean
  label. A disease's extras are added up over its fields.
  Material: a mismatch matters when the corrected count, or the corrected burden, would move the dot outside its own
  90% range on the chart (shortfall x or / its p95/central ratio; a burden change moves the dot by
  (new/old) ** slope of the trend).
  Fix or exclude. A material mismatch is fixed when
    (i)  a title search finds the missing research with at least 80% of its titles on topic (shared counts half,
         as borderline did in rule 3), checked on the sample of the titles it adds; one narrower search may be
         tried if the whole field fails, written down before it is counted; or
    (ii) the field is shared only among causes that are the types of one GBD parent: the parent is used (rule 5),
         e.g. intestinal nematode infections for ascariasis, trichuriasis and hookworm; or
    (iii) for a burden slice, GBD reports the missing part as its own cause and it is added.
  Otherwise the disease is excluded and listed in the caveats with its reason and counts.
Rule 7. The burden must be measured consistently. A cause is excluded when (a) its share of all burden (of the 176)
  differs more than 5-fold among the 22 high-income countries with national data, (b) there is no known reason
  (infection, genetics, drug or alcohol use, climate or geography), and (c) a published source names death
  certification or reassigned death codes as a problem for this cause.
Rule 8. Tag "A fix exists" (not an exclusion; the disease stays on the chart and in the trends) when
  (1) a cheap, proven measure (glasses, a supplement, iodised salt, a vaccine, a short course of a cheap drug)
      prevents or cures most of the current burden, says the WHO or a major review, and research is not needed for
      it to keep working (no drug resistance the WHO lists as a priority), and
  (2) the DALY rate in the 22 high-income countries is below a tenth of the world rate (GBD 2023 rates).
  FIX lists the candidates for test 1 with the measure, written before test 2 was computed.

The same rules apply to ME/CFS and long COVID.
"""


def ti(*p):
    return "(" + " OR ".join(f'"{x}"[ti]' if (" " in x or "-" in x or "/" in x) else f"{x}[ti]" for x in p) + ")"


def F(name, kind, pm, serves):
    return dict(name=name, kind=kind, pm=pm, serves=serves)


def TF(name, cond, serves):
    return dict(name=name, cond=cond, serves=serves)


HF = ["Hypertensive heart disease", "Cardiomyopathy & myocarditis", "Ischemic heart disease",
      "Valvular heart disease (non-rheumatic)", "Rheumatic heart disease"]
HNC = ["Lip & oral cavity cancer", "Laryngeal cancer", "Nasopharyngeal cancer"]
STH = ["Ascariasis", "Trichuriasis", "Hookworm"]
NEO = ["Preterm birth complications", "Neonatal encephalopathy", "Neonatal sepsis", "Neonatal jaundice"]
LIVER = ["Alcohol-related liver disease", "Hepatitis B", "Hepatitis C", "Fatty liver disease (NAFLD/MASLD)"]

# ---------------------------------------------------------------- papers: other names (rule 6a)
# A disease not listed has no other-name field: its search already covers the names research uses for it.
FIELDS = {
 "Bipolar disorder": [F("mania, lithium treatment", "name",
     ti("mania", "manic", "manic episode", "lithium treatment", "lithium therapy", "lithium-treated"), ["Bipolar disorder"])],
 "Schizophrenia": [F("psychosis, antipsychotics", "name",
     ti("psychosis", "psychoses", "psychotic", "antipsychotic", "antipsychotics", "clozapine"),
     ["Schizophrenia", "Bipolar disorder"])],
 "Type 1 diabetes": [F("insulin pumps, closed loop, DKA", "treatment",
     ti("closed-loop", "artificial pancreas", "insulin pump", "insulin pumps", "automated insulin delivery",
        "diabetic ketoacidosis", "islet transplantation"), ["Type 1 diabetes", "Type 2 diabetes"])],
 "Type 2 diabetes": [
     F("diabetes without its type", "name",
       "(diabet*[ti] OR prediabet*[ti]) NOT " + ti("gestational", "insipidus", "type 1", "type I", "T1D", "T1DM"),
       ["Type 2 diabetes", "Type 1 diabetes"]),
     F("glucose-lowering drugs", "treatment",
       ti("metformin", "SGLT2", "SGLT-2", "GLP-1", "semaglutide", "tirzepatide", "dulaglutide", "sulfonylurea",
          "DPP-4", "empagliflozin", "dapagliflozin"), ["Type 2 diabetes"])],
 "Ulcerative colitis": [F("IBD without its type", "name",
     ti("inflammatory bowel disease", "inflammatory bowel diseases", "IBD"), ["Ulcerative colitis", "Crohn's disease"])],
 "Crohn's disease": [F("IBD without its type", "name",
     ti("inflammatory bowel disease", "inflammatory bowel diseases", "IBD"), ["Ulcerative colitis", "Crohn's disease"])],
 "HIV/AIDS": [F("antiretrovirals, PrEP", "treatment",
     ti("antiretroviral", "antiretrovirals", "pre-exposure prophylaxis", "PrEP", "dolutegravir", "tenofovir"), ["HIV/AIDS"])],
 "Epilepsy": [F("named epilepsy syndromes", "name",
     ti("Dravet", "Lennox-Gastaut", "infantile spasms", "West syndrome", "anticonvulsant", "antiepileptic",
        "antiseizure"), ["Epilepsy"])],
 "Parkinson's disease": [F("synuclein research", "name",
     ti("synuclein", "alpha-synuclein", "synucleinopathy", "synucleinopathies", "levodopa", "deep brain stimulation"),
     ["Parkinson's disease", "Alzheimer's & other dementias"])],
 "Alzheimer's & other dementias": [F("amyloid, tau, mild cognitive impairment", "name",
     ti("amyloid-beta", "amyloid beta", "beta-amyloid", "tauopathy", "tauopathies", "mild cognitive impairment",
        "cognitive decline", "neurocognitive disorder", "neurocognitive disorders"), ["Alzheimer's & other dementias"])],
 "Ischemic heart disease": [
     F("coronary procedures and infarction terms", "treatment",
       ti("percutaneous coronary intervention", "PCI", "coronary artery bypass", "CABG", "STEMI", "NSTEMI",
          "coronary stent", "coronary stents", "drug-eluting stent", "drug-eluting stents", "heart attack",
          "coronary revascularization", "coronary revascularisation", "coronary angiography", "coronary CT angiography"),
       ["Ischemic heart disease"]),
     F("atherosclerosis", "name", ti("atherosclerosis", "atherosclerotic", "atherosclerotic cardiovascular disease",
       "ASCVD"), ["Ischemic heart disease", "Stroke", "Peripheral arterial disease"]),
     F("heart failure", "name", ti("heart failure", "HFpEF", "HFrEF"), HF)],
 "Stroke": [F("brain ischaemia, aneurysm, thrombectomy", "name",
     ti("cerebral ischemia", "cerebral ischaemia", "brain ischemia", "brain ischaemia", "large vessel occlusion",
        "intracranial aneurysm", "intracranial aneurysms", "cerebral aneurysm", "cerebral aneurysms",
        "mechanical thrombectomy", "endovascular thrombectomy"), ["Stroke"]),
     F("atherosclerosis", "name", ti("atherosclerosis", "atherosclerotic", "atherosclerotic cardiovascular disease",
       "ASCVD"), ["Ischemic heart disease", "Stroke", "Peripheral arterial disease"])],
 "Atrial fibrillation": [F("ablation, left atrial appendage", "treatment",
     ti("left atrial appendage", "pulmonary vein isolation", "catheter ablation"), ["Atrial fibrillation"])],
 "Rheumatic heart disease": [
     F("mitral stenosis", "name", ti("mitral stenosis", "mitral valve stenosis"),
       ["Rheumatic heart disease", "Valvular heart disease (non-rheumatic)"]),
     F("group A streptococcus", "cause", ti("group A streptococcus", "group A streptococcal", "Streptococcus pyogenes",
       "strep A", "streptococcal pharyngitis"), ["Rheumatic heart disease", "Acute glomerulonephritis", "Cellulitis"]),
     F("heart failure", "name", ti("heart failure", "HFpEF", "HFrEF"), HF)],
 "Aortic aneurysm": [F("aortic repair", "treatment",
     ti("endovascular aneurysm repair", "EVAR", "TEVAR", "thoracic endovascular", "aortic arch repair",
        "acute aortic syndrome", "aortic arch replacement"), ["Aortic aneurysm"])],
 "Peripheral arterial disease": [
     F("limb ischaemia and leg revascularisation", "name",
       ti("femoropopliteal", "infrainguinal", "limb ischemia", "limb ischaemia", "lower extremity revascularization",
          "lower extremity revascularisation", "below-the-knee", "peripheral artery", "peripheral arterial"),
       ["Peripheral arterial disease"]),
     F("atherosclerosis", "name", ti("atherosclerosis", "atherosclerotic", "atherosclerotic cardiovascular disease",
       "ASCVD"), ["Ischemic heart disease", "Stroke", "Peripheral arterial disease"])],
 "Pulmonary arterial hypertension": [F("pulmonary hypertension", "name", ti("pulmonary hypertension"),
     ["Pulmonary arterial hypertension", "COPD", "Interstitial lung disease & sarcoidosis", "Cardiomyopathy & myocarditis"])],
 "Cardiomyopathy & myocarditis": [F("heart failure", "name", ti("heart failure", "HFpEF", "HFrEF"), HF)],
 "Congenital heart disease": [F("named defects", "name",
     ti("coarctation", "patent ductus arteriosus", "Ebstein", "truncus arteriosus", "atrioventricular septal defect",
        "double outlet right ventricle"), ["Congenital heart disease", "Preterm birth complications"])],
 "Asthma": [F("wheeze", "name", "wheez*[ti]", ["Asthma", "Lower respiratory infections"])],
 "Migraine": [
     F("headache without its type", "name",
       "headache*[ti] NOT " + ti("cluster", "post-dural", "postdural", "post-traumatic", "posttraumatic",
                                  "post-dural puncture", "medication overuse"), ["Migraine", "Tension-type headache"]),
     F("CGRP", "treatment", ti("CGRP", "calcitonin gene-related peptide", "gepant", "gepants", "erenumab",
       "galcanezumab", "fremanezumab", "triptan", "triptans"), ["Migraine"])],
 "Tension-type headache": [F("headache without its type", "name",
     "headache*[ti] NOT " + ti("cluster", "post-dural", "postdural", "post-traumatic", "posttraumatic",
                                "post-dural puncture", "medication overuse"), ["Migraine", "Tension-type headache"])],
 "Depressive disorders": [F("antidepressants", "treatment", "antidepressant*[ti]",
     ["Depressive disorders", "Anxiety disorders"])],
 "Anxiety disorders": [
     F("PTSD and OCD (in GBD's anxiety disorders)", "name",
       ti("PTSD", "posttraumatic stress", "post-traumatic stress", "obsessive-compulsive", "obsessive compulsive",
          "OCD"), ["Anxiety disorders"]),
     F("anxiety without 'disorder'", "name", "anxiety[ti] OR anxious[ti] OR phobia*[ti] OR panic[ti]",
       ["Anxiety disorders"])],
 "Eating disorders": [F("binge eating, disordered eating", "name",
     ti("binge eating", "binge-eating", "ARFID", "avoidant/restrictive", "disordered eating", "anorexia"),
     ["Eating disorders"])],
 "Alcohol use disorders": [F("harmful drinking", "name",
     ti("heavy drinking", "binge drinking", "hazardous drinking", "harmful drinking", "problem drinking",
        "alcohol misuse", "unhealthy alcohol use", "naltrexone", "acamprosate", "alcohol-dependent"),
     ["Alcohol use disorders"])],
 "Opioid use disorders": [F("opioid treatments and overdose", "treatment",
     ti("buprenorphine", "methadone", "naloxone", "fentanyl", "overdose", "overdoses"),
     ["Opioid use disorders", "Cocaine use disorders", "Amphetamine use disorders"])],
 "Cannabis use disorders": [F("cannabis use", "name", ti("cannabis use", "marijuana use", "cannabis users",
     "cannabis smoking"), ["Cannabis use disorders"])],
 "Cocaine use disorders": [F("cocaine", "name", "cocaine[ti]", ["Cocaine use disorders"])],
 "Amphetamine use disorders": [F("methamphetamine, amphetamine", "name",
     ti("methamphetamine", "amphetamine", "amphetamines", "stimulant use", "psychostimulant use"),
     ["Amphetamine use disorders"])],
 "Conduct disorder": [F("antisocial and disruptive behaviour", "name",
     ti("antisocial behavior", "antisocial behaviour", "callous-unemotional", "externalizing", "externalising",
        "oppositional defiant", "juvenile delinquency", "disruptive behavior", "disruptive behaviour"),
     ["Conduct disorder"])],
 "Peptic ulcer disease": [
     F("H. pylori", "cause", ti("Helicobacter pylori", "H. pylori", "H pylori"),
       ["Peptic ulcer disease", "Stomach cancer", "Gastritis & duodenitis"]),
     F("upper GI bleeding", "name", ti("upper gastrointestinal bleeding", "upper GI bleeding",
       "upper gastrointestinal hemorrhage", "upper gastrointestinal haemorrhage", "non-variceal"),
       ["Peptic ulcer disease"])],
 "Gastritis & duodenitis": [F("H. pylori", "cause", ti("Helicobacter pylori", "H. pylori", "H pylori"),
     ["Peptic ulcer disease", "Stomach cancer", "Gastritis & duodenitis"])],
 "Stomach cancer": [F("H. pylori", "cause", ti("Helicobacter pylori", "H. pylori", "H pylori"),
     ["Peptic ulcer disease", "Stomach cancer", "Gastritis & duodenitis"])],
 "GERD": [
     F("reflux, heartburn, PPIs", "name", ti("heartburn", "laryngopharyngeal reflux", "reflux disease",
       "proton pump inhibitor", "proton pump inhibitors", "fundoplication"), ["GERD", "Peptic ulcer disease"]),
     F("Barrett's oesophagus", "name", "barrett*[ti]", ["GERD", "Esophageal cancer"])],
 "Esophageal cancer": [F("Barrett's oesophagus", "name", "barrett*[ti]", ["GERD", "Esophageal cancer"])],
 "Appendicitis": [F("appendectomy", "treatment", ti("appendectomy", "appendicectomy"), ["Appendicitis"])],
 "Gallstones & biliary disease": [F("cholecystectomy", "treatment", "cholecystectom*[ti]",
     ["Gallstones & biliary disease"])],
 "Abdominal hernia": [F("hernia repair", "treatment",
     "(hernioplasty[ti] OR herniorrhaphy[ti] OR \"hernia repair\"[ti]) NOT (hiatal[ti] OR hiatus[ti] OR diaphragmatic[ti])",
     ["Abdominal hernia"])],
 "Chronic kidney disease": [F("kidney transplant, glomerular diseases", "treatment",
     ti("kidney transplant", "kidney transplantation", "renal transplant", "renal transplantation",
        "kidney transplant recipients", "IgA nephropathy", "membranous nephropathy",
        "focal segmental glomerulosclerosis", "polycystic kidney"), ["Chronic kidney disease"])],
 "Acute glomerulonephritis": [
     F("glomerulonephritis without 'acute'", "name", "glomerulonephritis[ti]",
       ["Acute glomerulonephritis", "Chronic kidney disease"]),
     F("group A streptococcus", "cause", ti("group A streptococcus", "group A streptococcal", "Streptococcus pyogenes",
       "strep A", "streptococcal pharyngitis"), ["Rheumatic heart disease", "Acute glomerulonephritis", "Cellulitis"])],
 "Benign prostatic hyperplasia": [F("prostate surgery, LUTS", "treatment",
     ti("TURP", "transurethral resection of the prostate", "HoLEP", "holmium laser enucleation",
        "prostatic urethral lift", "lower urinary tract symptoms", "prostate artery embolization"),
     ["Benign prostatic hyperplasia"])],
 "Osteoarthritis": [F("joint replacement", "treatment",
     ti("arthroplasty", "joint replacement", "knee replacement", "hip replacement"), ["Osteoarthritis"])],
 "Gout": [F("hyperuricaemia", "name", "hyperuric*[ti] OR \"urate-lowering\"[ti] OR allopurinol[ti] OR febuxostat[ti]",
     ["Gout"])],
 "Glaucoma": [F("intraocular pressure, trabeculectomy", "name",
     ti("intraocular pressure", "trabeculectomy", "ocular hypertension", "minimally invasive glaucoma surgery"),
     ["Glaucoma"])],
 "Cataract": [F("cataract surgery terms", "treatment",
     ti("phacoemulsification", "intraocular lens", "intraocular lenses", "IOL"), ["Cataract"])],
 "Macular degeneration": [F("anti-VEGF, neovascularisation", "treatment",
     ti("choroidal neovascularization", "choroidal neovascularisation", "intravitreal", "anti-VEGF",
        "ranibizumab", "aflibercept", "faricimab"), ["Macular degeneration", "Type 2 diabetes", "Type 1 diabetes"])],
 "Hearing loss": [F("cochlear implants, hearing aids", "treatment",
     ti("cochlear implant", "cochlear implants", "cochlear implantation", "hearing aid", "hearing aids",
        "sensorineural"), ["Hearing loss"])],
 "Uterine fibroids": [F("myomectomy", "treatment", "myomectom*[ti]", ["Uterine fibroids"])],
 "Lung cancer": [F("lung nodules", "name", ti("pulmonary nodule", "pulmonary nodules", "lung nodule",
     "lung nodules"), ["Lung cancer"])],
 "Colorectal cancer": [F("colonoscopy, adenomas", "name", ti("colonoscopy", "colorectal adenoma",
     "colorectal adenomas", "colorectal polyp", "colorectal polyps", "adenoma detection"), ["Colorectal cancer"])],
 "Prostate cancer": [F("prostatectomy, PSA, PSMA", "treatment", ti("radical prostatectomy", "PSMA",
     "prostate biopsy", "prostate-specific antigen", "prostate specific antigen"), ["Prostate cancer"])],
 "Cervical cancer": [F("HPV", "cause", ti("HPV", "human papillomavirus", "papillomavirus"), ["Cervical cancer"])],
 "Leukemia": [F("CAR-T", "treatment", ti("CAR-T", "CAR T", "chimeric antigen receptor"),
     ["Leukemia", "Non-Hodgkin lymphoma", "Multiple myeloma"])],
 "Thyroid cancer": [F("thyroid nodules", "name", ti("thyroid nodule", "thyroid nodules"), ["Thyroid cancer"])],
 "Lip & oral cavity cancer": [F("head and neck cancer", "name", ti("head and neck cancer", "head and neck cancers",
     "head and neck squamous", "HNSCC", "oropharyngeal cancer", "oropharyngeal carcinoma"), HNC)],
 "Laryngeal cancer": [
     F("head and neck cancer", "name", ti("head and neck cancer", "head and neck cancers", "head and neck squamous",
       "HNSCC", "oropharyngeal cancer", "oropharyngeal carcinoma"), HNC),
     F("laryngectomy", "treatment", "laryngectom*[ti]", ["Laryngeal cancer"])],
 "Nasopharyngeal cancer": [F("head and neck cancer", "name", ti("head and neck cancer", "head and neck cancers",
     "head and neck squamous", "HNSCC", "oropharyngeal cancer", "oropharyngeal carcinoma"), HNC)],
 "Non-melanoma skin cancer": [F("actinic keratosis, Mohs", "name", "(keratos*[ti] AND actinic[ti]) OR Mohs[ti]",
     ["Non-melanoma skin cancer"])],
 "Bone cancer": [F("sarcoma without its type", "name", "sarcoma*[ti]", ["Bone cancer", "Soft tissue sarcoma"])],
 "Soft tissue sarcoma": [F("sarcoma without its type", "name", "sarcoma*[ti]", ["Bone cancer", "Soft tissue sarcoma"])],
 "Lower respiratory infections": [F("influenza and pneumonia pathogens", "name",
     ti("influenza", "Streptococcus pneumoniae", "pneumococcal", "pneumococcus", "Haemophilus influenzae"),
     ["Lower respiratory infections", "Meningitis"])],
 "Diarrheal diseases": [F("diarrhoeal pathogens", "name",
     ti("Campylobacter", "Cryptosporidium", "cryptosporidiosis", "Giardia", "giardiasis", "enterotoxigenic",
        "ETEC", "enteropathogenic", "Vibrio cholerae", "oral rehydration"), ["Diarrheal diseases"])],
 "Meningitis": [
     F("meningococcus", "name", ti("meningococcal", "meningococcus", "Neisseria meningitidis"), ["Meningitis"]),
     F("influenza and pneumonia pathogens", "name",
       ti("influenza", "Streptococcus pneumoniae", "pneumococcal", "pneumococcus", "Haemophilus influenzae"),
       ["Lower respiratory infections", "Meningitis"])],
 "Genital herpes": [F("herpes simplex without its type", "name",
     "(\"herpes simplex\"[ti] OR HSV[ti]) NOT (keratitis[ti] OR encephalitis[ti] OR \"type 1\"[ti] OR HSV-1[ti])",
     ["Genital herpes"])],
 "Otitis media": [F("ear tubes, middle ear effusion", "treatment",
     ti("tympanostomy", "ventilation tube", "ventilation tubes", "middle ear effusion", "grommets"), ["Otitis media"])],
 "Schistosomiasis": [F("praziquantel", "treatment", "praziquantel[ti]",
     ["Schistosomiasis", "Food-borne trematodiases", "Cysticercosis"])],
 "Lymphatic filariasis": [F("filarial", "name", "filaria*[ti]", ["Lymphatic filariasis", "Onchocerciasis"])],
 "Onchocerciasis": [F("filarial", "name", "filaria*[ti]", ["Lymphatic filariasis", "Onchocerciasis"])],
 "Ascariasis": [F("soil-transmitted helminths", "name", ti("soil-transmitted helminth", "soil-transmitted helminths",
     "soil transmitted helminth", "soil transmitted helminths", "STH", "geohelminth", "geohelminths",
     "intestinal helminth", "intestinal helminths", "intestinal nematode", "intestinal nematodes"), STH)],
 "Trichuriasis": [F("soil-transmitted helminths", "name", ti("soil-transmitted helminth", "soil-transmitted helminths",
     "soil transmitted helminth", "soil transmitted helminths", "STH", "geohelminth", "geohelminths",
     "intestinal helminth", "intestinal helminths", "intestinal nematode", "intestinal nematodes"), STH)],
 "Hookworm": [F("soil-transmitted helminths", "name", ti("soil-transmitted helminth", "soil-transmitted helminths",
     "soil transmitted helminth", "soil transmitted helminths", "STH", "geohelminth", "geohelminths",
     "intestinal helminth", "intestinal helminths", "intestinal nematode", "intestinal nematodes"), STH)],
 "Preterm birth complications": [F("preterm complications", "name",
     ti("necrotizing enterocolitis", "necrotising enterocolitis", "neonatal respiratory distress",
        "respiratory distress syndrome", "intraventricular hemorrhage", "intraventricular haemorrhage", "surfactant",
        "low birth weight", "neonatal intensive care", "NICU"), NEO)],
 "Neonatal encephalopathy": [F("cooling, resuscitation, neonatal seizures", "treatment",
     ti("therapeutic hypothermia", "neonatal resuscitation", "newborn resuscitation", "neonatal seizure",
        "neonatal seizures", "Helping Babies Breathe"), ["Neonatal encephalopathy", "Preterm birth complications"])],
 "Neonatal sepsis": [
     F("sepsis in newborns", "name", "sepsis[ti] AND (neonat*[ti] OR newborn*[ti] OR infant*[ti] OR NICU[ti])",
       ["Neonatal sepsis"]),
     F("group B streptococcus", "cause", ti("group B streptococcus", "group B streptococcal", "Streptococcus agalactiae",
       "GBS", "omphalitis"), ["Neonatal sepsis", "Maternal sepsis"])],
 "Maternal sepsis": [F("group B streptococcus", "cause", ti("group B streptococcus", "group B streptococcal",
     "Streptococcus agalactiae", "GBS", "omphalitis"), ["Neonatal sepsis", "Maternal sepsis"])],
 "Maternal hemorrhage": [F("uterotonics, atony", "treatment", ti("uterine atony", "uterotonic", "uterotonics",
     "carbetocin"), ["Maternal hemorrhage"])],
 "Invasive non-typhoidal Salmonella": [F("non-typhoidal Salmonella", "name",
     ti("Salmonella Typhimurium", "Salmonella enterica serovar Typhimurium", "Salmonella Enteritidis",
        "non-typhoidal Salmonella", "nontyphoidal Salmonella", "ST313"),
     ["Invasive non-typhoidal Salmonella", "Diarrheal diseases"])],
 "Chlamydia": [F("Chlamydia without its species", "name",
     "chlamydia*[ti] NOT (pneumoniae[ti] OR psittaci[ti] OR abortus[ti] OR pecorum[ti] OR suis[ti] OR muridarum[ti])",
     ["Chlamydia", "Trachoma"])],
 "Cellulitis": [
     F("skin and soft tissue infections", "name", ti("skin and soft tissue infection", "skin and soft tissue infections",
       "SSTI", "SSTIs"), ["Cellulitis"]),
     F("group A streptococcus", "cause", ti("group A streptococcus", "group A streptococcal", "Streptococcus pyogenes",
       "strep A", "streptococcal pharyngitis"), ["Rheumatic heart disease", "Acute glomerulonephritis", "Cellulitis"])],
 "Hypertensive heart disease": [F("heart failure", "name", ti("heart failure", "HFpEF", "HFrEF"), HF)],
 "Valvular heart disease (non-rheumatic)": [
     F("valve procedures", "treatment", ti("TAVR", "TAVI", "transcatheter aortic valve", "aortic valve replacement",
       "mitral valve repair", "transcatheter edge-to-edge", "mitral valve surgery", "valve replacement", "MitraClip"),
       ["Valvular heart disease (non-rheumatic)", "Rheumatic heart disease"]),
     F("mitral stenosis", "name", ti("mitral stenosis", "mitral valve stenosis"),
       ["Rheumatic heart disease", "Valvular heart disease (non-rheumatic)"]),
     F("heart failure", "name", ti("heart failure", "HFpEF", "HFrEF"), HF)],
 "Pneumoconiosis": [F("coal workers' disease", "name", ti("coal workers", "black lung",
     "progressive massive fibrosis"), ["Pneumoconiosis"])],
 "Alcohol-related liver disease": [F("cirrhosis without its cause", "name",
     "cirrho*[ti] OR " + ti("liver failure", "portal hypertension", "variceal", "hepatic encephalopathy",
                            "decompensated"), LIVER)],
 "Hepatitis B": [F("cirrhosis without its cause", "name",
     "cirrho*[ti] OR " + ti("liver failure", "portal hypertension", "variceal", "hepatic encephalopathy",
                            "decompensated"), LIVER)],
 "Hepatitis C": [F("cirrhosis without its cause", "name",
     "cirrho*[ti] OR " + ti("liver failure", "portal hypertension", "variceal", "hepatic encephalopathy",
                            "decompensated"), LIVER)],
 "Fatty liver disease (NAFLD/MASLD)": [F("cirrhosis without its cause", "name",
     "cirrho*[ti] OR " + ti("liver failure", "portal hypertension", "variceal", "hepatic encephalopathy",
                            "decompensated"), LIVER)],
 "Contact dermatitis": [F("hand eczema, patch tests", "name", ti("hand eczema", "hand dermatitis",
     "occupational dermatitis", "patch test", "patch testing"), ["Contact dermatitis", "Atopic dermatitis"])],
 "Seborrhoeic dermatitis": [F("Malassezia", "cause", "malassezia[ti]", ["Seborrhoeic dermatitis"])],
 "Refractive error (myopia etc.)": [F("glasses and contact lenses", "treatment",
     ti("spectacle", "spectacles", "eyeglasses", "eyeglass", "contact lens", "contact lenses", "orthokeratology"),
     ["Refractive error (myopia etc.)", "Presbyopia"])],
 "Presbyopia": [
     F("near vision, reading glasses", "name", ti("near vision", "reading glasses", "near visual acuity",
       "accommodation"), ["Presbyopia"]),
     F("glasses and contact lenses", "treatment", ti("spectacle", "spectacles", "eyeglasses", "eyeglass",
       "contact lens", "contact lenses", "orthokeratology"), ["Refractive error (myopia etc.)", "Presbyopia"])],
 "Dental caries": [F("fillings and pulp treatment", "treatment",
     ti("dental restoration", "dental restorations", "composite restoration", "composite restorations",
        "glass ionomer", "pulpotomy", "pulp capping", "silver diamine fluoride", "fluoride varnish"),
     ["Dental caries"])],
 "Periodontal disease": [F("periodontal without 'disease'", "name", "periodont*[ti] OR gingivitis[ti]",
     ["Periodontal disease"])],
 "Edentulism (tooth loss)": [F("implants and dentures", "treatment",
     ti("dental implant", "dental implants", "denture", "dentures", "implant-supported", "full-arch",
        "implant-retained", "overdenture", "overdentures"), ["Edentulism (tooth loss)"])],
 "Infertility": [F("assisted reproduction steps", "treatment",
     ti("embryo transfer", "ovarian stimulation", "frozen embryo", "oocyte retrieval", "poor ovarian response",
        "recurrent implantation failure", "azoospermia", "oligozoospermia", "semen quality"), ["Infertility"])],
 "Pelvic organ prolapse": [F("prolapse surgery and pessaries", "treatment",
     ti("sacrocolpopexy", "colpocleisis", "pessary", "pessaries", "sacrospinous"), ["Pelvic organ prolapse"])],
 "Miscarriage & abortion complications": [F("abortion care", "name",
     ti("medical abortion", "medication abortion", "induced abortion", "abortion care", "abortion"),
     ["Miscarriage & abortion complications"])],
 "Neonatal jaundice": [F("phototherapy, bilirubin", "treatment", "phototherapy[ti] OR bilirubin[ti]",
     ["Neonatal jaundice"])],
 "Sudden infant death syndrome": [F("sleep-related infant deaths", "name",
     ti("SUID", "SUDI", "sleep-related infant death", "sleep-related infant deaths", "sleep-related death",
        "sleep-related deaths", "unexplained infant death", "unexplained infant deaths"),
     ["Sudden infant death syndrome"])],
 "Malnutrition (protein-energy)": [F("wasting, therapeutic food", "treatment",
     ti("child wasting", "ready-to-use therapeutic food", "RUTF", "therapeutic feeding", "acute malnutrition",
        "severe acute malnutrition"), ["Malnutrition (protein-energy)"])],
 "Iron deficiency": [F("anaemia and iron treatment", "name",
     "(" + ti("iron supplementation", "intravenous iron", "oral iron", "ferric carboxymaltose", "iron sucrose",
              "ferrous sulfate", "iron fortification") + " OR anemia[ti] OR anaemia[ti]) NOT "
     + ti("sickle", "thalassemia", "thalassaemia", "aplastic", "kidney", "renal", "CKD", "cancer", "chemotherapy",
          "hemolytic", "haemolytic", "Fanconi", "Diamond-Blackfan"), ["Iron deficiency"])],
}
# The groups of the chart, by the same rule.
FIELDS["All ME/CFS"] = [F("chronic fatigue, PEM", "name",
    ti("chronic fatigue", "post-exertional malaise", "postexertional malaise", "post-viral fatigue",
       "postviral fatigue", "post-infectious fatigue", "postinfectious fatigue", "myalgic"), ["All ME/CFS"])]
FIELDS["Long COVID"] = [F("after COVID-19, without 'long COVID'", "name",
    ti("post-COVID", "post-COVID-19", "COVID-19 survivors", "COVID survivors", "after COVID-19", "following COVID-19",
       "after SARS-CoV-2", "persistent symptoms", "post-acute"), ["Long COVID"])]

# ---------------------------------------------------------------- trials: other names (rule 6a)
TFIELDS = {
 "Hypertensive heart disease": [TF("heart failure", "heart failure", HF)],
 "Cardiomyopathy & myocarditis": [TF("heart failure", "heart failure", HF)],
 "Valvular heart disease (non-rheumatic)": [TF("valve procedures", "TAVR OR TAVI OR transcatheter aortic valve "
     "OR mitral valve repair OR valve replacement", ["Valvular heart disease (non-rheumatic)", "Rheumatic heart disease"])],
 "Ischemic heart disease": [TF("PCI and atherosclerosis", "percutaneous coronary intervention OR atherosclerosis "
     "OR coronary stenosis", ["Ischemic heart disease", "Stroke", "Peripheral arterial disease"])],
 "Anxiety disorders": [TF("PTSD and OCD", "PTSD OR posttraumatic stress disorder OR obsessive-compulsive disorder",
     ["Anxiety disorders"]), TF("anxiety", "anxiety", ["Anxiety disorders"])],
 "Type 2 diabetes": [TF("diabetes without its type, prediabetes", "diabetes mellitus OR prediabetes",
     ["Type 2 diabetes", "Type 1 diabetes"])],
 "Osteoarthritis": [TF("joint replacement", "arthroplasty OR knee replacement OR hip replacement", ["Osteoarthritis"])],
 "Lower respiratory infections": [TF("influenza and pneumococcus", "influenza OR pneumococcal infections OR "
     "streptococcus pneumoniae", ["Lower respiratory infections", "Meningitis"])],
 "Meningitis": [TF("meningococcus", "meningococcal OR Neisseria meningitidis", ["Meningitis"]),
     TF("influenza and pneumococcus", "pneumococcal infections OR streptococcus pneumoniae OR haemophilus influenzae",
        ["Lower respiratory infections", "Meningitis"])],
 "Diarrheal diseases": [TF("diarrhoeal pathogens", "enterotoxigenic escherichia coli OR campylobacter OR "
     "cryptosporidiosis OR giardiasis", ["Diarrheal diseases"])],
 "Peptic ulcer disease": [TF("H. pylori", "helicobacter pylori", ["Peptic ulcer disease", "Stomach cancer",
     "Gastritis & duodenitis"]), TF("upper GI bleeding", "upper gastrointestinal bleeding", ["Peptic ulcer disease"])],
 "Gastritis & duodenitis": [TF("H. pylori", "helicobacter pylori", ["Peptic ulcer disease", "Stomach cancer",
     "Gastritis & duodenitis"])],
 "Iron deficiency": [TF("anaemia", "anemia", ["Iron deficiency"])],
 "Ascariasis": [TF("soil-transmitted helminths", "soil-transmitted helminthiasis OR helminthiasis OR "
     "intestinal worms", STH)],
 "Trichuriasis": [TF("soil-transmitted helminths", "soil-transmitted helminthiasis OR helminthiasis OR "
     "intestinal worms", STH)],
 "Hookworm": [TF("soil-transmitted helminths", "soil-transmitted helminthiasis OR helminthiasis OR "
     "intestinal worms", STH)],
 "Lip & oral cavity cancer": [TF("head and neck cancer", "head and neck cancer OR head and neck squamous cell "
     "carcinoma OR oropharyngeal cancer", HNC)],
 "Laryngeal cancer": [TF("head and neck cancer", "head and neck cancer OR head and neck squamous cell carcinoma "
     "OR oropharyngeal cancer", HNC)],
 "Nasopharyngeal cancer": [TF("head and neck cancer", "head and neck cancer OR head and neck squamous cell "
     "carcinoma OR oropharyngeal cancer", HNC)],
 "Edentulism (tooth loss)": [TF("implants and dentures", "dental implant OR denture", ["Edentulism (tooth loss)"])],
 "Chronic kidney disease": [TF("kidney transplant", "kidney transplantation OR kidney transplant", ["Chronic kidney disease"])],
 "Neonatal sepsis": [TF("sepsis in newborns", "sepsis AND (neonatal OR newborn OR neonate)", ["Neonatal sepsis"])],
 "Neonatal encephalopathy": [TF("cooling, neonatal seizures", "therapeutic hypothermia AND (neonatal OR newborn) OR "
     "neonatal seizures", ["Neonatal encephalopathy"])],
 "Tension-type headache": [TF("headache", "headache", ["Migraine", "Tension-type headache"])],
 "Conduct disorder": [TF("disruptive and antisocial behaviour", "oppositional defiant disorder OR disruptive behavior "
     "OR antisocial behavior OR callous-unemotional", ["Conduct disorder"])],
 "Cellulitis": [TF("skin and soft tissue infections", "skin and soft tissue infections OR skin infection",
     ["Cellulitis"])],
 "Invasive non-typhoidal Salmonella": [TF("Salmonella", "salmonella infections OR salmonella",
     ["Invasive non-typhoidal Salmonella", "Diarrheal diseases"])],
 "Acute glomerulonephritis": [TF("glomerulonephritis", "glomerulonephritis",
     ["Acute glomerulonephritis", "Chronic kidney disease"])],
 "Sudden infant death syndrome": [TF("infant sleep deaths", "sudden unexpected infant death OR SUID",
     ["Sudden infant death syndrome"])],
 "Presbyopia": [TF("near vision", "near vision OR reading glasses", ["Presbyopia"])],
 "All ME/CFS": [TF("chronic fatigue, PEM", "chronic fatigue OR post-exertional malaise OR post-viral fatigue",
     ["All ME/CFS"])],
 "Long COVID": [TF("after COVID-19", "post-COVID OR COVID-19 sequelae OR post-acute COVID-19",
     ["Long COVID"])],
}

# ---------------------------------------------------------------- burden slices (rule 6b)
# disease -> (what GBD counts elsewhere, GBD causes in our downloads that could be added, or [] if none)
SLICES = {
 "Fatty liver disease (NAFLD/MASLD)": ("GBD counts fatty liver disease only through cirrhosis; its liver cancers are "
     "'Liver cancer due to NASH'; its heart disease is in ischaemic heart disease", ["Liver cancer due to NASH"]),
 "Alcohol-related liver disease": ("its liver cancers are 'Liver cancer due to alcohol use'",
     ["Liver cancer due to alcohol use"]),
 "Hepatitis B": ("its liver cancers are 'Liver cancer due to hepatitis B'", ["Liver cancer due to hepatitis B"]),
 "Hepatitis C": ("its liver cancers are 'Liver cancer due to hepatitis C'", ["Liver cancer due to hepatitis C"]),
 "Type 2 diabetes": ("its kidney disease is 'Chronic kidney disease due to diabetes mellitus type 2'; its heart "
     "disease and stroke are in those causes", ["Chronic kidney disease due to diabetes mellitus type 2"]),
 "Type 1 diabetes": ("its kidney disease is 'Chronic kidney disease due to diabetes mellitus type 1'",
     ["Chronic kidney disease due to diabetes mellitus type 1"]),
 "Hypertensive heart disease": ("GBD reassigns many heart-failure deaths to it; kidney disease from high blood "
     "pressure is 'Chronic kidney disease due to hypertension'", []),
 "Periodontal disease": ("GBD counts severe periodontitis only; gingivitis has no burden", []),
 "Edentulism (tooth loss)": ("GBD counts complete tooth loss only (no natural teeth left)", []),
 "Malnutrition (protein-energy)": ("GBD's cause is wasting, kwashiorkor and marasmus; stunting is a risk factor", []),
 "Anxiety disorders": ("GBD's anxiety disorders include PTSD and OCD", []),
}

# ---------------------------------------------------------------- rule 8, test 1 candidates
# disease -> the cheap, proven measure (written before test 2 was computed)
FIX = {
 "Presbyopia": "reading glasses (WHO World report on vision, 2019)",
 "Refractive error (myopia etc.)": "glasses (WHO World report on vision, 2019)",
 "Iodine deficiency": "iodised salt (WHO/UNICEF)",
 "Vitamin A deficiency": "vitamin A supplements (WHO)",
 "Iron deficiency": "iron supplements and fortification (WHO)",
 "Measles": "vaccine (WHO immunisation programme)",
 "Diphtheria": "vaccine",
 "Tetanus": "vaccine",
 "Pertussis": "vaccine",
 "Hepatitis A": "vaccine",
 "Yellow fever": "vaccine",
 "Rabies": "post-exposure prophylaxis and dog vaccination",
 "Typhoid & paratyphoid": "typhoid conjugate vaccine",
 "Meningitis": "vaccines (meningococcal, pneumococcal, Hib)",
 "Diarrheal diseases": "oral rehydration salts, zinc and rotavirus vaccine",
 "Malnutrition (protein-energy)": "ready-to-use therapeutic food",
 "Neonatal jaundice": "phototherapy and anti-D immunoglobulin",
 "Syphilis": "benzathine penicillin",
 "Chlamydia": "doxycycline or azithromycin",
 "Trichomoniasis": "metronidazole",
 "Hepatitis C": "direct-acting antivirals (8-12 weeks, generic)",
 "Scabies": "ivermectin or permethrin",
 "Ascariasis": "albendazole",
 "Hookworm": "albendazole",
 "Schistosomiasis": "praziquantel",
 "Onchocerciasis": "ivermectin",
 "Trachoma": "azithromycin (SAFE strategy)",
 "Leprosy": "multidrug therapy",
}
# Considered and failing test 1 (written down with the reason): rheumatic heart disease (established disease needs
# surgery; penicillin prevents new cases only), trichuriasis (albendazole cures about a third), lymphatic filariasis
# (drugs do not reverse lymphoedema, which is most of the burden), malaria and gonorrhoea (drug resistance is a WHO
# priority), tuberculosis (six-month treatment, resistance), HIV (lifelong treatment), hepatitis B (vaccine does not
# help people already infected), cataract (surgery), cervical cancer (vaccine does not help women already infected).
# The same list with its reasons, for the fix page's table (added 2026-12-19, after the ratios of FIX were seen; the
# reasons are the ones written above).
NOT_FIX = {
 "Rheumatic heart disease": "established disease needs surgery; penicillin prevents new cases only",
 "Trichuriasis": "albendazole cures about a third",
 "Lymphatic filariasis": "drugs do not reverse lymphoedema, which is most of the burden",
 "Malaria": "drug resistance is a WHO priority",
 "Gonorrhea": "drug resistance is a WHO priority",
 "Tuberculosis": "six-month treatment; drug resistance",
 "HIV/AIDS": "lifelong treatment",
 "Hepatitis B": "the vaccine does not help people already infected",
 "Cataract": "needs surgery",
 "Cervical cancer": "the vaccine does not help women already infected",
}


# ================================================================ counting (run after the lists above were committed)
import csv
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "match_check_2026-12-18.csv")
GROUP_ROW = {"All ME/CFS": "All ME/CFS (classic + post-COVID)", "Long COVID": "Long COVID, incl. post-COVID ME"}


def own():
    """disease -> (papers query, trials NCT id set, chart row)."""
    import build_data as B
    import trial_check as T
    ds = B.diseases()
    pq = B.pubmed_queries()
    rows = {r["label"]: r for r in json.load(open(B.JSON))["rows"]}
    out = {}
    for name in set(FIELDS) | set(TFIELDS):
        if name in GROUP_ROW:
            q, sp, row = pq[name if name != "All ME/CFS" else "ME/CFS"], T.orig("ME/CFS" if name == "All ME/CFS" else name), rows[GROUP_ROW[name]]
            ids = set(B.trial_weights("ME/CFS" if name == "All ME/CFS" else name, sp))
        else:
            e = ds[name]; q, row = e["pm"], rows.get(name)   # None for the rows rule 7 left out
            ids = set(B.trial_weights(name, e["tr"], wide=name in B.TRIALS_WIDE)) if name not in B.TRIALS_NONE else set()
        out[name] = (q, ids, row)
    return out


def count():
    sys.path.insert(0, HERE)
    import trial_check as T
    from fetch import pubmed_count
    O = own()
    res = []
    for name, fs in FIELDS.items():
        q, ids, row = O[name]
        p = row["papers"]
        for f in fs:
            n = pubmed_count(f"(({f['pm']}) NOT ({q})) AND 2021:2025[edat]") / 5
            res.append(dict(disease=name, metric="papers", field=f["name"], kind=f["kind"], k=len(f["serves"]),
                            serves="; ".join(f["serves"]), count_per_year=round(n, 1), own_per_year=p["n"],
                            range_ratio=round(p["p95"] / p["sf"], 3)))
    for name, fs in TFIELDS.items():
        q, ids, row = O[name]
        t = row.get("trials") or {}
        for f in fs:
            st = [s for s in T.fetch("match_" + name + "_" + f["name"], "cond", f["cond"]) if T.in_range(s)]
            new = {T.parts(s)["brief"] and s["protocolSection"]["identificationModule"]["nctId"] for s in st} - ids
            res.append(dict(disease=name, metric="trials", field=f["name"], kind="trials", k=len(f["serves"]),
                            serves="; ".join(f["serves"]), count_per_year=round(len(new) / 5, 1),
                            own_per_year=t.get("n"), range_ratio=round(t["p95"] / t["sf"], 3) if t.get("sf") else None))
    for r in res:
        own_n, rr = r["own_per_year"], r["range_ratio"]
        up = (own_n + r["count_per_year"] / r["k"]) / own_n if own_n else float("inf")
        r["upper_bound_ratio"] = round(up, 2)
        r["needs_sample"] = int(rr is None or up > rr)
    keys = list(res[0])
    w = csv.DictWriter(open(OUT, "w", newline=""), fieldnames=keys); w.writeheader(); w.writerows(res)
    return res


# ================================================================ samples (rule 6a)
SEED = 1049733357   # secrets.randbits(32), drawn 2026-12-18
SAMPLES = os.path.join(HERE, "match_samples_2026-12-18.csv")
N_SAMPLE = 40


def screen():
    """(disease, metric) pairs whose fields together could move the dot outside its 90% range."""
    rows = list(csv.DictReader(open(OUT)))
    by = {}
    for r in rows:
        by.setdefault((r["disease"], r["metric"]), []).append(r)
    need = {}
    for key, rs in by.items():
        own_n = float(rs[0]["own_per_year"] or 0)
        rr = float(rs[0]["range_ratio"]) if rs[0]["range_ratio"] not in ("", "None") else None
        up = (own_n + sum(float(r["count_per_year"]) / int(r["k"]) for r in rs)) / own_n if own_n else float("inf")
        need[key] = (rr is None or up > rr, round(up, 2), rr)
    return need


def esearch_ids(term):
    import urllib.parse
    import urllib.request
    import time
    key = os.environ.get("NCBI_API_KEY")
    ids = []
    for y in range(2021, 2026):
        q = {"db": "pubmed", "term": f"({term}) AND {y}[edat]", "retmax": 10000, "retmode": "json",
             **({"api_key": key} if key else {})}
        for i in range(5):
            try:
                d = json.load(urllib.request.urlopen("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
                                                     + urllib.parse.urlencode(q), timeout=60)); break
            except Exception:
                time.sleep(2 ** i)
        ids += d["esearchresult"]["idlist"]
        time.sleep(0.12)
    return ids


def titles(ids):
    import urllib.parse
    import urllib.request
    key = os.environ.get("NCBI_API_KEY")
    q = {"db": "pubmed", "id": ",".join(ids), "retmode": "json", **({"api_key": key} if key else {})}
    d = json.load(urllib.request.urlopen("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?"
                                         + urllib.parse.urlencode(q), timeout=60))["result"]
    return {i: d[i]["title"] for i in ids if i in d}


def draw():
    """One sample per distinct field: papers from the field minus the own searches of every disease it serves for."""
    import random
    import trial_check as T
    O = own()
    need = screen()
    fields = {}
    for (d, m), (go, up, rr) in need.items():
        if not go:
            continue
        for f in (FIELDS if m == "papers" else TFIELDS)[d]:
            key = (m, f.get("pm") or f.get("cond"))
            fields.setdefault(key, dict(f, metric=m, diseases=[]))["diseases"].append(d)
    rng = random.Random(SEED)
    out = []
    for (m, q), f in sorted(fields.items()):
        if m == "papers":
            nots = " OR ".join(f"({O[d][0]})" for d in f["diseases"])
            ids = esearch_ids(f"({q}) NOT ({nots})")
            pick = rng.sample(ids, min(N_SAMPLE, len(ids)))
            tt = titles(pick)
            out += [dict(metric=m, field=f["name"], diseases="; ".join(f["diseases"]), serves="; ".join(f["serves"]),
                         id=i, text=tt.get(i, ""), label="") for i in pick]
        else:
            own_ids = set().union(*(O[d][1] for d in f["diseases"]))
            st = [s for s in T.fetch("match_" + f["diseases"][0] + "_" + f["name"], "cond", q) if T.in_range(s)]
            st = {s["protocolSection"]["identificationModule"]["nctId"]: s for s in st}
            ids = sorted(set(st) - own_ids)
            pick = rng.sample(ids, min(N_SAMPLE, len(ids)))
            for i in pick:
                p = T.parts(st[i])
                out.append(dict(metric=m, field=f["name"], diseases="; ".join(f["diseases"]),
                                serves="; ".join(f["serves"]), id=i,
                                text=p["brief"] + " || conditions: " + "; ".join(p["cond"]), label=""))
    w = csv.DictWriter(open(SAMPLES, "w", newline=""), fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    print(len(fields), "fields,", len(out), "items")



# Round 2 (user's request, 2026-12-18, after seeing round 1): where the 95% interval of a disease's corrected total
# was wide, 120 more items from each of its fields (4 times the sample in all, which roughly halves the interval).
SEED2 = 3571395068   # secrets.randbits(32), drawn 2026-12-18
N_MORE = 120
MORE = [("papers", "non-typhoidal Salmonella"), ("papers", "cannabis use"), ("papers", "group A streptococcus"),
        ("papers", "glomerulonephritis without 'acute'"), ("papers", "headache without its type"),
        ("trials", "PTSD and OCD"), ("trials", "anxiety"), ("trials", "head and neck cancer"),
        ("trials", "disruptive and antisocial behaviour")]


def draw_more():
    """Append N_MORE items per MORE field, drawn from the items not sampled yet, with round = 2."""
    import random
    import trial_check as T
    O = own()
    old = list(csv.DictReader(open(SAMPLES)))
    rng = random.Random(SEED2)
    out = []
    for m, name in MORE:
        f0 = next(r for r in old if r["metric"] == m and r["field"] == name)
        ds = f0["diseases"].split("; ")
        taken = {r["id"] for r in old if r["metric"] == m and r["field"] == name}
        f = next(x for x in (FIELDS if m == "papers" else TFIELDS)[ds[0]] if x["name"] == name)
        base = dict(metric=m, field=name, diseases=f0["diseases"], serves=f0["serves"], label="", round=2)
        if m == "papers":
            nots = " OR ".join(f"({O[d][0]})" for d in ds)
            ids = sorted(set(esearch_ids(f"({f['pm']}) NOT ({nots})")) - taken)
            pick = rng.sample(ids, min(N_MORE, len(ids)))
            tt = {}
            for i in range(0, len(pick), 200):
                tt.update(titles(pick[i:i + 200]))
            out += [dict(base, id=i, text=tt.get(i, "")) for i in pick]
        else:
            own_ids = set().union(*(O[d][1] for d in ds))
            st = [s for s in T.fetch("match_" + ds[0] + "_" + name, "cond", f["cond"]) if T.in_range(s)]
            st = {s["protocolSection"]["identificationModule"]["nctId"]: s for s in st}
            ids = sorted(set(st) - own_ids - taken)
            pick = rng.sample(ids, min(N_MORE, len(ids)))
            for i in pick:
                p = T.parts(st[i])
                out.append(dict(base, id=i, text=p["brief"] + " || conditions: " + "; ".join(p["cond"])))
    for r in old:
        r.setdefault("round", 1)
    keys = list(old[0])
    w = csv.DictWriter(open(SAMPLES, "w", newline=""), fieldnames=keys); w.writeheader(); w.writerows(old + out)
    print(len(out), "items added")


# Round 3 (user's request, 2026-12-18, after seeing option C applied): the pairs of disease and field that were not
# read because they could not move the dot on their own. Left unread, they made the correction one-sided (only
# diseases near or below the trend were read). Each gets its own sample of N_SAMPLE items from the field minus that
# disease's own search (the population its count in OUT describes), labelled for that disease only, round = 3.
# Fields already sampled for other diseases are drawn again, because their earlier samples left out other diseases'
# own searches instead of this one's. Diseases rule 7 left out are skipped.
SEED3 = 3235363864   # secrets.randbits(32), drawn 2026-12-18, before any round 3 item was seen


def unread():
    need = screen()
    return [r for r in csv.DictReader(open(OUT)) if not need[(r["disease"], r["metric"])][0]
            and r["disease"] not in RULE7_OUT]


def draw_unread():
    import random
    import trial_check as T
    O = own()
    old = list(csv.DictReader(open(SAMPLES)))
    rng = random.Random(SEED3)
    out = []
    for c in unread():
        d, m, name = c["disease"], c["metric"], c["field"]
        f = next(x for x in (FIELDS if m == "papers" else TFIELDS)[d] if x["name"] == name)
        base = dict(metric=m, field=name, diseases=d, serves=c["serves"], label="", round=3)
        if m == "papers":
            ids = sorted(set(esearch_ids(f"({f['pm']}) NOT ({O[d][0]})")))
            pick = rng.sample(ids, min(N_SAMPLE, len(ids)))
            tt = titles(pick) if pick else {}
            out += [dict(base, id=i, text=tt.get(i, "")) for i in pick]
        else:
            st = [s for s in T.fetch("match_" + d + "_" + name, "cond", f["cond"]) if T.in_range(s)]
            st = {s["protocolSection"]["identificationModule"]["nctId"]: s for s in st}
            ids = sorted(set(st) - O[d][1])
            pick = rng.sample(ids, min(N_SAMPLE, len(ids)))
            for i in pick:
                p = T.parts(st[i])
                out.append(dict(base, id=i, text=p["brief"] + " || conditions: " + "; ".join(p["cond"])))
    keys = list(old[0])
    w = csv.DictWriter(open(SAMPLES, "w", newline=""), fieldnames=keys); w.writeheader(); w.writerows(old + out)
    print(len(out), "items added for", len(unread()), "pairs")


# ================================================================ estimates from the labels (rule 6a)
# Labels (one reader, 2026-12-18), "about this disease" = the title's (or trial's) main subject is the condition
# as GBD counts it: its patients, causes, diagnosis, treatment or outcomes.
#   field for one disease:   1 = about it, h = partly (counts 0.5), 0 = not
#   field for several:       a, b, c, ... = about the n-th disease in `serves` (counts 1 for that one),
#                            s = shared by the diseases it serves (counts 1/k each), 0 = none of them
#   x = no title, left out
EXTRAS = os.path.join(HERE, "match_extras_2026-12-18.csv")


def value(label, disease, serves):
    if label in ("1", "h", "0"):
        return {"1": 1.0, "h": 0.5, "0": 0.0}[label]
    if label == "s":
        return 1 / len(serves)
    return 1.0 if serves[ord(label) - ord("a")] == disease else 0.0


def extras():
    """Estimated extra papers / trials a year per (disease, metric), from the counts and the labelled samples."""
    S = [r for r in csv.DictReader(open(SAMPLES)) if r["label"] != "x"]
    counts = list(csv.DictReader(open(OUT)))
    need = screen()
    out = []
    for (disease, metric), (flag, up, rr) in need.items():
        if not flag:
            continue
        own_n = float(next(r["own_per_year"] for r in counts if r["disease"] == disease and r["metric"] == metric) or 0)
        extra, parts = 0.0, []
        for c in counts:
            if c["disease"] != disease or c["metric"] != metric:
                continue
            serves = c["serves"].split("; ")
            labs = [r["label"] for r in S if r["metric"] == metric and r["field"] == c["field"]
                    and disease in r["diseases"].split("; ")]
            if not labs:
                continue
            share = sum(value(l, disease, serves) for l in labs) / len(labs)
            e = float(c["count_per_year"]) * share
            extra += e
            parts.append(f"{c['field']}: {float(c['count_per_year']):.0f}/yr x {share:.2f}")
        f = (own_n + extra) / own_n if own_n else float("inf")
        out.append(dict(disease=disease, metric=metric, own_per_year=own_n, extra_per_year=round(extra, 1),
                        factor=round(f, 2), range_ratio=rr, material=int(rr is None or f > rr), fields=" | ".join(parts)))
    out.sort(key=lambda r: (-r["material"], -r["factor"]))
    w = csv.DictWriter(open(EXTRAS, "w", newline=""), fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    return out


# ================================================================ corrections for the chart (option C, user's choice)
# Every disease whose fields were sampled gets, per metric, the papers or trials of each sampled field weighted by
# the mean label value of its sample (all three rounds), minus the items two of its fields share (overlap count x the
# mean of the two fields' values). shortfalls.py redraws each field's sample in every bootstrap draw, so the 90% ranges
# carry the labelling's sampling error. Since round 3 every field is sampled. The ME/CFS and long COVID groups: see the
# comment inside corrections(). extras() and decisions() still cover only the fields the screen flagged (the strict
# rules' record); the chart uses this file.
CORR = os.path.join(HERE, "match_corrections_2026-12-18.json")
RULE7_OUT = ["Hypertensive heart disease", "Sudden infant death syndrome", "Pressure ulcers"]   # rule 7 (c) sources
COVID = re.compile(r"covid|sars-cov|coronavirus", re.I)


def corrections():
    sys.path.insert(0, HERE)
    import trial_check as T
    from fetch import pubmed_count
    O = own()
    S = [r for r in csv.DictReader(open(SAMPLES)) if r["label"] != "x"]
    counts = list(csv.DictReader(open(OUT)))
    out = {}
    for name in sorted(set(FIELDS) | set(TFIELDS)):
        for m, FS in (("papers", FIELDS), ("trials", TFIELDS)):
            fl, sets = [], []
            for f in FS.get(name, []):
                items = [r for r in S if r["metric"] == m and r["field"] == f["name"] and name in r["diseases"].split("; ")]
                if not items:
                    continue
                c = next(c for c in counts if c["disease"] == name and c["metric"] == m and c["field"] == f["name"])
                serves = c["serves"].split("; ")
                e = dict(name=f["name"], count=float(c["count_per_year"]),
                         v=[round(value(r["label"], name, serves), 4) for r in items],
                         covid=[int(bool(COVID.search(r["text"]))) for r in items])
                if m == "papers":
                    e["q"] = f"({f['pm']}) NOT ({O[name][0]})"
                else:
                    st = [x for x in T.fetch("match_" + name + "_" + f["name"], "cond", f["cond"]) if T.in_range(x)]
                    sets.append({x["protocolSection"]["identificationModule"]["nctId"] for x in st} - O[name][1])
                fl.append(e)
            if not fl:
                continue
            ov = []
            for i in range(len(fl)):
                for j in range(i + 1, len(fl)):
                    if m == "papers":
                        n = pubmed_count(f"(({fl[i]['q']}) AND ({fl[j]['q']})) AND 2021:2025[edat]") / 5
                    else:
                        n = len(sets[i] & sets[j]) / 5
                    if n:
                        ov.append([round(n, 1), i, j])
            out.setdefault(name, {})[m] = {"fields": fl, "overlap": ov}
    rows = {}
    LCC, CLASSIC = "Long COVID + non-COVID ME/CFS", "Non-COVID (classic) ME/CFS"

    def nocovid(e):   # the same entry with the titles that name COVID-19 set to 0
        return {"fields": [dict(f, v=[0.0 if c else x for x, c in zip(f["v"], f["covid"])]) for f in e["fields"]],
                "overlap": e["overlap"]}
    # The group rows (2026-12-18, round 3 added a papers field for All ME/CFS and a trials field for long COVID):
    # an All ME/CFS field counts in full for the All ME/CFS row; for classic ME/CFS and for long COVID + classic
    # ME/CFS its titles that name COVID-19 count 0 (classic: they are not classic ME/CFS; long COVID + classic: the
    # long COVID search and field already hold them). A long COVID field counts for the long COVID row and for long
    # COVID + classic ME/CFS. Where long COVID + classic gets two fields of one kind (trials), they are added with no
    # overlap term: after the COVID titles of the ME/CFS field are set to 0, the two share almost no trials.
    for name, v in out.items():
        if name == "All ME/CFS":
            for m, e in v.items():
                rows.setdefault(GROUP_ROW[name], {})[m] = e
                rows.setdefault(CLASSIC, {})[m] = nocovid(e)
                rows.setdefault(LCC, {}).setdefault(m, {"fields": [], "overlap": []})["fields"] += nocovid(e)["fields"]
        elif name == "Long COVID":
            for m, e in v.items():
                rows.setdefault(GROUP_ROW[name], {})[m] = e
                rows.setdefault(LCC, {}).setdefault(m, {"fields": [], "overlap": []})["fields"] += [dict(f) for f in e["fields"]]
        else:
            rows[name] = v
    for r in rows.values():
        for m in r.values():
            for f in m["fields"]:
                f.pop("covid", None)
    fix = {k: m for k, (ratio, m) in rule8().items() if ratio < 0.1}
    json.dump({"rows": rows, "exclude": RULE7_OUT, "fix": fix}, open(CORR, "w"), ensure_ascii=False, indent=0)
    print(len(rows), "rows corrected;", len(fix), "tagged 'A fix exists'")


def extra(c, rng=None, draws=None):
    """Extra per year from one row-metric entry of the corrections: the point value, or `draws` values with each
    field's labels and count redrawn (bootstrap of the labels, Gamma noise on the 5-year count)."""
    import numpy as np
    if rng is None:
        mean = [sum(f["v"]) / len(f["v"]) for f in c["fields"]]
        return sum(f["count"] * m for f, m in zip(c["fields"], mean)) - sum(n * (mean[i] + mean[j]) / 2 for n, i, j in c["overlap"])
    mean = []
    tot = np.zeros(draws)
    for f in c["fields"]:
        v = np.array(f["v"])
        mu = v[rng.integers(0, len(v), (draws, len(v)))].mean(1)
        mean.append(mu)
        tot += rng.gamma(f["count"] * 5 + 0.5, 1.0, draws) / 5 * mu
    for n, i, j in c["overlap"]:
        tot -= n * (mean[i] + mean[j]) / 2
    return np.maximum(tot, 0)


# ================================================================ rules 7 and 8, and one decision table
HIC = ["AT", "AU", "BE", "CA", "CH", "DE", "DK", "ES", "FI", "FR", "GB", "IE", "IL", "IT", "JP", "KR", "NL", "NO",
       "NZ", "PL", "SE", "US"]   # the 22 high-income countries with national GBD data (not China, India, the EU)
DECISIONS = os.path.join(HERE, "match_decisions_2026-12-18.csv")

# Rule 7(b): known reason for a >5-fold spread among the 22 (judged per cause, 2026-12-18). Causes GBD counts as
# non-fatal (no deaths) cannot meet 7(c), which is about death records. Infections and NTDs are "infection".
REASON = {
 "Acute glomerulonephritis": "infection (mostly after streptococcal infection)",
 "Sickle cell disease": "genetics", "G6PD deficiency": "genetics", "Thalassemia": "genetics", "Down syndrome": "genetics",
 "Cleft lip & palate": "genetics", "Type 1 diabetes": "genetics", "Multiple sclerosis": "genetics and latitude",
 "Crohn's disease": "genetics and geography", "Ulcerative colitis": "genetics and geography",
 "Gallbladder & biliary tract cancer": "genetics and geography",
 "Opioid use disorders": "drug use", "Cocaine use disorders": "drug use", "Amphetamine use disorders": "drug use",
 "Alcohol use disorders": "alcohol", "Alcohol-related liver disease": "alcohol", "Laryngeal cancer": "alcohol and smoking",
 "Cardiomyopathy & myocarditis": "alcohol (alcoholic cardiomyopathy)",
 "Melanoma": "sunlight (geography)", "Non-melanoma skin cancer": "sunlight (geography)",
 "Iodine deficiency": "geography (iodine in soil)",
 "Peptic ulcer disease": "infection (H. pylori)", "Gastritis & duodenitis": "infection (H. pylori)",
 "Stomach cancer": "infection (H. pylori)", "Liver cancer": "infection (hepatitis B and C)",
 "Endocarditis": "infection", "Rheumatic heart disease": "infection", "Neonatal sepsis": "infection",
 "Maternal sepsis": "infection", "Lower respiratory infections": "infection",
}
NONFATAL = {"Polycystic ovary syndrome", "Cataract", "Presbyopia", "Macular degeneration", "Periodontal disease",
            "Uterine fibroids", "Gout", "Atopic dermatitis", "Dental caries", "Infertility", "ADHD", "Scabies",
            "Trachoma", "Vitamin A deficiency", "Edentulism (tooth loss)", "Refractive error (myopia etc.)"}
# Rule 7(c): a published source names death certification or reassigned codes for this cause. Only these were
# searched so far; the other causes that pass (a) and (b) are marked "not yet searched".
CODING = {
 "Hypertensive heart disease": "heart failure is GBD's largest garbage code and is redistributed to it at rates that "
     "differ by country (Naghavi et al., Popul Health Metr 2010, PMC3064613)",
 "Sudden infant death syndrome": "countries certify sudden infant deaths differently, and SIDS was moved to "
     "'unknown cause' and accidental suffocation (PMC6872710; CDC)",
 "Pressure ulcers": "rarely recorded as the underlying cause of death; recording differs by country "
     "(PubMed 16160463)",
}


def spread():
    """Rule 7(a): max/min share of all burden (of the 176) among the 22 countries, per cause."""
    C = json.load(open(os.path.join(HERE, "..", "burden_countries", "countries_interactive_2021-2025.json")))
    rows = json.load(open(os.path.join(HERE, "burden_interactive_2021-2025.json")))["rows"]
    dis = [i for i, r in enumerate(rows) if r["kind"] == "c"]
    out = {}
    tot = {c: sum(C["nat"][c]["d"][i] or 0 for i in dis) for c in HIC}
    for i in dis:
        sh = [(C["nat"][c]["d"][i] or 0) / tot[c] for c in HIC]
        out[rows[i]["label"]] = max(sh) / min(sh) if min(sh) > 0 else float("inf")
    return out


HIC_NAMES = ["Austria", "Australia", "Belgium", "Canada", "Switzerland", "Germany", "Denmark", "Spain", "Finland",
             "France", "United Kingdom", "Ireland", "Israel", "Italy", "Japan", "Republic of Korea", "Netherlands",
             "Norway", "New Zealand", "Poland", "Sweden", "United States of America"]


def rule8(digits=3, cands=None):
    """Rule 8(2) for the FIX candidates: DALY rate of the 22 pooled / world rate, GBD 2023 (populations from
    Number / Rate). Returns {disease: (ratio, measure)}; digits=None: the ratio unrounded (expanded/fix_adjust.py);
    cands: another {disease: text} than FIX (e.g. NOT_FIX)."""
    import glob
    import build_data as B
    ds = B.diseases()
    V = {}
    for f in glob.glob(os.path.join(HERE, "..", "gbd", "*.csv")):
        for r in csv.DictReader(open(f)):
            if (r["measure_name"].startswith("DALY") and r["year"] == "2023" and r["sex_name"] == "Both"
                    and r["age_name"] == "All ages"):
                V[(r["location_name"], r["cause_name"], r["metric_name"])] = float(r["val"])

    def pop(loc):
        for (l, c, m), v in V.items():
            if l == loc and m == "Number" and v > 1000 and V.get((l, c, "Rate"), 0) > 0:
                return v / V[(l, c, "Rate")] * 1e5
    P = sum(pop(h) for h in HIC_NAMES)
    PG = pop("Global")
    out = {}
    for lab, measure in (FIX if cands is None else cands).items():
        cs = ds[lab]["gbd"]
        hic = sum(V[(h, c, "Number")] for h in HIC_NAMES for c in cs) / P
        glo = sum(V[("Global", c, "Number")] for c in cs) / PG
        out[lab] = (hic / glo if digits is None else round(hic / glo, digits), measure)
    return out


PARENT = {  # rule 6 fix (ii): fields shared only among the types of one GBD parent
 "IBD without its type": "Inflammatory bowel disease",
 "soil-transmitted helminths": "Intestinal nematode infections",
 "headache without its type": "Headache disorders",
 "diabetes without its type": "Diabetes mellitus", "diabetes without its type, prediabetes": "Diabetes mellitus",
 "reflux, heartburn, PPIs": "Upper digestive system diseases",
}


def decisions(rule8=None):
    """One row per disease and group: what rules 6-8 say, before any change to the chart."""
    rows = json.load(open(os.path.join(HERE, "burden_interactive_2021-2025.json")))["rows"]
    S = [r for r in csv.DictReader(open(SAMPLES)) if r["label"] != "x"]
    counts = list(csv.DictReader(open(OUT)))
    ex = {(e["disease"], e["metric"]): e for e in csv.DictReader(open(EXTRAS))}
    sp = spread()
    rule8 = rule8 or {}
    back = {v: k for k, v in GROUP_ROW.items()}

    def prec(metric, field, d):
        labs = [r for r in S if r["metric"] == metric and r["field"] == field and d in r["diseases"].split("; ")]
        if not labs:
            return None
        sv = labs[0]["serves"].split("; ")
        v = sum(1 if l == "1" else .5 if l in ("h", "s") else 0 if l == "0" else (1 if sv[ord(l) - 97] == d else 0)
                for l in (r["label"] for r in labs))
        return v / len(labs)

    out = []
    for r in rows:
        name = back.get(r["label"], r["label"])
        o = {"disease": r["label"], "category": r["cat"]}
        verdict = []
        for m in METRICS_:
            e = ex.get((name, m))
            o[f"{m}_per_year"] = r[m].get("n0", r[m]["n"]) if r[m] else None   # own search, before any correction
            if not e:
                o[f"{m}_extra"], o[f"{m}_factor"], o[f"{m}_material"], o[f"{m}_fix"] = "", "", 0, ""
                continue
            o[f"{m}_extra"], o[f"{m}_factor"], o[f"{m}_material"] = e["extra_per_year"], e["factor"], int(e["material"])
            if e["material"] != "1":
                o[f"{m}_fix"] = ""
                continue
            fs = [c for c in counts if c["disease"] == name and c["metric"] == m and prec(m, c["field"], name) is not None]
            passing = [c["field"] for c in fs if prec(m, c["field"], name) >= .8]
            parents = {PARENT[c["field"]] for c in fs if c["field"] in PARENT}
            failing = [f"{c['field']} ({prec(m, c['field'], name):.0%})" for c in fs if prec(m, c["field"], name) < .8
                       and c["field"] not in PARENT]
            fix = []
            if passing:
                fix.append("add " + ", ".join(passing))
            if parents:
                fix.append("use parent " + ", ".join(sorted(parents)))
            if failing:
                fix.append("FAILS: " + ", ".join(failing))
            o[f"{m}_fix"] = "; ".join(fix)
            if failing:
                verdict.append(f"{m}: exclude unless a narrower search passes")
            else:
                verdict.append(f"{m}: fixable")
        s = sp.get(r["label"])
        o["rule7_spread"] = round(s, 1) if s not in (None, float("inf")) else ("" if s is None else "inf")
        if s is None or s <= 5:
            o["rule7"] = ""
        elif r["cat"] in ("Infectious", "NTD"):
            o["rule7"] = "known reason: infection"
        elif r["label"] in NONFATAL:
            o["rule7"] = "non-fatal: death records do not apply"
        elif r["label"] in REASON:
            o["rule7"] = "known reason: " + REASON[r["label"]]
        elif r["label"] in CODING:
            o["rule7"] = "EXCLUDE: " + CODING[r["label"]]
            verdict.append("rule 7: exclude")
        else:
            o["rule7"] = "no known reason; source not yet searched"
        o["a_fix_exists"] = rule8.get(r["label"], "")
        o["strict_outcome"] = "; ".join(verdict)
        out.append(o)
    # Rows the chart has since dropped (rule 7) keep their earlier line, so the reason stays on record.
    if os.path.exists(DECISIONS):
        have = {o["disease"] for o in out}
        out += [o for o in csv.DictReader(open(DECISIONS)) if o["disease"] not in have and o["disease"] in RULE7_OUT]
    w = csv.DictWriter(open(DECISIONS, "w", newline=""), fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    return out


METRICS_ = ("papers", "trials")

if __name__ == "__main__":
    sys.path.insert(0, HERE)
    if "--corrections" in sys.argv:
        corrections()
    if "--draw-unread" in sys.argv:
        draw_unread()
    if "--draw-more" in sys.argv:
        draw_more()
    elif "--draw" in sys.argv:
        draw()
    if "--extras" in sys.argv:
        for r in extras():
            print(f"{'MATERIAL' if r['material'] else '        '} {r['metric']:6s} {r['disease'][:36]:36s} own {r['own_per_year']:8.1f} "
                  f"+{r['extra_per_year']:7.1f}  x{r['factor']:<5} range {r['range_ratio']}  {r['fields']}")
    if "--decisions" in sys.argv:
        r8 = rule8()
        decisions({k: f"A fix exists: {m} (rate in 22 high-income countries {v} of world)" for k, (v, m) in r8.items()
                   if v < 0.1})
    if "--count" in sys.argv:
        for r in count():
            print(f"{r['metric']:6s} {r['disease'][:34]:34s} {r['field'][:34]:34s} {r['count_per_year']:8.1f} "
                  f"k{r['k']} own {r['own_per_year']} up {r['upper_bound_ratio']} rr {r['range_ratio']} "
                  f"{'SAMPLE' if r['needs_sample'] else ''}")
