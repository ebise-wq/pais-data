# Research vs disease burden by country

Question: within each country, how many papers does ME/CFS get compared with the other diseases that country
studies, given their burden? This repeats the 120-disease papers-vs-burden chart (`../expanded/`) once per
country, for 25 countries, 2021–2025.

**Whole counting.** A paper counts for every country with at least one author affiliation there. A paper by a
US and a UK team counts once for each. So the countries' counts add up to more than the world total. This is a
different method from `../mecfs_countries/`, which gives each ME/CFS paper one label from its first and last
author. The two are compared below.

## Files

- `countries.py`: the 25 country filters (PubMed affiliation searches) and the 124 title searches (107 causes
  from `../expanded/diseases.py`, 13 comparators and the 4 ME/CFS and long COVID groups from
  `../pubmed/pubs_per_year.py`). Imported by the scripts below.
- `test_terms.py` → `term_test_<date>.csv`: tests each country filter on samples of real papers against
  OpenAlex (see "Affiliation filters").
- `fetch.py` → `papers_by_country_<date>.csv`: PubMed count queries only, no records downloaded. Counts are
  cached in `cache/` (not committed).
- `analyse.py` → `countries_interactive_2021-2025.json`: each country's trend, shortfalls, 90% ranges and
  ranks. Prints the checks used in this README.
- `countries_interactive.html`: the interactive charts on the site (scatter with a country picker, and the
  ME/CFS shortfall per country).

Run from the repo root: `python3 -I burden_countries/test_terms.py`, `python3 -I burden_countries/fetch.py`,
then `python3 -I burden_countries/analyse.py`. Needs numpy.

## Columns of `papers_by_country_<date>.csv`

- `disease`, `group`: as in the 120-disease chart. The 4 ME/CFS and long COVID groups are rows too.
- `country_code` (ISO 3166, or `WORLD` for the title search with no country filter), `country`.
- `papers`: PubMed papers 2021–2025 (by date added, `[edat]`) with the disease in the title and at least one
  author affiliation in the country.
- `papers_no_animal`: the same with PubMed's animal filter (see "Animal filter").

## Queries

Each count is

    (<title search>) AND <country filter> AND 2021:2025[edat]

The title searches are in `../expanded/queries_2026-11-11.csv` (107 causes) and `../pubmed/queries_2026-11-08.csv`
(comparators, ME/CFS, long COVID). Classic ME/CFS is `(ME/CFS search) NOT (long COVID search)`; long COVID +
classic ME/CFS is `(ME/CFS search) OR (long COVID search)`.

