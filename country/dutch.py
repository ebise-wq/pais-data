"""Dutch copy of the Netherlands' page (docs/country-nl-nl.html), made from the finished English page (docs/country-nl.html)
on every build, so its numbers and layout can never differ from it.

translate(page) replaces the English texts below one by one. A text that is no longer on the English page (someone
changed it) stays English on the Dutch page and is named in a warning during the build: update its line here.
Words: ME/CVS, ziektelast (disease burden), tekort (shortfall), trendlijn. The model's citation stays as it is.
The funding chart's Dutch copy is made by funding_over_time/analyse.py (amounts_nl_dutch.png).
"""
import json
import re

CITE = "Rozendal, 2026. ME/CFS burden model."

COUNTRY = {"WORLD": "Wereld", "US": "Verenigde Staten", "GB": "Verenigd Koninkrijk", "DE": "Duitsland", "CN": "China",
           "JP": "Japan", "FR": "Frankrijk", "IT": "Italië", "CA": "Canada", "AU": "Australië", "ES": "Spanje",
           "NL": "Nederland", "KR": "Zuid-Korea", "IN": "India", "BR": "Brazilië", "SE": "Zweden", "CH": "Zwitserland",
           "BE": "België", "NO": "Noorwegen", "DK": "Denemarken", "PL": "Polen", "IL": "Israël", "IE": "Ierland",
           "NZ": "Nieuw-Zeeland", "FI": "Finland", "AT": "Oostenrijk", "EU": "Europese Unie", "GR": "Griekenland",
           "PT": "Portugal"}

CATEGORY = {"Cancer": "Kanker", "Infectious": "Infectieziekte", "ME/CFS or Long Covid": "ME/CVS of Long Covid",
            "Maternal/neonatal": "Zwangerschap en pasgeborenen", "NCD": "Niet-overdraagbare ziekte",
            "NTD": "Verwaarloosde tropische ziekte", "Nutritional": "Voedingstekort"}

