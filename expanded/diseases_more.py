"""More GBD 2023 causes: every named disease that the first 120 left out (user's request, 2026-12-17).

The rule below was written before any count was fetched, and applied to all 349 GBD 2023 causes in ../gbd/.

A cause is ADDED if all of these hold:
1. It is a disease or health condition: not an injury, not a carrier state ("... trait"), not a single symptom
   (one complaint in one place: pruritus, low back pain, neck pain; added 2026-12-17, user's wording: a syndrome
   defined by a set of criteria, such as ME/CFS, migraine or premenstrual syndrome, is not a single symptom), not a way
   of dying ("indirect maternal deaths", "late maternal deaths", "maternal deaths aggravated by
   HIV/AIDS") and not harm from care ("adverse effects of medical treatment").
2. It is not vague: not a leftover group ("Other ...", "... other causes", "unspecified"), and not a bundle of
   different diseases named by organ or pathogen class ("Thyroid diseases", "Vascular intestinal disorders",
   "Fungal skin diseases", "Viral skin diseases", "Digestive / Urogenital / Musculoskeletal congenital anomalies",
   "Myelodysplastic, myeloproliferative, and other hematopoietic neoplasms", "Benign and in situ ... neoplasms").
3. A title search can find research on that condition and not much else (the rule the 120 already used). A search
   names the diagnosis, its synonyms and its defining forms (hypertensive heart disease: hypertension together with
   left ventricular hypertrophy, diastolic dysfunction, heart failure or remodelling), not its risk factors or
   prevention alone (so no safe-sleep research for SIDS). Whether a diagnosis is valid is not judged here: GBD's list
   is taken as given. Fails without testing: upper respiratory infections (research is spread over colds,
   pharyngitis, sinusitis, ...) and idiopathic intellectual disability (a title search cannot tell "idiopathic" apart
   from Down syndrome and other causes).
   Search check (fixed 2026-12-17 before any of its counts or samples), run on the diseases furthest from the papers
   trend in both directions (8 below, 8 above, each against its default trend, 176 diseases), on ME/CFS, and on
   hypertensive heart disease, tension-type headache and conduct disorder:
   a. Precision: in a random sample of 25 titles from the search (2021-2025), at least 80% are about the condition
      (borderline counts half).
   b. Completeness: a wider search, written down before counting, adds the next most common ways titles name the
      condition. If it adds more than half again and at least 80% of a sample of 25 of the titles it adds are about
      the condition, the wider search replaces the base and is checked once more. If the added titles are mostly off
      topic, the base stands.
   c. A cause fails rule 3 if no search passes a and b. Conduct disorder: the earlier session's wider searches gave
      159-296 papers a year against 68; it is checked again here by the same steps.
   Samples and verdicts: search_checks_2026-12-17.csv. Outcome: COVID-19 and pyoderma fail (left out; FAILED at the
   end); hypertensive heart disease uses its wider search; tension-type headache and conduct disorder pass and are
   added with their searches from diseases.py. All other searches stand. Trials searches were not checked.
4. Its 2023 burden is at least 10,000 DALYs (leprosy, the smallest of the 120, has 18,572). Below that the burden is
   close to zero after an outbreak ended or a disease was nearly eliminated, so research follows the past, not the
   present: Ebola (4 DALYs), Zika (104), guinea worm (0.2), Klinefelter (6,659) and Turner syndrome (9,361).
5. Parent and child causes are never both used, and nothing already in the 120 is counted twice. The parent is used
   when it is itself one named disease and its children are its types (pneumoconiosis, non-melanoma skin cancer,
   eye cancer, non-rheumatic valvular heart disease); the children are used when the parent is a grouping (oral
   disorders, nutritional deficiencies, maternal disorders, bacterial skin diseases). Children of causes already in
   the 120 stay out (myocarditis, hepatoblastoma, Burkitt lymphoma, the leukemia types, major depression, anorexia,
   the stroke types, the CKD and liver-cancer types).
   Dental caries sums the two caries causes, infertility the female and male causes.

"gh" (mainly low-income regions, measured against the all-diseases trend by default): set for the same kinds of
disease the 120 flag: neglected tropical diseases, vaccine-preventable childhood infections, invasive infections of
sub-Saharan Africa and South Asia, maternal and newborn conditions that kill mainly where care is poor, inherited
red-cell disorders and nutritional deficiencies. Everything else is "common worldwide".

Fields as in diseases.py, plus gh.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from diseases import ti, raw, D


def E(group, gbd, pm, cond, inc, exc=None, gh=False):
    return dict(group=group, gbd=gbd if isinstance(gbd, list) else [gbd], pm=pm, cond=cond, inc=inc, exc=exc, gh=gh)


# The 56 causes as listed before the search check (expanded/search_check.py tests these searches).
M0 = {
 # ---------------- infections ----------------
 "COVID-19": E("Infectious", "COVID-19",
    "(" + ti("COVID-19", "COVID 19", "SARS-CoV-2", "coronavirus disease 2019", "2019-nCoV") + " OR " + raw("COVID") + ")",
    "COVID-19 OR SARS-CoV-2", r"covid|sars-?cov-?2|coronavirus disease 2019|2019-ncov"),
 "Hepatitis A": E("Infectious", "Acute hepatitis A", '("hepatitis A"[ti] OR HAV[ti])', "hepatitis A",
    r"hepatitis a\b|(?-i:\bHAV\b)"),
 "Hepatitis E": E("Infectious", "Acute hepatitis E", '("hepatitis E"[ti] OR HEV[ti])', "hepatitis E",
    r"hepatitis e\b|(?-i:\bHEV\b)", gh=True),
 "Diphtheria": E("Infectious", "Diphtheria", "(" + raw("diphtheria") + ' OR "Corynebacterium diphtheriae"[ti])',
    "diphtheria", r"diphtheri", gh=True),
 "Tetanus": E("Infectious", "Tetanus",
    "(" + raw("tetanus") + ' OR "Clostridium tetani"[ti]) NOT ' + ti("tetanus toxin", "tetanus neurotoxin"),
    "tetanus", r"tetanus", gh=True),
 "Invasive non-typhoidal Salmonella": E("Infectious", "Invasive Non-typhoidal Salmonella (iNTS)",
    ti("invasive non-typhoidal Salmonella", "invasive nontyphoidal Salmonella", "invasive non-typhoidal salmonellosis",
       "iNTS disease", "non-typhoidal Salmonella bacteremia", "non-typhoidal Salmonella bacteraemia",
       "nontyphoidal Salmonella bacteremia", "nontyphoidal Salmonella bacteraemia", "Salmonella bacteremia",
       "Salmonella bacteraemia", "Salmonella bloodstream infection", "Salmonella bloodstream infections"),
    "invasive salmonella OR salmonella bacteremia OR non-typhoidal salmonella",
    r"invasive non-?typhoid|(?-i:\biNTS\b)|salmonella (bacter(a)?emia|sepsis|bloodstream)", gh=True),
 "Chlamydia": E("Infectious", "Chlamydial infection",
    ti("Chlamydia trachomatis", "chlamydial infection", "chlamydial infections", "chlamydia infection",
       "chlamydia infections", "genital chlamydia", "urogenital chlamydia"),
    "chlamydia", r"chlamydi", r"pneumoniae|psittac"),
 "Trichomoniasis": E("Infectious", "Trichomoniasis", ti("trichomoniasis", "Trichomonas vaginalis"),
    "trichomoniasis OR trichomonas", r"trichomon"),
 "Urinary tract infections": E("Infectious", "Urinary tract infections and interstitial nephritis",
    "(" + ti("urinary tract infection", "urinary tract infections", "interstitial nephritis", "tubulointerstitial nephritis")
    + " OR " + raw("cystitis", "pyelonephritis", "bacteriuria", "urosepsis", "UTI", "UTIs") + ") NOT "
    + ti("interstitial cystitis", "radiation cystitis", "hemorrhagic cystitis", "haemorrhagic cystitis"),
    "urinary tract infection OR cystitis OR pyelonephritis OR interstitial nephritis",
    r"urinary tract infection|(?-i:\bUTIs?\b)|cystitis|pyelonephritis|bacteriuria|urosepsis|interstitial nephritis",
    r"interstitial cystitis|bladder pain|radiation cystitis|h(a)?emorrhagic cystitis"),
 "Cellulitis": E("Infectious", "Cellulitis", raw("cellulitis", "erysipelas"), "cellulitis OR erysipelas",
    r"cellulitis|erysipelas"),
 "Pyoderma (impetigo, skin abscess)": E("Infectious", "Pyoderma",
    "(" + raw("impetigo", "folliculitis", "furunculosis", "furuncle", "furuncles", "carbuncle", "carbuncles", "pyoderma")
    + " OR " + ti("skin abscess", "skin abscesses", "cutaneous abscess", "cutaneous abscesses") + ") NOT "
    + ti("pyoderma gangrenosum", "folliculitis decalvans"),
    "impetigo OR skin abscess OR folliculitis OR furunculosis",
    r"impetigo|folliculitis|furunc|carbuncle|skin abscess|cutaneous abscess|pyoderma", r"gangrenosum|decalvans"),
 "Trichuriasis": E("NTD", "Trichuriasis", raw("trichuriasis", "trichuris", "whipworm", "whipworms"),
    "trichuriasis OR trichuris", r"trichur|whipworm", gh=True),
 # ---------------- cardiovascular, respiratory, digestive, kidney ----------------
 "Hypertensive heart disease": E("NCD", "Hypertensive heart disease",
    ti("hypertensive heart disease", "hypertensive heart diseases", "hypertensive cardiomyopathy",
       "hypertensive heart failure", "hypertensive left ventricular hypertrophy"),
    "hypertensive heart disease", r"hypertensive (heart|cardio)"),
 "Valvular heart disease (non-rheumatic)": E("NCD", "Non-rheumatic valvular heart disease",
    ti("aortic stenosis", "aortic valve stenosis", "calcific aortic valve disease", "calcific aortic stenosis",
       "aortic regurgitation", "aortic valve regurgitation", "mitral regurgitation", "mitral valve regurgitation",
       "mitral valve prolapse", "degenerative mitral", "tricuspid regurgitation", "valvular heart disease",
       "valvular heart diseases", "aortic valve disease", "mitral valve disease", "heart valve disease"),
    "aortic stenosis OR mitral regurgitation OR valvular heart disease OR aortic valve disease OR tricuspid regurgitation",
    r"aortic (valve )?(stenosis|regurgitation|insufficiency)|mitral (valve )?(regurgitation|insufficiency|prolapse)"
    r"|tricuspid (valve )?(regurgitation|insufficiency)|valv(ular|e) (heart )?disease|calcific aortic"),
 "Pneumoconiosis": E("NCD", "Pneumoconiosis",
    raw("pneumoconiosis", "pneumoconioses", "silicosis", "asbestosis", "berylliosis"),
    "pneumoconiosis OR silicosis OR asbestosis", r"pneumoconios|silicosis|asbestosis|berylliosis"),
 "Alcohol-related liver disease": E("NCD", "Cirrhosis due to alcohol",
    ti("alcoholic liver disease", "alcohol-related liver disease", "alcohol-associated liver disease",
       "alcoholic cirrhosis", "alcohol-related cirrhosis", "alcohol-associated cirrhosis", "alcoholic hepatitis",
       "alcohol-associated hepatitis", "alcohol-related hepatitis", "alcoholic steatohepatitis", "alcoholic liver diseases"),
    "alcoholic liver disease OR alcoholic hepatitis OR alcohol-related liver disease OR alcoholic cirrhosis",
    r"alcohol(ic|[- ]related|[- ]associated)\s+(liver|cirrhosis|hepatitis|steatohepatitis)|(?-i:\bArLD\b)"),
 "Gastritis & duodenitis": E("NCD", "Gastritis and duodenitis", raw("gastritis", "duodenitis"),
    "gastritis OR duodenitis", r"gastritis|duodenitis"),
 "Intestinal obstruction & ileus": E("NCD", "Paralytic ileus and intestinal obstruction",
    "(" + ti("intestinal obstruction", "bowel obstruction", "colonic obstruction", "intestinal pseudo-obstruction")
    + " OR " + raw("ileus", "volvulus", "intussusception") + ") NOT onchocerca[ti]",
    "intestinal obstruction OR ileus OR bowel obstruction OR volvulus OR intussusception",
    r"(intestinal|bowel|colonic) obstruction|ileus|volvulus|intussusception|pseudo-?obstruction", r"onchocerc"),
 "Acute glomerulonephritis": E("NCD", "Acute glomerulonephritis",
    ti("acute glomerulonephritis", "post-streptococcal glomerulonephritis", "poststreptococcal glomerulonephritis",
       "postinfectious glomerulonephritis", "post-infectious glomerulonephritis", "infection-related glomerulonephritis",
       "acute nephritic syndrome", "acute post-streptococcal glomerulonephritis"),
    "acute glomerulonephritis OR post-streptococcal glomerulonephritis",
    r"acute (post-?(streptococcal|infectious) )?glomerulonephritis|post-?(streptococcal|infectious) glomerulonephritis"
    r"|acute nephritic|infection-related glomerulonephritis"),
 # ---------------- mental and substance use ----------------
 "Cannabis use disorders": E("NCD", "Cannabis use disorders",
    ti("cannabis use disorder", "cannabis use disorders", "cannabis dependence", "cannabis addiction",
       "cannabis withdrawal", "marijuana dependence", "marijuana use disorder", "problematic cannabis use",
       "cannabis abuse", "cannabis-dependent"),
    "cannabis use disorder OR cannabis dependence OR marijuana dependence",
    r"cannabis (use disorder|dependen|addiction|withdrawal|abuse)|marijuana (use disorder|dependen|abuse)"),
 "Cocaine use disorders": E("NCD", "Cocaine use disorders",
    ti("cocaine use disorder", "cocaine use disorders", "cocaine dependence", "cocaine addiction", "cocaine abuse",
       "cocaine-dependent", "crack cocaine", "cocaine users"),
    "cocaine use disorder OR cocaine dependence", r"cocaine"),
 "Amphetamine use disorders": E("NCD", "Amphetamine use disorders",
    ti("methamphetamine use disorder", "methamphetamine use disorders", "amphetamine use disorder",
       "amphetamine use disorders", "methamphetamine dependence", "amphetamine dependence", "methamphetamine addiction",
       "methamphetamine users", "methamphetamine abuse", "amphetamine-type stimulant use", "methamphetamine-dependent"),
    "methamphetamine use disorder OR amphetamine use disorder OR methamphetamine dependence",
    r"(meth)?amphetamine.{0,20}(use|dependen|addict|abuse|disorder)"),
 "Premenstrual syndrome": E("NCD", "Premenstrual syndrome",
    ti("premenstrual syndrome", "premenstrual dysphoric disorder", "premenstrual symptoms", "premenstrual disorder",
       "premenstrual disorders", "premenstrual tension") + ' OR PMDD[ti]',
    "premenstrual syndrome OR premenstrual dysphoric disorder", r"premenstrual|(?-i:\bPMS\b|\bPMDD\b)"),
 # ---------------- skin ----------------
 "Contact dermatitis": E("NCD", "Contact dermatitis",
    ti("contact dermatitis", "contact eczema", "contact allergy", "contact allergies", "allergic contact",
       "irritant dermatitis"),
    "contact dermatitis", r"contact (dermatitis|eczema|allerg)|irritant dermatitis"),
 "Seborrhoeic dermatitis": E("NCD", "Seborrhoeic dermatitis",
    ti("seborrheic dermatitis", "seborrhoeic dermatitis", "seborrheic eczema", "seborrhoeic eczema") + " OR dandruff[ti]",
    "seborrheic dermatitis OR dandruff", r"seborrh(o)?eic (dermatitis|eczema)|dandruff"),
 "Pressure ulcers": E("NCD", "Decubitus ulcer",
    ti("pressure ulcer", "pressure ulcers", "pressure injury", "pressure injuries", "decubitus ulcer",
       "decubitus ulcers", "pressure sore", "pressure sores") + " OR " + raw("bedsore", "bedsores"),
    "pressure ulcer OR pressure injury OR decubitus ulcer", r"pressure (ulcer|injur|sore)|decubitus|bedsore"),
 # ---------------- eye and mouth ----------------
 "Refractive error (myopia etc.)": E("NCD", "Refraction disorders",
    "(" + raw("myopia", "myopic", "hyperopia", "hypermetropia", "astigmatism", "ametropia", "anisometropia")
    + " OR " + ti("refractive error", "refractive errors") + ")",
    "myopia OR hyperopia OR astigmatism OR refractive error",
    r"myopi|hyperopi|hypermetropi|astigmat|refractive error|ametropi|anisometropi"),
 "Presbyopia": E("NCD", "Near vision loss", raw("presbyopia", "presbyopic"), "presbyopia", r"presbyop"),
 "Dental caries": E("NCD", ["Caries of deciduous teeth", "Caries of permanent teeth"],
    "(" + raw("caries", "carious") + ' OR "tooth decay"[ti])', "dental caries OR tooth decay",
    r"caries|carious|tooth decay"),
 "Periodontal disease": E("NCD", "Periodontal diseases",
    "(" + raw("periodontitis") + " OR " + ti("periodontal disease", "periodontal diseases") + ")",
    "periodontitis OR periodontal disease", r"periodont"),
 "Edentulism (tooth loss)": E("NCD", "Edentulism",
    "(" + raw("edentulism", "edentulous") + " OR " + ti("tooth loss", "teeth loss", "complete denture",
                                                         "complete dentures") + ")",
    "edentulous OR tooth loss OR edentulism", r"edentul|tooth loss|teeth loss|complete denture"),
 # ---------------- women's health, maternal and newborn ----------------
 "Infertility": E("NCD", ["Female infertility", "Male infertility"],
    "(" + raw("infertility", "infertile", "subfertility", "subfertile", "IVF", "ICSI") + " OR "
    + ti("in vitro fertilization", "in vitro fertilisation", "intracytoplasmic sperm injection",
         "assisted reproduction", "assisted reproductive technology", "assisted reproductive technologies") + ")",
    "infertility OR subfertility OR in vitro fertilization",
    r"infertil|subfertil|in vitro fertili|(?-i:\bIVF\b|\bICSI\b)|intracytoplasmic|assisted reproduct"),
 "Pelvic organ prolapse": E("NCD", "Genital prolapse",
    ti("pelvic organ prolapse", "uterine prolapse", "vaginal prolapse", "vaginal vault prolapse", "genital prolapse",
       "uterovaginal prolapse") + " OR " + raw("cystocele", "rectocele"),
    "pelvic organ prolapse OR uterine prolapse",
    r"pelvic organ prolapse|uterine prolapse|vaginal (vault )?prolapse|genital prolapse|uterovaginal|cystocele|rectocele"
    r"|(?-i:\bPOP\b)"),
 "Ectopic pregnancy": E("Maternal/neonatal", "Ectopic pregnancy",
    ti("ectopic pregnancy", "ectopic pregnancies", "tubal pregnancy", "cesarean scar pregnancy",
       "caesarean scar pregnancy", "cornual pregnancy", "interstitial pregnancy"),
    "ectopic pregnancy", r"ectopic pregnan|tubal pregnan|scar pregnan|cornual pregnan|interstitial pregnan"),
 "Miscarriage & abortion complications": E("Maternal/neonatal", "Maternal abortion and miscarriage",
    raw("miscarriage", "miscarriages") + " OR " + ti("pregnancy loss", "spontaneous abortion", "missed abortion",
       "incomplete abortion", "septic abortion", "unsafe abortion", "post-abortion", "early pregnancy failure"),
    "miscarriage OR pregnancy loss OR spontaneous abortion OR incomplete abortion",
    r"miscarriage|pregnancy loss|spontaneous abortion|incomplete abortion|missed abortion|septic abortion|unsafe abortion"
    r"|post-?abortion|early pregnancy failure"),
 "Obstructed labour & uterine rupture": E("Maternal/neonatal", "Maternal obstructed labor and uterine rupture",
    ti("obstructed labor", "obstructed labour", "uterine rupture", "ruptured uterus", "obstetric fistula",
       "obstetric fistulae", "vesicovaginal fistula", "labor dystocia", "labour dystocia", "shoulder dystocia",
       "cephalopelvic disproportion", "prolonged labor", "prolonged labour"),
    "obstructed labor OR uterine rupture OR obstetric fistula OR dystocia",
    r"obstructed lab|uterine rupture|ruptured uterus|obstetric fistula|vesico-?vaginal fistula|dystocia|cephalopelvic"
    r"|prolonged lab", gh=True),
 "Maternal sepsis": E("Maternal/neonatal", "Maternal sepsis and other maternal infections",
    ti("maternal sepsis", "puerperal sepsis", "puerperal infection", "puerperal infections", "puerperal fever",
       "postpartum infection", "postpartum infections", "postpartum sepsis", "postpartum endometritis",
       "post-cesarean endometritis", "obstetric sepsis", "peripartum infection", "chorioamnionitis",
       "intraamniotic infection", "intra-amniotic infection"),
    "puerperal sepsis OR chorioamnionitis OR postpartum infection OR maternal sepsis",
    r"puerperal (sepsis|infection|fever)|maternal sepsis|postpartum (sepsis|infection|endometritis)|chorioamnionitis"
    r"|intra-?amniotic infection|obstetric sepsis|peripartum infection", gh=True),
 "Neonatal jaundice": E("Maternal/neonatal", "Hemolytic disease and other neonatal jaundice",
    "((" + raw("hyperbilirubinemia", "hyperbilirubinaemia", "jaundice") + ") AND ("
    + raw("neonat*", "newborn*", "infant*", "preterm") + ")) OR "
    + ti("hemolytic disease of the newborn", "haemolytic disease of the newborn", "hemolytic disease of the fetus and newborn",
         "haemolytic disease of the fetus and newborn", "kernicterus", "bilirubin encephalopathy"),
    "neonatal jaundice OR neonatal hyperbilirubinemia OR hemolytic disease of the newborn",
    r"jaundice|hyperbilirubin|kernicterus|h(a)?emolytic disease of the (fetus|newborn)", gh=True),
 "Sudden infant death syndrome": E("Maternal/neonatal", "Sudden infant death syndrome",
    ti("sudden infant death", "sudden infant deaths", "sudden unexpected infant death", "sudden unexpected infant deaths",
       "sudden unexpected death in infancy", "cot death", "crib death") + " OR SIDS[ti]",
    "sudden infant death", r"sudden (unexpected )?infant death|(?-i:\bSIDS\b|\bSUID\b)|cot death|crib death"),
 # ---------------- congenital, blood, nutrition ----------------
 "Cleft lip & palate": E("NCD", "Orofacial clefts",
    ti("cleft lip", "cleft palate", "orofacial cleft", "orofacial clefts", "oral cleft", "oral clefts"),
    "cleft lip OR cleft palate", r"cleft (lip|palate)|orofacial cleft|oral cleft"),
 "G6PD deficiency": E("NCD", "G6PD deficiency",
    ti("G6PD deficiency", "G6PD-deficient", "G6PD deficient", "glucose-6-phosphate dehydrogenase deficiency",
       "glucose-6-phosphate dehydrogenase deficient") + " OR favism[ti]",
    "G6PD deficiency", r"g6pd|glucose-6-phosphate dehydrogenase defic|favism", gh=True),
 "Malnutrition (protein-energy)": E("Nutritional", "Protein-energy malnutrition",
    raw("malnutrition", "undernutrition", "malnourished", "undernourished", "kwashiorkor", "marasmus"),
    "malnutrition OR undernutrition OR kwashiorkor OR marasmus",
    r"malnutrition|undernutrition|malnourish|undernourish|kwashiorkor|marasmus", gh=True),
 "Iron deficiency": E("Nutritional", "Dietary iron deficiency",
    ti("iron deficiency", "iron-deficiency", "iron deficient", "iron-deficient"),
    "iron deficiency OR iron deficiency anemia", r"iron[- ]deficien", gh=True),
 "Iodine deficiency": E("Nutritional", "Iodine deficiency",
    ti("iodine deficiency", "iodine deficient", "iodine-deficient", "iodine nutrition", "iodine status",
       "iodine supplementation", "iodized salt", "iodised salt", "endemic goiter", "endemic goitre") + " OR cretinism[ti]",
    "iodine deficiency OR goiter",
    r"iodine[- ](deficien|nutrition|status|supplement)|iodi[sz]ed salt|endemic goit|cretinism", gh=True),
 "Vitamin A deficiency": E("Nutritional", "Vitamin A deficiency",
    ti("vitamin A deficiency", "vitamin A supplementation", "vitamin A status", "hypovitaminosis A")
    + " OR xerophthalmia[ti]",
    "vitamin A deficiency OR xerophthalmia", r"vitamin a (deficien|supplement|status)|xerophthalmia|hypovitaminosis a",
    gh=True),
 # ---------------- cancers ----------------
 "Lip & oral cavity cancer": E("Cancer", "Lip and oral cavity cancer",
    ti("oral cancer", "oral cancers", "oral cavity cancer", "oral cavity cancers", "oral squamous cell carcinoma",
       "oral cavity squamous cell carcinoma", "oral carcinoma", "mouth cancer", "tongue cancer",
       "tongue squamous cell carcinoma", "lip cancer", "buccal mucosa cancer", "gingival squamous cell carcinoma")
    + " OR OSCC[ti]",
    "oral cancer OR oral cavity cancer OR oral squamous cell carcinoma OR tongue cancer",
    r"oral (cavity )?(cancer|carcinoma|squamous)|mouth (cancer|neoplasm)|tongue (cancer|carcinoma|squamous)"
    r"|lip (cancer|carcinoma)|(?-i:\bOSCC\b)|buccal (mucosa )?(cancer|carcinoma)|gingival (cancer|carcinoma|squamous)"),
 "Nasopharyngeal cancer": E("Cancer", "Nasopharynx cancer",
    ti("nasopharyngeal carcinoma", "nasopharyngeal carcinomas", "nasopharyngeal cancer", "nasopharyngeal cancers",
       "nasopharynx cancer", "nasopharynx carcinoma"),
    "nasopharyngeal carcinoma OR nasopharyngeal cancer", r"nasopharyn(x|geal).{0,20}(cancer|carcinoma|neoplasm)"),
 "Laryngeal cancer": E("Cancer", "Larynx cancer",
    ti("laryngeal cancer", "laryngeal cancers", "laryngeal carcinoma", "laryngeal squamous cell carcinoma",
       "larynx cancer", "cancer of the larynx", "laryngeal neoplasms"),
    "laryngeal cancer OR larynx cancer", r"laryn(x|geal).{0,30}(cancer|carcinoma|neoplasm)|(cancer|carcinoma) of the larynx"),
 "Gallbladder & biliary tract cancer": E("Cancer", "Gallbladder and biliary tract cancer",
    ti("gallbladder cancer", "gallbladder carcinoma", "gall bladder cancer", "biliary tract cancer",
       "biliary tract cancers", "biliary tract carcinoma", "biliary cancer", "bile duct cancer", "ampullary cancer",
       "ampullary carcinoma") + " OR " + raw("cholangiocarcinoma", "cholangiocarcinomas"),
    "gallbladder cancer OR cholangiocarcinoma OR biliary tract cancer",
    r"gall ?bladder (cancer|carcinoma|neoplasm|adenocarcinoma)|biliary (tract )?(cancer|carcinoma|neoplasm)"
    r"|cholangiocarcinoma|bile duct (cancer|carcinoma)|ampullary (cancer|carcinoma)"),
 "Uterine cancer": E("Cancer", "Uterine cancer",
    ti("endometrial cancer", "endometrial cancers", "endometrial carcinoma", "endometrial adenocarcinoma",
       "uterine cancer", "uterine carcinoma", "uterine corpus cancer", "uterine sarcoma", "uterine carcinosarcoma",
       "uterine serous carcinoma"),
    "endometrial cancer OR uterine cancer",
    r"endometri(al|um).{0,15}(cancer|carcinoma|neoplasm)|uter(ine|us).{0,15}(cancer|carcinoma|sarcoma|neoplasm)", r"cervi"),
 "Non-melanoma skin cancer": E("Cancer", "Non-melanoma skin cancer",
    ti("basal cell carcinoma", "basal cell carcinomas", "cutaneous squamous cell carcinoma",
       "cutaneous squamous cell carcinomas", "non-melanoma skin cancer", "nonmelanoma skin cancer",
       "non-melanoma skin cancers", "keratinocyte carcinoma", "keratinocyte carcinomas", "keratinocyte cancer",
       "skin squamous cell carcinoma"),
    "basal cell carcinoma OR cutaneous squamous cell carcinoma OR non-melanoma skin cancer",
    r"basal cell carcinoma|cutaneous squamous|skin squamous|non-?melanoma skin|keratinocyte (carcinoma|cancer)"
    r"|(?-i:\bBCC\b|\bcSCC\b)"),
 "Eye cancer": E("Cancer", "Eye cancer",
    raw("retinoblastoma", "retinoblastomas") + " OR " + ti("uveal melanoma", "ocular melanoma", "choroidal melanoma",
       "conjunctival melanoma", "ocular surface squamous neoplasia", "eye cancer"),
    "retinoblastoma OR uveal melanoma",
    r"retinoblastoma|uveal melanoma|ocular melanoma|choroidal melanoma|conjunctival (melanoma|squamous)"
    r"|ocular surface squamous|eye cancer"),
 "Hodgkin lymphoma": E("Cancer", "Hodgkin lymphoma",
    "(" + ti("Hodgkin lymphoma", "Hodgkin lymphomas", "Hodgkin's lymphoma", "Hodgkin disease", "Hodgkin's disease",
             "classical Hodgkin", "classic Hodgkin") + ") NOT " + ti("non-Hodgkin", "non-Hodgkin's", "nonHodgkin"),
    "Hodgkin lymphoma OR Hodgkin disease", r"(?<!non-)(?<!non )(?<!non)hodgkin"),
 "Bone cancer": E("Cancer", "Malignant neoplasm of bone and articular cartilage",
    raw("osteosarcoma", "osteosarcomas", "chondrosarcoma", "chondrosarcomas", "chordoma", "chordomas") + " OR "
    + ti("Ewing sarcoma", "Ewing's sarcoma", "Ewing sarcomas", "bone sarcoma", "bone sarcomas", "primary bone cancer",
         "primary bone tumor", "primary bone tumors", "malignant bone tumor", "malignant bone tumors"),
    "osteosarcoma OR Ewing sarcoma OR chondrosarcoma OR bone sarcoma",
    r"osteosarcoma|ewing|chondrosarcoma|bone sarcoma|chordoma|primary bone (cancer|tumou?r)|malignant bone tumou?r"),
 "Soft tissue sarcoma": E("Cancer", "Soft tissue and other extraosseous sarcomas",
    ti("soft tissue sarcoma", "soft tissue sarcomas", "soft-tissue sarcoma", "soft-tissue sarcomas",
       "synovial sarcoma", "undifferentiated pleomorphic sarcoma") + " OR "
    + raw("rhabdomyosarcoma", "rhabdomyosarcomas", "liposarcoma", "liposarcomas", "leiomyosarcoma", "leiomyosarcomas",
          "angiosarcoma", "angiosarcomas", "myxofibrosarcoma"),
    "soft tissue sarcoma OR rhabdomyosarcoma OR liposarcoma OR leiomyosarcoma OR synovial sarcoma",
    r"soft[- ]tissue sarcoma|rhabdomyosarcoma|liposarcoma|leiomyosarcoma|synovial sarcoma|pleomorphic sarcoma"
    r"|angiosarcoma|myxofibrosarcoma"),
 "Neuroblastoma": E("Cancer", "Neuroblastoma and other peripheral nervous cell tumors",
    "(" + raw("neuroblastoma", "neuroblastomas", "ganglioneuroblastoma") + ") NOT "
    + raw("SH-SY5Y", "N2a", "Neuro-2a", "Neuro2a"),
    "neuroblastoma", r"neuroblastoma"),
}

# After the search check (search_checks_2026-12-17.csv): the final list.
# Failed rule 3 (no search with at least 80% of titles on topic, also after one fix written down before counting):
FAILED = {
    "COVID-19": "56% on topic; 72% after leaving out titles naming the pandemic, lockdowns or the COVID era "
                "(many titles use COVID-19 as a time period or setting)",
    "Pyoderma (impetigo, skin abscess)": "44% on topic; 54% after narrowing folliculitis and leaving out dogs "
                                         "(furuncular myiasis, eosinophilic and drug folliculitis, other infections)",
}
M = {k: v for k, v in M0.items() if k not in FAILED}
# Hypertensive heart disease: the wider search added 2.65 times the base with 86% of added titles on topic, so it
# replaces the base (about 89% on topic overall).
M["Hypertensive heart disease"] = dict(M0["Hypertensive heart disease"], pm=M0["Hypertensive heart disease"]["pm"]
    + ' OR ((hypertensive[ti] OR hypertension[ti]) AND ' + ti("left ventricular hypertrophy", "heart failure",
    "cardiac remodeling", "cardiac remodelling", "cardiac hypertrophy", "diastolic dysfunction") + " NOT "
    + ti("pulmonary hypertension", "pulmonary arterial hypertension") + ")")
# Tension-type headache and conduct disorder pass rule 3 with the searches of diseases.py (left out of the 120 by an
# earlier session for their searches).
for k in ("Tension-type headache", "Conduct disorder"):
    M[k] = dict(D[k], gh=False)