Country filters (`[ad]` is PubMed's affiliation field):

| Country | Filter |
|---|---|
| United States | `(USA[ad] OR "United States"[ad] OR "U.S.A"[ad] OR <49 state names>[ad] OR "District of Columbia"[ad])` |
| United Kingdom | `((UK[ad] OR "U.K"[ad] OR "United Kingdom"[ad] OR GBR[ad] OR Scotland[ad] OR "Northern Ireland"[ad]) OR (England[ad] NOT "New England"[ad]) OR (Wales[ad] NOT "New South Wales"[ad]))` |
| Germany | `(Germany[ad] OR Deutschland[ad])` |
| China | `((China OR "Hong Kong" OR Macau OR Macao)[ad] NOT Taiwan[ad]) OR (Taiwan[ad] AND <mainland, Hong Kong or Macao word>[ad])` |
| Japan | `((Japan OR JPN)[ad] NOT ("China-Japan" OR "Sino-Japanese")[ad]) OR (... AND <26 Japanese cities and regions>[ad])` |
| France | `(France[ad])` |
| Italy | `(Italy[ad] OR Italia[ad])` |
| Canada | `(Canada[ad])` |
| Australia | `(Australia[ad])` |
| Spain | `(Spain[ad] OR España[ad] OR Espana[ad])` |
| Netherlands | `(Netherlands[ad])` |
| South Korea | `(Korea[ad])` |
| India | `(India[ad] OR IND[ad])` |
| Brazil | `(Brazil[ad] OR Brasil[ad])` |
| Sweden | `(Sweden[ad])` |
| Switzerland | `(Switzerland[ad] OR Suisse[ad] OR Schweiz[ad])` |
| Belgium | `(Belgium[ad] OR Belgique[ad])` |
| Norway | `(Norway[ad])` |
| Denmark | `((Denmark[ad] NOT "Denmark Hill"[ad]) OR (Denmark[ad] AND (Copenhagen[ad] OR Aarhus[ad] OR Odense[ad] OR Aalborg[ad] OR Lyngby[ad] OR Roskilde[ad] OR Herlev[ad] OR Glostrup[ad] OR Hvidovre[ad] OR Gentofte[ad] OR Esbjerg[ad] OR Vejle[ad])))` |
| Poland | `(Poland[ad] OR Polska[ad])` |
| Israel | `((Israel[ad] NOT "Beth Israel"[ad]) OR (Israel[ad] AND ("Tel Aviv"[ad] OR Jerusalem[ad] OR Haifa[ad] OR Rehovot[ad] OR "Beer Sheva"[ad] OR "Beer-Sheva"[ad] OR "Ramat Gan"[ad] OR "Petah Tikva"[ad] OR Holon[ad] OR Ariel[ad] OR Safed[ad] OR "Tel-Aviv"[ad])))` |
| Ireland | `((Ireland[ad] NOT "Northern Ireland"[ad]) OR ("Northern Ireland"[ad] AND (Dublin[ad] OR Cork[ad] OR Galway[ad] OR Limerick[ad] OR Maynooth[ad] OR "Republic of Ireland"[ad] OR Sligo[ad] OR Waterford[ad])))` |
| New Zealand | `(("New Zealand"[ad] NOT ("Australian and New Zealand"[ad] OR "Australia and New Zealand"[ad])) OR ("New Zealand"[ad] AND (Auckland[ad] OR Wellington[ad] OR Christchurch[ad] OR Dunedin[ad] OR Otago[ad] OR Hamilton[ad] OR "Palmerston North"[ad] OR Waikato[ad] OR Canterbury[ad] OR Massey[ad] OR Aotearoa[ad] OR Tauranga[ad] OR Nelson[ad] OR Whangarei[ad])))` |
| Finland | `(Finland[ad])` |
| Austria | `(Austria[ad] OR Österreich[ad])` |

The full strings are in `countries.py`. The 124 title searches with each filter make 3,100 queries, run twice
(with and without the animal filter), plus the world counts.

Why the extra parts:
- **US state names.** 345,000 papers 2021–2025 name a state but not "USA" ("Boston, Massachusetts."). In 40
  sampled, 39 were US; the other was the University of South Africa's campus in Florida, Johannesburg. Georgia is
  left out (a country too).
- **"Wales" and "England"** also match "New South Wales" and "New England".
- **"Ireland"** also matches "Northern Ireland" (UK). **"Israel"** matches Beth Israel hospitals (Boston, New York).
  **"Denmark"** matches Denmark Hill (King's College Hospital, London). **"New Zealand"** matches trial groups
  named "Australian and New Zealand ..." with an Australian address. **"Japan"** matches the China-Japan Friendship
  Hospital (Beijing, a national centre for lung disease; about 7,700 papers, 2% of Japan's). In each case the
  paper still counts if it also names a city of the right country.
- **China** includes Hong Kong and Macao, as GBD's China does. "China" also appears in Taiwanese addresses
  ("Taiwan, Republic of China", "China Medical University, Taichung"), so a paper naming Taiwan needs a mainland,
  Hong Kong or Macao word too.
- **Three-letter codes.** Cureus writes "Sapporo, JPN". JPN, IND and GBR were added after 25 sampled extra hits
  each were all genuine (they add 2.0%, 5.2% and 1.2%; for UK pancreatitis papers 14%). The others were not
  added: `[ad]` also searches email addresses, so AUT hits aut.ac.ir and aut.ac.nz, DEU hits deu.edu.tr, CHE hits
  che.utexas.edu; IRL hits CNRS "IRL" unit numbers and BRA the town of Bra. CAN and NOR are PubMed stopwords.

## Affiliation filters: test

`test_terms.py` drew 4,000 papers at random from the 124 title searches, 2021–2025 (each paper equally likely),
plus 60 papers per country that its filter matches (5,487 in all). PubMed was asked which sampled papers each
filter matches (the real search, not a copy). OpenAlex, which links authors to institutions with a country code,
was the comparison; 5,313 papers had an OpenAlex country.

- **Recall**: of the general-sample papers OpenAlex places in the country, the share the filter finds.
- **Precision**: of the papers the filter matches, the share OpenAlex places in the country. OpenAlex often
  misses real addresses (for Austria, most "false hits" were Vienna addresses), so the last column also counts a
  paper as right when one of its PubMed addresses ends with the country name.

| Country | Recall | Precision (general sample) | Precision (60 matched papers, checked) |
|---|---|---|---|
| United States | 94% (n=979) | 98% | 97% (OpenAlex alone 97%) |
| United Kingdom | 97% (n=291) | 97% | 98% (OpenAlex alone 98%) |
| Germany | 97% (n=183) | 99% | 98% (OpenAlex alone 98%) |
| China | 99% (n=1072) | 100% | 100% (OpenAlex alone 100%) |
| Japan | 94% (n=224) | 99% | 100% (OpenAlex alone 98%) |
| France | 96% (n=118) | 97% | 100% (OpenAlex alone 97%) |
| Italy | 98% (n=201) | 99% | 100% (OpenAlex alone 100%) |
| Canada | 95% (n=152) | 97% | 100% (OpenAlex alone 93%) |
| Australia | 96% (n=153) | 97% | 100% (OpenAlex alone 98%) |
| Spain | 97% (n=122) | 99% | 98% (OpenAlex alone 97%) |
| Netherlands | 99% (n=89) | 99% | 100% (OpenAlex alone 98%) |
| South Korea | 97% (n=104) | 100% | 100% (OpenAlex alone 100%) |
| India | 99% (n=153) | 98% | 100% (OpenAlex alone 100%) |
| Brazil | 97% (n=91) | 98% | 100% (OpenAlex alone 97%) |
| Sweden | 97% (n=58) | 98% | 100% (OpenAlex alone 100%) |
| Switzerland | 93% (n=81) | 96% | 100% (OpenAlex alone 95%) |
| Belgium | 93% (n=45) | 100% | 98% (OpenAlex alone 98%) |
| Norway | 90% (n=31) | 100% | 98% (OpenAlex alone 97%) |
| Denmark | 100% (n=40) | 100% | 100% (OpenAlex alone 96%) |
| Poland | 95% (n=39) | 100% | 100% (OpenAlex alone 95%) |
| Israel | 100% (n=24) | 100% | 98% (OpenAlex alone 97%) |
| Ireland | 94% (n=34) | 94% | 100% (OpenAlex alone 97%) |
| New Zealand | 100% (n=13) | 100% | 98% (OpenAlex alone 96%) |
| Finland | 88% (n=17) | 100% | 100% (OpenAlex alone 97%) |
| Austria | 100% (n=26) | 93% | 97% (OpenAlex alone 83%) |

What the filters miss: papers with no affiliation in PubMed, papers where PubMed lists only some authors'
affiliations, and addresses without a country ("The University of Tokyo.", "New Haven, CT."). The last is common
in some journal families (JAMA's, for example), so misses are not spread evenly over diseases.

Known false hits left in (each under 1%): German university hospitals use email domains like `uk-essen.de`, which
`UK[ad]` matches (about 4,000 papers, 0.7% of the UK's; a fix would drop as many genuine UK papers in small towns);
"Baja California" (Mexico) and Florida (South Africa) for the US; "Port of Spain" (Trinidad) for Spain.

## Animal filter

PubMed's standard animal filter is `NOT (animals[mh] NOT humans[mh])`: drop papers indexed as animal studies and
not also as human studies. Share of papers kept, 2021–2025:

- All 120 diseases: 96% worldwide (93–99% by country). Largest drops: food-borne trematodes 63% kept, rabies 77%,
  leishmaniasis and schistosomiasis 78%, Chagas 81%, peptic ulcer 81% (H. pylori), ulcerative colitis 86% (mouse
  colitis models).
- All ME/CFS: 99% worldwide; 100% in most countries. China 88% (104 → 92) and South Korea 89% (19 → 17): rodent
  "CFS models", as in `../mecfs_countries/`.
- Effect on the ME/CFS shortfall: 2–6% smaller in most countries (world 10.3× → 10.0×, US 8.4× → 8.1×,
  UK 4.4× → 4.3×), larger in China (21.3× → 22.3×) and South Korea (13.7× → 14.7×).

**The limit**: the filter only works on papers with MeSH terms. MeSH is added only to MEDLINE journals, and with a
delay. Of all PubMed records, 68% added in 2021 are MEDLINE-indexed against 57% of those added in 2025, and the
share with neither `animals[mh]` nor `humans[mh]` rose from 40% to 49%. Papers without MeSH are always kept, so
the filter removes fewer animal papers in recent years and in non-MEDLINE journals. The main counts do not use it
(user's decision, 2026-11-28),
like the 120-disease chart.

## Check: ME/CFS against `../mecfs_countries/`

ME/CFS papers 2021–2025 by whole counting here, against papers whose first or last author is in the country there
(including the TCM and rodent papers that chart leaves out). Whole counting should give at least as many, since it
also counts middle authors and second affiliations. It does in every country: ratio 1.0 (Finland, 3 papers)
to 2.7 (Denmark, 16 against 6); US 303 against 251, UK 176 against 145, Germany 97 against 80, Norway 50 against
39, Australia 93 against 81, China 104 against 95. The world total, 1,084, matches the 120-disease chart.

## Trend and shortfall

Per country, the same method as the 120-disease chart: least squares of log10(papers a year) on log10(DALYs) over
the 120 comparators; shortfall = trend ÷ actual. Two changes for small countries:

- Papers a year = (5-year count + 0.5) / 5, so a disease with no papers from that country still has a log. Up to 6
  of 120 diseases have none (Finland, New Zealand), all small tropical diseases. Above 50 papers the + 0.5 changes
  the count by under 1%.
- The 90% range adds counting noise (the ME/CFS count drawn from Gamma(count + 0.5)) to the burden uncertainty and
  the bootstrap of the trend (4,000 draws, seed 3208154413). Finland has 3 ME/CFS papers, so its range is wide.

The world row reproduces the 120-disease chart: 10.3× (7.5–14.5), 2nd of 121.

## Results (global burden, pulled 2026-11-28)

All ME/CFS against each country's own trend, 90% range, and its rank among the 120 diseases + itself
(1 = furthest below):

| Country | ME/CFS papers 2021–2025 | Shortfall | Rank |
|---|---|---|---|
| India | 11 | 38× (23–74) | 1 |
| Brazil | 9 | 22× (13–44) | 1 |
| China | 104 | 21× (13–35) | 4 |
| Italy | 27 | 18× (11–30) | 4 |
| Finland | 3 | 17× (7.6–57) | 5 |
| South Korea | 19 | 14× (8.0–25) | 9 |
| France | 24 | 13× (8.6–22) | 6 |
| Switzerland | 14 | 13× (7.9–23) | 3 |
| Japan | 43 | 11× (6.8–18) | 9 |
| **World (all papers)** | 1,084 | 10× (7.5–14) | 2 |
| United States | 303 | 8.4× (5.9–12) | 8 |
| Denmark | 16 | 8.3× (4.9–15) | 11 |
| Canada | 53 | 7.3× (4.8–12) | 10 |
| Ireland | 9 | 6.9× (3.9–15) | 6 |
| Belgium | 19 | 6.4× (4.1–11) | 11 |
| Sweden | 28 | 6.3× (3.8–11) | 13 |
| Israel | 14 | 5.1× (3.0–9.5) | 16 |
| Germany | 97 | 4.7× (3.3–7.1) | 18 |
| Spain | 69 | 4.6× (3.1–7.0) | 19 |
| United Kingdom | 176 | 4.4× (3.1–6.1) | 10 |
| Netherlands | 63 | 4.3× (2.8–6.8) | 20 |
| Australia | 93 | 4.0× (2.7–5.9) | 12 |
| Poland | 36 | 3.3× (2.2–5.6) | 26 |
| Austria | 27 | 2.9× (1.8–4.9) | 33 |
| New Zealand | 21 | 2.0× (1.2–3.5) | 33 |
| Norway | 50 | 1.4× (0.9–2.4) | 50 |

- Every country falls short. Norway is closest: its 50 papers are 1.4× below its trend, a range that includes 1×.
  New Zealand (2.0×), Austria (2.9×) and Poland (3.3×) follow.
- India (38×), Brazil (22×) and China (21×) are furthest below. Italy (18×), France (13×), Switzerland (13×) and
  Japan (11×) are the high-income countries furthest below.
- The world figure (10.3×) is higher than that of most single high-income countries, since many countries
  publish almost nothing on ME/CFS. The UK (4.4×) and Germany (4.7×) are below the US (8.4×).
- A country's trend is steeper where research follows burden more closely (slope 0.34 Brazil to 0.62 China,
  Finland and Norway). R² is 0.22–0.42; a single trend per country is rough.

## National burden (view 2): waiting for a second download

`analyse.py` reads every IHME file in `gbd/` other than the two global ones. It checks it against the global files
(Global rows must be identical, which shows it is the same GBD release; year, measure, ages, sexes; every needed
cause for every country; national sums must not exceed the global value). It then fills the "National burden"
switch, which stays hidden until at least one country is complete. A country needs all 122 causes.

`gbd/IHME-GBD_2023_DATA-21801e9a-1.csv` (downloaded 2026-11-28) passes the checks it can: GBD 2023, 2023, all ages,
both sexes, DALYs with Number and Rate, and its 948 Global rows equal the global file exactly. It holds 24 of the 25
countries (and 23 other places, not used) and the same 176 causes as the first global download. Still needed, in
one more download from the GBD Results tool (https://vizhub.healthdata.org/gbd-results/), GBD 2023, DALYs, Number
and Rate, all ages, both sexes, 2023:

- **Brazil**, with the causes of both global downloads (or all level 3 and 4 causes).
- **The 37 missing causes for all 25 countries.** They are the causes of the second global download
  (`IHME-GBD_2023_DATA-ff76c2f3-1.csv`), so selecting that cause list again works: acute hepatitis B; acute
  hepatitis C; age-related macular degeneration; ascariasis; atopic dermatitis; benign prostatic hyperplasia;
  cataract; chronic hepatitis B including cirrhosis; chronic hepatitis C including cirrhosis; congenital heart
  anomalies; Crohn's disease; diabetes mellitus type 1; diabetes mellitus type 2; Down syndrome; endometriosis;
  gastroesophageal reflux disease; genital herpes; glaucoma; gonococcal infection; hookworm disease; maternal
  hemorrhage; maternal hypertensive disorders; migraine; neonatal encephalopathy due to birth asphyxia and trauma;
  neonatal preterm birth; neonatal sepsis and other neonatal infections; neural tube defects; nonalcoholic fatty
  liver disease including cirrhosis; opioid use disorders; peptic ulcer disease; polycystic ovarian syndrome;
  sickle cell disorders; syphilis; thalassemias; ulcerative colitis; urolithiasis; uterine fibroids.

Locations: United States of America, United Kingdom (the country, not England), Germany, China (includes Hong
Kong and Macao; Taiwan is separate in GBD), Japan, France, Italy, Canada, Australia, Spain, Netherlands, Republic
of Korea, India, Brazil, Sweden, Switzerland, Belgium, Norway, Denmark, Poland, Israel, Ireland, New Zealand,
Finland, Austria.

All causes used (GBD names): Ischemic heart disease; Stroke; Atrial fibrillation and flutter; Rheumatic heart disease; Aortic aneurysm; Lower extremity peripheral arterial disease; Endocarditis; Pulmonary Arterial Hypertension; Cardiomyopathy and myocarditis; Congenital heart anomalies; Chronic obstructive pulmonary disease; Asthma; Interstitial lung disease and pulmonary sarcoidosis; Alzheimer's disease and other dementias; Migraine; Depressive disorders; Anxiety disorders; Autism spectrum disorders; Attention-deficit/hyperactivity disorder; Eating disorders; Alcohol use disorders; Opioid use disorders; Nonalcoholic fatty liver disease including cirrhosis; Pancreatitis; Peptic ulcer disease; Gastroesophageal reflux disease; Appendicitis; Gallbladder and biliary diseases; Inguinal, femoral, and abdominal hernia; Chronic kidney disease; Urolithiasis; Benign prostatic hyperplasia; Osteoarthritis; Gout; Atopic dermatitis; Acne vulgaris; Urticaria; Alopecia areata; Glaucoma; Cataract; Age-related macular degeneration; Age-related and other hearing loss; Diabetes mellitus type 2; Polycystic ovarian syndrome; Uterine fibroids; Sickle cell disorders; Thalassemias; Down syndrome; Neural tube defects; Tracheal, bronchus, and lung cancer; Breast cancer; Colon and rectum cancer; Stomach cancer; Liver cancer; Pancreatic cancer; Prostate cancer; Cervical cancer; Esophageal cancer; Ovarian cancer; Leukemia; Brain and central nervous system cancer; Bladder cancer; Kidney cancer; Malignant skin melanoma; Multiple myeloma; Non-Hodgkin lymphoma; Thyroid cancer; Mesothelioma; Testicular cancer; Malaria; Tuberculosis; Lower respiratory infections; Diarrheal diseases; Meningitis; Measles; Pertussis; Typhoid and paratyphoid; Dengue; Chronic hepatitis B including cirrhosis; Acute hepatitis B; Chronic hepatitis C including cirrhosis; Acute hepatitis C; Syphilis; Gonococcal infection; Genital herpes; Rabies; Encephalitis; Otitis media; Varicella and herpes zoster; Schistosomiasis; Lymphatic filariasis; Onchocerciasis; Chagas disease; Leishmaniasis; African trypanosomiasis; Cysticercosis; Cystic echinococcosis; Trachoma; Hookworm disease; Ascariasis; Food-borne trematodiases; Scabies; Yellow fever; Leprosy; Neonatal preterm birth; Neonatal encephalopathy due to birth asphyxia and trauma; Neonatal sepsis and other neonatal infections; Maternal hemorrhage; Maternal hypertensive disorders; HIV/AIDS; Schizophrenia; Idiopathic epilepsy; Parkinson's disease; Bipolar disorder; Rheumatoid arthritis; Diabetes mellitus type 1; Psoriasis; Endometriosis; Motor neuron disease; Ulcerative colitis; Multiple sclerosis; Crohn's disease.

ME/CFS and long COVID have no GBD estimate. In the national view, their burden is the national figure of the ME/CFS
model (`../global_burden/`, CCC, both post-COVID routes averaged), which uses each country's age structure,
infection history before Omicron and vaccination. It covers 19 of the 25 countries. China, Japan, South Korea,
India, Brazil and Israel are not in the model and get no ME/CFS or long COVID point in the national view (no
population-share estimate, at the user's request), so they are left off the national ME/CFS ranking. The points
are drawn as rings and marked as estimates. All 120 comparator diseases have GBD estimates.

## Caveats

- Whole counting favours countries that collaborate a lot: a paper with authors in 10 countries counts 10 times.
  This matters less here because each country is compared only with itself.
- Global burden asks how each country divides its research across the world's diseases. Diseases mainly in
  low-income regions sit low for rich countries partly because their burden is elsewhere; the national view will
  answer the other question (research against the country's own burden).
- Title searches, burden and groups are those of the 120-disease chart, with the same caveats (`../expanded/`).
- Papers titled only "long COVID" are not in the ME/CFS count.
- Small countries have few ME/CFS papers (Finland 3, India 11, Ireland 9, Brazil 9), so one more or fewer
  study moves their shortfall a lot. The ranges show this.