DISEASE = {
    "Neonatal encephalopathy": "Hersenschade door zuurstoftekort bij de geboorte", "Rheumatic heart disease": "Reumatische hartziekte",
    "Neonatal sepsis": "Sepsis bij pasgeborenen", "Ascariasis": "Spoelworminfectie", "Scabies": "Schurft",
    "Lymphatic filariasis": "Lymfatische filariasis", "Onchocerciasis": "Rivierblindheid", "Typhoid & paratyphoid": "Buiktyfus en paratyfus",
    "Pertussis": "Kinkhoest", "Measles": "Mazelen", "Peptic ulcer disease": "Maagzweer", "Hookworm": "Mijnworminfectie",
    "Anxiety disorders": "Angststoornissen", "Trachoma": "Trachoom", "Cysticercosis": "Cysticercose", "Neural tube defects": "Neuralebuisdefecten",
    "Genital herpes": "Genitale herpes", "Urticaria": "Netelroos", "Otitis media": "Middenoorontsteking", "GERD": "Refluxziekte",
    "Alcohol use disorders": "Alcoholverslaving", "Food-borne trematodiases": "Leverbot en andere platworminfecties via voedsel",
    "Yellow fever": "Gele koorts", "Meningitis": "Hersenvliesontsteking", "Maternal hemorrhage": "Ernstig bloedverlies rond de bevalling",
    "Syphilis": "Syfilis", "Hearing loss": "Gehoorverlies", "Migraine": "Migraine", "Gallstones & biliary disease": "Galstenen en galwegziekten",
    "Benign prostatic hyperplasia": "Goedaardige prostaatvergroting", "Opioid use disorders": "Opioïdenverslaving", "Rabies": "Hondsdolheid",
    "African trypanosomiasis": "Slaapziekte", "Encephalitis": "Hersenontsteking", "Testicular cancer": "Zaadbalkanker",
    "Lower respiratory infections": "Lage luchtweginfecties", "Diarrheal diseases": "Diarreeziekten", "Schistosomiasis": "Schistosomiasis",
    "Gout": "Jicht", "COPD": "COPD", "Down syndrome": "Downsyndroom", "Cataract": "Staar",
    "Preterm birth complications": "Complicaties van vroeggeboorte", "Malaria": "Malaria", "Bipolar disorder": "Bipolaire stoornis",
    "Congenital heart disease": "Aangeboren hartafwijkingen", "Hepatitis C": "Hepatitis C", "Acne": "Acne", "Abdominal hernia": "Buikwandbreuk",
    "Appendicitis": "Blindedarmontsteking", "Atopic dermatitis": "Constitutioneel eczeem", "Sickle cell disease": "Sikkelcelziekte",
    "Mesothelioma": "Mesothelioom", "Ischemic heart disease": "Ischemische hartziekte", "Thalassemia": "Thalassemie",
    "Peripheral arterial disease": "Perifeer arterieel vaatlijden", "Esophageal cancer": "Slokdarmkanker", "Endocarditis": "Endocarditis",
    "Hepatitis B": "Hepatitis B", "Uterine fibroids": "Vleesbomen", "Dengue": "Dengue", "Varicella & herpes zoster": "Waterpokken en gordelroos",
    "Eating disorders": "Eetstoornissen", "Pulmonary arterial hypertension": "Pulmonale arteriële hypertensie", "Kidney stones": "Nierstenen",
    "Schizophrenia": "Schizofrenie", "Alopecia areata": "Alopecia areata", "Cervical cancer": "Baarmoederhalskanker", "Asthma": "Astma",
    "Pancreatitis": "Alvleesklierontsteking",
    "Pre-eclampsia & hypertensive disorders of pregnancy": "Pre-eclampsie en hoge bloeddruk in de zwangerschap",
    "Osteoarthritis": "Artrose", "ADHD": "ADHD", "Chagas disease": "Ziekte van Chagas", "Type 2 diabetes": "Diabetes type 2",
    "Endometriosis": "Endometriose", "Stomach cancer": "Maagkanker", "Tuberculosis": "Tuberculose", "Leishmaniasis": "Leishmaniasis",
    "Gonorrhea": "Gonorroe", "Aortic aneurysm": "Aorta-aneurysma", "Cardiomyopathy & myocarditis": "Cardiomyopathie en myocarditis",
    "Stroke": "Beroerte", "Pancreatic cancer": "Alvleesklierkanker", "Cystic echinococcosis": "Hondenlintworm (echinokokkose)",
    "ALS / motor neuron disease": "ALS en andere motorneuronziekten", "Ovarian cancer": "Eierstokkanker", "Chronic kidney disease": "Chronische nierschade",
    "Kidney cancer": "Nierkanker", "Type 1 diabetes": "Diabetes type 1",
    "Interstitial lung disease & sarcoidosis": "Interstitiële longziekten en sarcoïdose", "Macular degeneration": "Maculadegeneratie",
    "Multiple myeloma": "Multipel myeloom", "Ulcerative colitis": "Colitis ulcerosa", "Autism": "Autisme", "Bladder cancer": "Blaaskanker",
    "Atrial fibrillation": "Boezemfibrilleren", "HIV/AIDS": "Hiv/aids", "Polycystic ovary syndrome": "Polycysteusovariumsyndroom (PCOS)",
    "Epilepsy": "Epilepsie", "Rheumatoid arthritis": "Reumatoïde artritis", "Psoriasis": "Psoriasis", "Leukemia": "Leukemie",
    "Depressive disorders": "Depressie", "Thyroid cancer": "Schildklierkanker", "Leprosy": "Lepra", "Non-Hodgkin lymphoma": "Non-hodgkinlymfoom",
    "Crohn's disease": "Ziekte van Crohn", "Alzheimer's & other dementias": "Alzheimer en andere vormen van dementie",
    "Parkinson's disease": "Ziekte van Parkinson", "Lung cancer": "Longkanker", "Prostate cancer": "Prostaatkanker", "Glaucoma": "Glaucoom",
    "Colorectal cancer": "Darmkanker", "Liver cancer": "Leverkanker", "Brain & CNS cancer": "Hersentumoren", "Melanoma": "Melanoom",
    "Fatty liver disease (NAFLD/MASLD)": "Leververvetting (NAFLD/MASLD)", "Multiple sclerosis": "Multiple sclerose", "Breast cancer": "Borstkanker",
    "Iron deficiency": "IJzertekort", "Malnutrition (protein-energy)": "Ondervoeding", "Edentulism (tooth loss)": "Tandeloosheid",
    "Alcohol-related liver disease": "Leverziekte door alcohol", "Premenstrual syndrome": "Premenstrueel syndroom",
    "Intestinal obstruction & ileus": "Darmafsluiting en ileus", "Periodontal disease": "Parodontitis", "Lip & oral cavity cancer": "Lip- en mondkanker",
    "Urinary tract infections": "Urineweginfecties", "Invasive non-typhoidal Salmonella": "Invasieve salmonella (geen tyfus)",
    "Presbyopia": "Ouderdomsverziendheid", "Refractive error (myopia etc.)": "Brekingsafwijkingen (bijziendheid e.d.)",
    "Conduct disorder": "Gedragsstoornis", "Neonatal jaundice": "Geelzucht bij pasgeborenen", "Tension-type headache": "Spanningshoofdpijn",
    "Gallbladder & biliary tract cancer": "Galblaas- en galwegkanker", "Contact dermatitis": "Contacteczeem", "Laryngeal cancer": "Strottenhoofdkanker",
    "Valvular heart disease (non-rheumatic)": "Hartklepziekten (niet reumatisch)", "Bone cancer": "Botkanker",
    "Gastritis & duodenitis": "Ontsteking van maag of twaalfvingerige darm", "Uterine cancer": "Baarmoederkanker", "Nasopharyngeal cancer": "Neus-keelholtekanker",
    "Dental caries": "Tandbederf", "Hepatitis A": "Hepatitis A", "Iodine deficiency": "Jodiumtekort", "Soft tissue sarcoma": "Wekedelensarcoom",
    "Amphetamine use disorders": "Amfetamineverslaving", "Maternal sepsis": "Kraamvrouwenkoorts (sepsis)", "Cocaine use disorders": "Cocaïneverslaving",
    "Non-melanoma skin cancer": "Huidkanker (geen melanoom)", "Miscarriage & abortion complications": "Complicaties van miskraam en abortus",
    "Tetanus": "Tetanus", "Hodgkin lymphoma": "Hodgkinlymfoom", "Cellulitis": "Cellulitis (huidinfectie)",
    "Obstructed labour & uterine rupture": "Vastgelopen bevalling en baarmoederruptuur", "Vitamin A deficiency": "Vitamine A-tekort",
    "Infertility": "Onvruchtbaarheid", "Ectopic pregnancy": "Buitenbaarmoederlijke zwangerschap", "Cannabis use disorders": "Cannabisverslaving",
    "Cleft lip & palate": "Schisis (lip en gehemelte)", "G6PD deficiency": "G6PD-deficiëntie", "Pneumoconiosis": "Stoflongen", "Eye cancer": "Oogkanker",
    "Pelvic organ prolapse": "Verzakking", "Seborrhoeic dermatitis": "Seborroïsch eczeem", "Hepatitis E": "Hepatitis E",
    "Neuroblastoma": "Neuroblastoom", "Diphtheria": "Difterie", "Acute glomerulonephritis": "Acute glomerulonefritis", "Trichuriasis": "Zweepworminfectie",
    "Trichomoniasis": "Trichomonas", "Chlamydia": "Chlamydia",
    "Non-COVID (classic) ME/CFS": "Klassieke ME/CVS (niet na COVID)", "Classic ME/CFS": "Klassieke ME/CVS",
    "All ME/CFS (classic + post-COVID)": "Alle ME/CVS (klassiek + na COVID)", "All ME/CFS": "Alle ME/CVS",
    "Long Covid, incl. post-COVID ME": "Long Covid, incl. post-COVID ME", "Long Covid": "Long Covid",
    "Long Covid + non-COVID ME/CFS": "Long Covid + klassieke ME/CVS", "Long Covid + classic ME/CFS": "Long Covid + klassieke ME/CVS",
}

