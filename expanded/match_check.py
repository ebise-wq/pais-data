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