# ---------- the page's own text (HTML). (English, Dutch); spaces and line breaks in the English may differ on the page
HTML = [
    ('<html lang="en">', '<html lang="nl">'),
    ('content="by Siebe Rozendal"', 'content="door Siebe Rozendal"'),
    ('content="Main chart of the page: ', 'content="Hoofdgrafiek van de pagina: '),
    ("← All topics", "← Alle onderwerpen (Engels)"),
    ('aria-label="Contents"', 'aria-label="Andere pagina\'s, in het Engels"'),
    ('<span class="lab">Contents</span><span class="cur">ME/CFS in the Netherlands</span>',
     '<span class="lab">Meer (Engels)</span><span class="cur">ME/CVS in Nederland</span>'),
    ("<span>ME/CFS and Long Covid in</span>", "<span>ME/CVS en Long Covid in</span>"),
    ("<summary>Change</summary>", "<summary>Ander land</summary>"),
    ("</span>The Netherlands</h1>", "</span>Nederland</h1>"),
    ("ME/CFS in the Netherlands <small>and Long Covid · 2026</small>", "ME/CVS in Nederland <small>en Long Covid · 2026</small>"),
    ("People with ME/CFS <small", "Mensen met ME/CVS <small"),
    ("People with Long Covid <small", "Mensen met Long Covid <small"),
    ("% of people<span", "% van de bevolking<span"),
    (" · includes post-COVID ME</span>", " · inclusief post-COVID ME</span>"),
    ('<div class="cp-r cp-sq">Range ', '<div class="cp-r cp-sq">Marge '),
    ("<u>Moderate</u>", "<u>Matig</u>"), ("</i>Moderate</strong>", "</i>Matig</strong>"),
    ("<u>Severe</u>", "<u>Ernstig</u>"), ("</i>Severe</strong>", "</i>Ernstig</strong>"),
    ("<u>Very severe</u>", "<u>Zeer ernstig</u>"), ("</i>Very severe</strong>", "</i>Zeer ernstig</strong>"),
    ("<u>Not limited</u>", "<u>Niet beperkt</u>"), ("</i>Not limited</strong>", "</i>Niet beperkt</strong>"),
    ("<u>Limited a little</u>", "<u>Beetje beperkt</u>"), ("</i>Limited a little</strong>", "</i>Beetje beperkt</strong>"),
    ("<u>Limited a lot</u>", "<u>Sterk beperkt</u>"), ("</i>Limited a lot</strong>", "</i>Sterk beperkt</strong>"),
    # pop-up of a level
    ("<p>About half of former activity. Often still works or studies, with little energy left for anything else.</p>",
     "<p>Kan ongeveer de helft van wat vroeger kon. Werkt of studeert vaak nog, met weinig energie over voor iets anders.</p>"),
    ("<p>Mostly housebound. Has given up work or study.</p>", "<p>Komt meestal het huis niet uit. Is gestopt met werk of studie.</p>"),
    ("<p>Mostly bedbound. Can do a few daily tasks, such as washing.</p>",
     "<p>Ligt het grootste deel van de dag in bed. Kan een paar dagelijkse dingen zelf, zoals zich wassen.</p>"),
    ("<p>Bedbound all day. Needs help with basic functions such as eating and using the toilet.</p>",
     "<p>Ligt de hele dag in bed. Heeft hulp nodig bij basale dingen zoals eten en naar de wc gaan.</p>"),
    ("<p>Has symptoms, but says they don&#x27;t reduce daily activities.</p>", "<p>Heeft klachten, maar zegt daardoor niet minder te kunnen in het dagelijks leven.</p>"),
    ("<p>Says the symptoms reduce daily activities a little.</p>", "<p>Zegt door de klachten een beetje minder te kunnen in het dagelijks leven.</p>"),
    ("<p>Says the symptoms reduce daily activities a lot.</p>", "<p>Zegt door de klachten veel minder te kunnen in het dagelijks leven.</p>"),
    ("<span>People</span>", "<span>Mensen</span>"),
    ("<span>Children under 15</span>", "<span>Kinderen onder de 15</span>"),
    ("Levels from the International Consensus Criteria.", "Niveaus uit de International Consensus Criteria."),
    ("Levels from the UK&#x27;s ONS survey.", "Niveaus uit de Britse ONS-enquête."),
    (" Children: split as for adults.</small>", " Kinderen: verdeeld zoals bij volwassenen.</small>"),
    ("Tap a level for details", "Tik op een niveau voor uitleg"),
    ("Children under 15: ", "Kinderen onder de 15: "),
    ("</b> (1 in ", "</b> (1 op de "),
    ("Research papers, 2021–2025", "Onderzoeksartikelen, 2021–2025"),
    ("× fewer</div>", "× minder</div>"),
    ("ME/CFS papers than its burden warrants", "artikelen over ME/CVS dan past bij de ziektelast"),
    ('<div class="cp-r">Range ', '<div class="cp-r">Marge '),
    (" published</span>", " verschenen</span>"),
    (" if it matched its burden</span>", " zou passend zijn</span>"),
    ('<div class="cp-l">Research money, ', '<div class="cp-l">Onderzoeksgeld, '),
    ('<div class="cp-t">for ME/CFS</div>', '<div class="cp-t">voor ME/CVS</div>'),
    ('<span class="lab">ME/CFS · about ', '<span class="lab">ME/CVS · ongeveer '),
    ('<span class="lab">Long Covid · about ', '<span class="lab">Long Covid · ongeveer '),
    (" per patient</span>", " per patiënt</span>"),
    ("Papers: PubMed · Money: ZonMw · People: ",
     "Artikelen: PubMed · Geld: ZonMw · Mensen: "),
    ("<h2>How the two overlap</h2>", "<h2>Hoe de twee overlappen</h2>"),
    ('aria-label="People or disease burden"', 'aria-label="Mensen of ziektelast"'),
    ('aria-pressed="true">People</button>', 'aria-pressed="true">Mensen</button>'),
    ('aria-pressed="false">Disease burden</button>', 'aria-pressed="false">Ziektelast</button>'),
    ("Euler diagram of people: ME/CFS and Long Covid overlap; the overlap is post-COVID ME",
     "Eulerdiagram van mensen: ME/CVS en Long Covid overlappen; de overlap is post-COVID ME"),
    ("Euler diagram of disease burden: ME/CFS and Long Covid overlap; the overlap is post-COVID ME",
     "Eulerdiagram van ziektelast: ME/CVS en Long Covid overlappen; de overlap is post-COVID ME"),
    (">ME/CFS</text>", ">ME/CVS</text>"),
    ("<span>ME/CFS, not after COVID</span>", "<span>ME/CVS, niet na COVID</span>"),
    ("<span>Post-COVID ME (both)</span>", "<span>Post-COVID ME (allebei)</span>"),
    ("<span>Long Covid without ME</span>", "<span>Long Covid zonder ME</span>"),
    ("Healthy years lost each year (DALYs)", "Verloren gezonde levensjaren per jaar (DALY's)"),
    ("No one counts people with ME/CFS in the Netherlands. These are estimates from my model.",
     "Niemand telt hoeveel mensen in Nederland ME/CVS hebben. Dit zijn schattingen uit mijn model."),
    ("How it works\u00a0→", "Hoe het werkt (Engels)\u00a0→"),
    # papers-vs-burden scatterplot (the parts a script does not write)
    ('id="bvr-what" aria-haspopup="listbox" aria-expanded="false">Papers</button>', 'id="bvr-what" aria-haspopup="listbox" aria-expanded="false">Artikelen</button>'),
    ('aria-label="Papers or trials"', 'aria-label="Artikelen of trials"'),
    ('data-p="papers">Papers<', 'data-p="papers">Artikelen<'),
    ("</span> vs disease burden<span", "</span> en ziektelast<span"),
    ('aria-expanded="false">all countries</button>', 'aria-expanded="false">alle landen</button>'),
    ('aria-label="Country"', 'aria-label="Land"'),
    ("Averages for 2021–2025.</span> Tap a dot for details.", "Gemiddelden over 2021–2025.</span> Tik op een stip voor details."),
    ('role="group" aria-label="Burden"', 'role="group" aria-label="Ziektelast"'),
    (">Global burden</button>", ">Wereldwijd</button>"),
    (">National burden</button>", ">Nationaal</button>"),
    (">Papers per year</span>", ">Artikelen per jaar</span>"),
    ('aria-label="Axis scale"', 'aria-label="Schaal van de assen"'),
    (">Linear</button>", ">Lineair</button>"),
    # funding chart
    ("ME/CFS + Long Covid funding, Netherlands", "Onderzoeksgeld voor ME/CVS + Long Covid, Nederland"),
    ('aria-label="Open Onderzoeksgeld voor ME/CVS + Long Covid, Nederland full size"',
     'aria-label="Onderzoeksgeld voor ME/CVS + Long Covid, Nederland: op volle grootte openen"'),
    # cards to the English pages
    ("<h2>Compare countries</h2>", "<h2>Landen vergelijken (Engels)</h2>"),
    # caveats
    ("<summary>Caveats</summary>", "<summary>Kanttekeningen</summary>"),
    ("Patient numbers are estimates from a model, not counts. The ranges show how uncertain they are.",
     "De aantallen patiënten zijn schattingen uit een model, geen tellingen. De marges laten zien hoe onzeker ze zijn."),
    ("The severity split is the same in every country (UK and European patient surveys); Long Covid's comes from the UK's ONS survey.",
     "De verdeling naar ernst is in elk land hetzelfde (enquêtes onder Britse en Europese patiënten). Die van Long Covid komt uit de Britse ONS-enquête."),
    ("Children under 15 come from the model's age profile (fewer children than adults are ill). Their split by severity is the adults' split; there are no good data for children alone.",
     "Het aantal kinderen onder de 15 volgt uit de leeftijdsverdeling in het model (er zijn minder kinderen ziek dan volwassenen). Hun verdeling naar ernst is die van volwassenen; over kinderen apart zijn er geen goede gegevens."),
    ("Long Covid without ME is the median of all Long Covid minus the median of post-COVID ME, so it is rough.",
     "Long Covid zonder ME is de mediaan van alle Long Covid min de mediaan van post-COVID ME. Dat is dus een ruwe schatting."),
    ("Research money counts dedicated programmes only (ZonMw), not ME/CFS projects funded through general calls.",
     "Onderzoeksgeld telt alleen de speciale programma's (ZonMw), niet ME/CVS-projecten die uit algemene subsidierondes zijn betaald."),
    # footer and full-size view
    ("Code and data on GitHub", "Code en data op GitHub"),
    (" · built ", " · gemaakt op "),
    ('aria-label="Chart full size"', 'aria-label="Grafiek op volle grootte"'),
    (">Solid background</a><button", ">Effen achtergrond</a><button"),
    ("data-close>Close</button>", "data-close>Sluiten</button>"),
]

LICENCE = """<summary>Vrij te gebruiken met naamsvermelding (CC BY 4.0)</summary>
    <p>De grafieken, teksten en tabellen hier vallen onder {cc}. Je mag ze delen, kopiëren en bewerken, ook commercieel:
    in een artikel, een praatje of een presentatie voor investeerders. Er zijn twee voorwaarden: vermeld de naam Siebe Rozendal of
    een link naar {site} (één van de twee is genoeg), en zeg het erbij als je iets hebt veranderd. De regel met de naam op de
    afbeelding laten staan is genoeg. Die weghalen, of het werk als je eigen werk presenteren, mag niet.</p>
    <p>Voor sommige data gelden eigen voorwaarden. Data van GBD 2023 (IHME) en WHO ICTRP zijn alleen gratis voor niet-commercieel
    gebruik. Commerciële gebruikers moeten dus de voorwaarden van {ihme} en {who} bekijken voor grafieken die daarop zijn gebaseerd. Voor
    tellingen uit PubMed en ClinicalTrials.gov geldt dat niet. De code is GPL-3.0.</p>
  </details>"""

# ---------- texts written by scripts: the scatterplot, downloads, zoom button
JS = [
    # names: data keys stay English, only what is shown is translated
    ("CT=DD.ctry;", "CT=DD.ctry;\nconst NL_D=__NL_DISEASE__,NL_K=__NL_CATEGORY__,NL_C=__NL_COUNTRY__;\n"
                    "const nlD=s=>NL_D[s]||s,nlK=s=>NL_K[s]||s,nlN=s=>String(s).replace(/(\\d)\\.(\\d)/g,'$1,$2');\n"
                    "CT.countries.forEach(c=>{c[1]=NL_C[c[0]]||c[1];});"),
    ("const inN=c=>c==='EU'?'14 EU countries':(['NL','US','GB'].includes(c)?'the ':'')+CNAME[c];",
     "const inN=c=>c==='EU'?'14 EU-landen':({US:'de ',GB:'het '}[c]||'')+CNAME[c];"),
    ("esc(r.label)}</b>\n  <span>${esc(r.cat)}", "esc(nlD(r.label))}</b>\n  <span>${esc(nlK(r.cat))}"),
    ("'aria-label':q.r.label}", "'aria-label':nlD(q.r.label)}"),
    ("(isMe&&compact)?'All ME/CFS: ':(isMe&&!showAll?'All ME/CFS':q.r.short)", "(isMe&&compact)?'Alle ME/CVS: ':nlD(q.r.short)"),
    # numbers: 105.000, 0,57 and mln
    ("const fmtD=v=>v>=1e6?String(+(v/1e6).toPrecision(v>=1e7?3:2))+'M':v>=1e3?String(Math.round(v/1e3))+'k':v>=1?String(Math.round(v)):String(+v.toPrecision(1));",
     "const fmtD=v=>v>=1e6?nlN(+(v/1e6).toPrecision(v>=1e7?3:2))+' mln':v>=1e3?(Math.round(v/1e3)*1e3).toLocaleString('nl-NL'):v>=1?String(Math.round(v)):nlN(+v.toPrecision(1));"),
    ("const fmtN=v=>v>=100?Math.round(v).toLocaleString('en-US'):String(+v.toPrecision(2));",
     "const fmtN=v=>v>=100?Math.round(v).toLocaleString('nl-NL'):nlN(+v.toPrecision(2));"),
    ("const fmtX=v=>v===0?'0×':v<0.01?'<0.01×':(v>=10?v.toFixed(0):v>=1?v.toFixed(1):String(+v.toPrecision(2)))+'×';",
     "const fmtX=v=>v===0?'0×':v<0.01?'<0,01×':nlN(v>=10?v.toFixed(0):v>=1?v.toFixed(1):+v.toPrecision(2))+'×';"),
    ("const fmtTick=v=>v===0?'0':v>=1e6?(+(v/1e6).toPrecision(3))+'M':v>=1000?(+(v/1000).toPrecision(3))+'k':String(+v.toPrecision(3));",
     "const fmtTick=v=>v===0?'0':v>=1e6?nlN(+(v/1e6).toPrecision(3))+' mln':v>=1000?(+v.toPrecision(3)).toLocaleString('nl-NL'):nlN(+v.toPrecision(3));"),
    ("const yLab=v=>LOG?(v>=1000?(v/1000)+'k':String(+v.toPrecision(2))):fmtTick(v);", "const yLab=v=>LOG?(v>=1000?v.toLocaleString('nl-NL'):nlN(+v.toPrecision(2))):fmtTick(v);"),
    ("`90% range ${+a.toPrecision(2)}–${+b.toPrecision(2)}`", "`90%-marge ${nlN(+a.toPrecision(2))}–${nlN(+b.toPrecision(2))}`"),
    ("p.cnt.toLocaleString('en-US')", "p.cnt.toLocaleString('nl-NL')"),
    # plot margins and ticks: room for "1 mln" at the right edge; 10k, 100k on phones, where 10.000 and 100.000 would touch
    ("const M={l:50,r:14,", "const M={l:50,r:20,"),
    ("xTicks.push([t,fmtD(t)]);}else linTicks", "xTicks.push([t,narrow&&t>=1e4&&t<1e6?t/1e3+'k':fmtD(t)]);}else linTicks"),
    # legend
    ("'Common worldwide']", "'Wereldwijd veelvoorkomend']"),
    ("'Mainly low-income regions']", "'Vooral in lage-inkomenslanden']"),
    ("C.coral,'ME/CFS']", "C.coral,'ME/CVS']"),
    ("SHORT={g:'Low-income regions',", "SHORT={g:'Lage-inkomenslanden',"),
    ("'<span class=\"hint\">Tap to change what is shown</span>'", "'<span class=\"hint\">Tik om iets te tonen of te verbergen</span>'"),
    ("{hi:'highlighted',bl:'same colour as common worldwide',off:'hidden'}", "{hi:'gemarkeerd',bl:'zelfde kleur als wereldwijd veelvoorkomend',off:'verborgen'}"),
    ("+' (tap to change)'", "+' (tik om te wijzigen)'"),
    ("`Trend: common worldwide (R² ${F.common.r2.toFixed(2)})`", "`Trend: wereldwijd veelvoorkomend (R² ${nlN(F.common.r2.toFixed(2))})`"),
    ("</i>Burden estimated</span>", "</i>Ziektelast geschat</span>"),
    # pickers, title, warnings
    ("tr?'Trials':'Papers';$('bvr-yl').textContent=(tr?'Trials':'Papers')+' per year'", "tr?'Trials':'Artikelen';$('bvr-yl').textContent=(tr?'Trials':'Artikelen')+' per jaar'"),
    ("c==='WORLD'?'all countries':CNAME[c]", "c==='WORLD'?'alle landen':CNAME[c]"),
    ("['WORLD','All countries']", "['WORLD','Alle landen']"),
    ("X.ctry?`Papers per year vs disease burden, ${CNAME[CODE]}`:'Papers per year vs disease burden'",
     "X.ctry?`Artikelen per jaar en ziektelast, ${CNAME[CODE]}`:'Artikelen per jaar en ziektelast'"),
    ("' No national ME/CFS estimate for this country.'", "' Voor dit land is er geen nationale schatting van ME/CVS.'"),
    ("` No national burden data for ${nm} yet, so global burden.`", "` Voor ${nm} zijn er nog geen nationale cijfers over ziektelast, dus wereldwijde ziektelast.`"),
    ("`Papers with an author in ${nm}, averages for 2021–2025.`:'Averages for 2021–2025.'", "`Artikelen met een auteur in ${nm}, gemiddelden over 2021–2025.`:'Gemiddelden over 2021–2025.'"),
    # plot
    ("`${m} per year against disease burden`", "'Artikelen per jaar tegen ziektelast'"),
    ("[`Disease burden in ${nm} (DALYs per year)`,`Disease burden in ${nm} (DALYs)`,`Disease burden in ${nm}`,'Disease burden']",
     "[`Ziektelast in ${nm} (DALY’s per jaar)`,`Ziektelast in ${nm} (DALY’s)`,`Ziektelast in ${nm}`,'Ziektelast']"),
    ("['Disease burden (DALYs per year)','Disease burden (DALYs)','Disease burden']", "['Ziektelast wereldwijd (DALY’s per jaar)','Ziektelast (DALY’s)','Ziektelast']"),
    ("t2.textContent='shortfall'", "t2.textContent='tekort'"),
    (".textContent=' shortfall'", ".textContent=' tekort'"),
    # pop-up
    ("{common:'common worldwide diseases',all:`all ${NCOMP} diseases`,own:'diseases mainly in low-income regions'}",
     "{common:'wereldwijd veelvoorkomende ziekten',all:`alle ${NCOMP} ziekten`,own:'ziekten die vooral in lage-inkomenslanden voorkomen'}"),
    ("unit=m==='papers'?'Papers':'Trials'", "unit=m==='papers'?'Artikelen':'Trials'"),
    ("<span>Burden: Rozendal", "<span>Ziektelast: Rozendal"),
    ("(${fmtN(p.n)} a year, trend ${fmtN(p.t)})", "(${fmtN(p.n)} per jaar, trendlijn ${fmtN(p.t)})"),
    ("<span>${unit} a year:</span> ${fmtN(p.n)} <span>(trend ", "<span>${unit} per jaar:</span> ${fmtN(p.n)} <span>(trendlijn "),
    ("' · mainly low-income regions'", "' · vooral in lage-inkomenslanden'"),
    ("'Disease burden in '+esc(inN(CODE)):'Disease burden'}:</span> ${fmtD(p.d)} DALYs", "'Ziektelast in '+esc(inN(CODE)):'Ziektelast'}:</span> ${fmtD(p.d)} DALY’s"),
    ("`<span>Shortfall:</span> ", "`<span>Tekort:</span> "),
    ("<span>Against the trend of ${REFNAME[p.ref]}</span><br><span>Rank:</span> ${ord(X.rankOf(p))} of ${X.poolSize(p)}",
     "<span>Vergeleken met de trendlijn van ${REFNAME[p.ref]}</span><br><span>Plaats:</span> ${X.rankOf(p)} van ${X.poolSize(p)}"),
    # the scatterplot's own download
    ("`Papers a year with an author in ${nm} (whole counting), 2021–2025, vs ${XC.v==='national'?'burden in '+nm:'global burden'} (DALYs, GBD 2023)`",
     "`Artikelen per jaar met een auteur in ${nm}, 2021–2025, en ${XC.v==='national'?'de ziektelast in '+nm:'de ziektelast wereldwijd'} (DALY’s, GBD 2023)`"),
    ("'Papers a year, 2021–2025, vs global burden (DALYs, GBD 2023)'", "'Artikelen per jaar, 2021–2025, en de ziektelast wereldwijd (DALY’s, GBD 2023)'"),
    # page script: zoom button and download menus
    ('"Show all" : "Reset zoom"', '"Alles tonen" : "Zoom resetten"'),
    ('data-fmt="square">Square image<', 'data-fmt="square">Vierkante afbeelding<'),
    ('data-fmt="screen">As on screen<', 'data-fmt="screen">Zoals op het scherm<'),
    ('"Preparing image…"', '"Afbeelding wordt gemaakt…"'),
    ('"Tall (phone)"', '"Staand (telefoon)"'),
    ('["wide", "Wide"', '["wide", "Liggend"'),
    ('["square", "Square"', '["square", "Vierkant"'),
    ('"Sorry, the image could not be made in this browser."', '"Sorry, de afbeelding kon in deze browser niet worden gemaakt."'),
]


def numbers(t):
    """English numbers in a text to Dutch: 105,000 -> 105.000, 0.57% -> 0,57%, €3.2M -> € 3,2 mln. Names with a version
    number (CC BY 4.0, GPL-3.0) keep their point."""
    t = re.sub(r"(?<![\d.,])\d{1,3}(?:,\d{3})+(?![\d,])", lambda m: m.group(0).replace(",", "."), t)
    t = re.sub(r"(?<!CC BY )(?<!GPL-)(?<![\d.,])(\d+)\.(\d{1,2})(?![\d.])", r"\1,\2", t)
    t = re.sub(r"(€\d[\d.,]*)M\b", "\\1\u00a0mln", t)
    return re.sub(r"€(?=\d)", "€\u00a0", t)


def translate(page):
    """(Dutch page, English texts that were not found). page: the finished English page of the Netherlands."""
    missing = []

    def swap(t, pairs, loose):
        for en, nl in pairs:
            pat = r"\s+".join(map(re.escape, re.split(r"[ \n]+", en))) if loose else re.escape(en)
            t, n = re.subn(pat, lambda m: nl, t)
            if not n:
                missing.append(en)
        return t

    cut = page.index('<div class="topic cpage">')
    top, body = page[:cut], page[cut:]
    # licence note: rewritten as a whole, with the links it has in English
    m = re.search(r'(<details class="licence"[^>]*>)(.*?</details>)', body, flags=re.S)
    a = re.findall(r"<a .*?</a>", m.group(2), flags=re.S) if m else []
    if len(a) == 4:
        text = lambda link, t: re.sub(r">[^<]*</a>", lambda _: f">{t}</a>", link)
        body = body[:m.start(2)] + LICENCE.format(cc=a[0], site=text(a[1], "deze site"), ihme=text(a[2], "IHME"),
                                                  who=text(a[3], "WHO ICTRP")) + body[m.end(2):]
    else:
        missing.append("the licence note")
    # country names in the list
    for iso, nl in COUNTRY.items():
        body = re.sub(rf'(href="country-{iso.lower()}\.html"[^>]*><span class="flag"[^>]*>[^<]*</span>)[^<]*', lambda m: m.group(1) + nl, body)
    body = body.replace('href="country-nl.html" aria-current="true"', 'href="country-nl-nl.html" aria-current="true"')
    page = swap(swap(top + body, HTML, True), JS, False)
    page = (page.replace("__NL_DISEASE__", json.dumps(DISEASE, ensure_ascii=False))
            .replace("__NL_CATEGORY__", json.dumps(CATEGORY, ensure_ascii=False))
            .replace("__NL_COUNTRY__", json.dumps(COUNTRY, ensure_ascii=False)))
    # numbers and "about", in visible text and image descriptions only
    cut = page.index('<div class="topic cpage">')
    parts = re.split(r"(<script\b.*?</script>|<style\b.*?</style>|<[^>]*>)", page[cut:], flags=re.S)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"^about (?=\d)", "ongeveer ", numbers(parts[i]))
    for i in range(1, len(parts), 2):
        m = re.search(r'aria-label="([\d,]+) published of about ([\d,]+)"', parts[i])
        if m:
            parts[i] = parts[i].replace(m.group(0), f'aria-label="{numbers(m.group(1))} verschenen van ongeveer {numbers(m.group(2))}"')
    return page[:cut] + "".join(parts), missing


def new_names(rows):
    """Diseases on the scatterplot without a Dutch name here."""
    return sorted({n for r in rows for n in (r["label"], r["short"]) if n not in DISEASE
                   and re.sub(r"\bLong COVID\b", "Long Covid", n) not in DISEASE})
