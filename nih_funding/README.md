# NIH funding vs disease burden

Question: how much does the US National Institutes of Health (NIH) spend on each disease, compared with how much
harm the disease does, in the US or worldwide? And where do ME/CFS and long COVID sit?

## Files

- `fetch.py` → `nih_rcdc_2026-11-30.csv`: NIH's RCDC table (Research, Condition, and Disease Categorization), all
  332 categories, funding in millions of US dollars for FY2008–FY2025. Taken from the API behind
  https://report.nih.gov/funding/categorical-spending (published 23 June 2026). FY2009 and FY2010 leave out the
  one-off Recovery Act (ARRA) money. `fy2023_new_method` and `fy2024_new_method` are NIH's recalculations with the
  FY2025 method, given where the change is 2% or more (NIH footnote 16). `footnotes` holds NIH's footnote numbers;
  their text is in `cache/` after a run, and the ones that matter here are below.
- `analyse.py` → `funding_vs_burden_fy2025.csv`: one row per included disease (52, including malaria) and
  the four ME/CFS and long COVID groups. Columns: `kind` (c = common worldwide, g = mainly low-income regions,
  m = ME/CFS, l = long COVID), `group` (as in the papers-vs-burden scatterplot: Cancer, NCD, Infectious, ME/CFS or long COVID), FY2025 funding; then for `us` and `global` burden: DALYs with range (GBD 95%, model 90%), rank against
  the default trend, and shortfall (trend ÷ actual; above 1 = below the trend) with its 90% range against each trend
  (`_common`, `_all`, `_own` = the low-income diseases alone; blank where the burden is 0); then the RCDC categories,
  GBD causes.
- `funding_burden_interactive.html`: the chart on the page (since v73 with a funder dropdown: NIH or Horizon Europe,
  whose data comes from `../horizon_europe/`), built from the papers-vs-burden and trials-vs-burden scatterplots
  (`../expanded/burden_interactive.html`) with the same trend lines and 90% bands, log/linear switch with zoom,
  legend groups, trend picker, shortfall list, data table and downloads, plus a US / global burden switch.
  Ids and classes start with `nfb-`.

Run from the repo root: `python3 -I nih_funding/fetch.py`, then `python3 -I nih_funding/analyse.py`, then
`python3 -I tools/build_catalog.py`. Needs numpy.

## Method

- Funding: NIH's FY2025 figure (October 2024 to September 2025), the latest year. For the 74 categories of an earlier version, FY2025 was a median 1.01× FY2024 (typical change
  ±16%); only 7 differ from their FY2023–2025 average by more than about 15%: COVID-19 (0.6×), psoriasis (1.4×),
  uterine fibroids, atopic dermatitis, endometriosis (about 1.2×), thalassaemia and bipolar disorder (about 0.8×).
- Burden: GBD 2023 DALYs, 2023, all ages, both sexes, for the United States or the world (files in `../gbd/`).
- ME/CFS and long COVID: the four groups of the papers-vs-burden and trials-vs-burden scatterplots. Burden (CCC criteria,
  2026, both post-COVID routes averaged) from [Rozendal, 2026. ME/CFS burden model.](https://data.howtosolveadisease.org/global-burden.html): US from `../global_burden/model_output_2026-11-28.json` (the US national view
  of the 120-disease chart), global from `../expanded/burden_interactive_2021-2025.json`.

  | Group | Funding | US DALYs (90% range) | Global DALYs (90% range) |
  |---|---|---|---|
  | Classic ME/CFS | ME/CFS, $12M | 356k (158k–808k) | 7.7M (3.2M–18.7M) |
  | All ME/CFS (classic + post-COVID) | ME/CFS, $12M | 757k (438k–1.33M) | 17.5M (9.9M–31.7M) |
  | Long COVID, incl. post-COVID ME | long COVID $98M + RECOVER about $132M (estimate) = $230M | 796k (511k–1.25M) | 19.8M (12.4M–31.7M) |
  | Long COVID + classic ME/CFS | the two, $242M | 1.18M (782k–1.84M) | 28.3M (18.3M–44.7M) |

- RECOVER: NIH's long COVID category leaves out RECOVER, its main long COVID programme, because RECOVER is paid from
  pandemic money (footnote 11). Funding so far, from NIH and press reports:
  - $1.15 billion appropriated by Congress for RECOVER (December 2020 / 2021). Most was committed by FY2024: its two
    main awards in NIH RePORTER (OT2HL161847, NYU Langone clinical science core; OT2HL161841, iDRAW data core) got
    $558M in FY2021, $35M in FY2022, $98M in FY2023, $142M in FY2024 and $0.1M in FY2025 (searched 2026-11-30).
  - $662 million announced in December 2024 for FY2025–2029: $515M (first announced February 2024) plus $147M
    reallocated. Plan: about $300M for RECOVER-TLC treatment trials, about $18M for 20 pathobiology projects, the rest
    to finish the observational studies and keep the data, biospecimens and infrastructure. No split by year.
  - Together about $1.81 billion. In March 2025 NIH ended 45 RECOVER pathobiology grants and restored them days later.

  How much RECOVER spent in FY2025 is not public. RePORTER does not show the later money under RECOVER's name (a wide
  search finds $8M of RECOVER-tagged awards in FY2025), and NIH's footnote says its FY2025 long COVID figure leaves
  RECOVER out, which implies RECOVER did spend in FY2025. Estimate used here: the $662M plan spread evenly over its five
  years, $132M for FY2025. Long COVID is drawn ringed for this reason. Two earlier versions of this chart used other
  guesses (the announced amounts spread evenly from 2021, then RePORTER's $0.1M on the two main awards); both were
  wrong for FY2025. Without RECOVER, long COVID would be $98M, 1.7× below the US trend.
  Sources: recovercovid.org news, 12 Dec 2024; The Sick Times, 12 Dec 2024; STAT, 31 May 2024; C&EN, March 2025.
- Diseases: the papers-vs-burden scatterplot's diseases (`../expanded/`; 120 until 2026-12-17, now 176), with the same labels and GBD
  causes, so both charts use the same definition of each disease. The rule below was fixed before looking at results and is applied mechanically:
  1. NIH has an RCDC category for the same condition. Synonyms are fine; a broader group, a narrower subtype, or a
     topic such as a substance, behaviour or risk factor is not.
  2. Where no single disease matches, a category may match several of the 120 that together make up exactly its
     scope, used only when none of them has a category of its own. One case: Diabetes = type 1 + type 2.
  3. NIH compiles the figure in the standard RCDC way.

  Published studies differ here. NIH's own matching (2019 report, 74 categories, "subjective judgements") and Mirin
  2021 keep broad and overlapping categories; Ballreich et al. 2021 and Gillum et al. 2011 keep mismatched pairs such
  as dental/oral or injuries; Carter & Gevorkian 2024 use only exact matches of narrow categories, which is closest to
  this rule.

  Added 2026-12-17, the same rule applied to the 56 diseases the papers-vs-burden scatterplot gained: hepatitis A (Hepatitis - A),
  urinary tract infections (Urinary Infection; GBD's cause adds interstitial nephritis, mostly kidney infection),
  infertility (Infertility; GBD's female and male infertility), sudden infant death syndrome, uterine cancer, Hodgkin
  lymphoma (Hodgkin's Disease), neuroblastoma (GBD adds other peripheral nerve cell tumours), and by rule 2 skin cancer =
  melanoma + non-melanoma skin cancer (Skin Cancer; melanoma had been left out while non-melanoma skin cancer was not
  in the list). The other 48 added diseases have no category, only a broader one (Hypertension is a risk factor and
  Heart Disease broader for hypertensive heart disease; Sexually Transmitted Infections for chlamydia and
  trichomoniasis; Dental, Oral, and Craniofacial Disease for caries, periodontal disease, tooth loss and lip & oral
  cavity cancer; Eye Disease for refractive error and presbyopia; Headaches for tension-type headache, since migraine
  has its own; Lymphoma, since Hodgkin has its own; Maternal Morbidity and Mortality, Perinatal Period and Sepsis for
  the maternal and neonatal conditions; Kidney Disease for acute glomerulonephritis; Wound Healing for pressure ulcers;
  Chronic Liver Disease and Cirrhosis for alcohol-related liver disease; Nutrition for malnutrition and the
  deficiencies; Stimulant Use and Misuse for amphetamine use disorders), or only a substance as topic (Cocaine,
  Methamphetamine, Cannabinoid Research). Rule 2 needs the parts to make up a category's whole scope, so STIs, oral
  disorders, maternal and perinatal conditions stay out: GBD's "other" causes in each are not in the list.
  SIDS: NIH's category also funds safe-sleep research, which the papers search leaves out (`../expanded/`).

  Included: 60 rows covering 62 of the 176 (59 rows since SIDS was left out on 2026-12-18; diabetes and skin cancer each combine two; column `rcdc_categories` gives
  each one's category). Until 2026-12-17: 52 rows covering 53 of the 120. Accepted as the same condition although
  the names differ: Pneumonia for lower respiratory infections (GBD's cause is pneumonia and bronchiolitis), ALS for
  motor neuron disease (ALS is most of it), Epilepsy for idiopathic epilepsy (GBD counts epilepsy caused by another
  condition under that condition), Opioid Misuse and Addiction for opioid use disorders, Eczema / Atopic Dermatitis
  for atopic dermatitis, Coronary Heart Disease for ischemic heart disease, Dementia for Alzheimer's and other
  dementias.

  Left out of the first 120 (66; melanoma, listed here before, is now part of skin cancer):
  - NIH has only a broader category: chronic kidney disease (Kidney Disease), non-Hodgkin lymphoma (Lymphoma),
    ulcerative colitis (Inflammatory Bowel Disease; Crohn's disease has its own category),
    fatty liver disease (Liver Disease), genital herpes, syphilis and gonorrhea (Sexually Transmitted Infections),
    benign prostatic hyperplasia (Prostate Disease), kidney stones (Urologic Diseases), pulmonary arterial
    hypertension (Pulmonary Hypertension), preterm birth complications (Preterm, Low Birth Weight and Health of the
    Newborn), neonatal encephalopathy and neonatal sepsis (Perinatal Period), maternal hemorrhage and pre-eclampsia
    (Maternal Morbidity and Mortality), cataract and glaucoma (Eye Disease and Disorders of Vision), peripheral
    arterial disease (Atherosclerosis), interstitial lung disease & sarcoidosis (Pulmonary Fibrosis and Sarcoidosis
    each cover part, and Sarcoidosis also covers other organs).
  - NIH has only a narrower category: thalassemia (Cooley's Anemia), leukemia (Childhood Leukemia), neural tube
    defects (Spina Bifida), cardiomyopathy & myocarditis (Pediatric Cardiomyopathy).
  - NIH's category is a topic, not the condition: alcohol use disorders ("Alcoholism, Alcohol Use and Health" covers
    all research on drinking and its effects). The disease stays in the papers-vs-burden scatterplots, where the search and the burden
    both cover the disorder.
  - Not compiled the standard way: HIV/AIDS (NIH reports its whole AIDS budget, overhead and buildings included,
    footnote 8).
  - No NIH category (41): 22 mainly low-income diseases (all 17 neglected tropical diseases, typhoid, pertussis,
    measles, meningitis, rheumatic heart disease), and encephalitis, diarrheal diseases, varicella & herpes zoster, urticaria, GERD, gout, acne, alopecia
    areata, abdominal hernia, appendicitis, pancreatitis, endocarditis, aortic aneurysm, atrial fibrillation,
    mesothelioma, kidney, bladder and thyroid cancer, multiple myeloma.

  Not among the 120, so not on this chart either (several were in earlier versions): COVID-19, neck pain, low back
  pain, injuries (self-harm, violence), risk factors (hypertension), and NIH's broad groups (oral disorders, urologic
  diseases, infertility, perinatal and maternal conditions, STIs).
- Malaria has no US burden (GBD: 0 DALYs; cases brought back by travellers are not counted), so it appears only with
  global burden.
- Groups: "common worldwide" or "mainly low-income regions", as in the papers-vs-burden scatterplot. Of the 52, malaria,
  tuberculosis, hepatitis B and sickle cell disease are mainly low-income; the other 48 are common worldwide.
- Trends, as in `../expanded/shortfalls.py`, for each burden view: least squares of log10(funding) on log10(DALYs). By
  default ME/CFS, long COVID and the 48 common worldwide diseases are measured against the trend of the common
  worldwide diseases, and the low-income ones against the trend of all included diseases (51 with US burden, 52
  global). On the page the reader picks the trend in the legend, and every row is then measured against it.
- Shortfall = trend at the burden ÷ funding. 90% range: 4,000 draws, each with a bootstrap resample of the diseases
  behind the trend and every row's burden drawn from a lognormal fitted to its interval. Unlike papers and trials,
  funding is not a count, so there is no counting noise. Random seed 1825514938. The band around a trend line on the
  chart is its 90% confidence band.

## Results (FY2025, 173 diseases, since 2026-12-18)

The match check (`../expanded/match_check.py`) left sudden infant death syndrome out of the papers-vs-burden
scatterplot (rule 7: countries record it so differently that its burden is not comparable), so it is left out here too:
59 rows. The 176-disease results of 2026-12-17 had it at 4.9× below the trend with US burden.

- Trend of the 55 common worldwide diseases. US burden: log10($M) = −1.023 + 0.551 × log10(DALYs), R² = 0.48.
  Global burden: −1.209 + 0.473 ×, R² = 0.30.
- Furthest below the trend, US burden: hepatitis A ($1M, 16×), peptic ulcer disease (8.1×), gallstones & biliary
  disease (6.8×), migraine (6.6×), polycystic ovary syndrome (4.0×), psoriasis (3.4×). Global burden: hepatitis A
  (64×), peptic ulcer disease (14×), then much the same. Furthest above, US burden: infertility (0.09×, $242M for 19k
  DALYs), Alzheimer's & other dementias (0.10×), neuroblastoma (0.17×), macular degeneration (0.19×), breast cancer
  and Down syndrome (about 0.3×).

  | Group | US burden: shortfall (90% range), rank | Global burden |
  |---|---|---|
  | Classic ME/CFS | 9.1× (5.4–14.5), 2nd | 9.3× (5.6–15.0), 3rd |
  | All ME/CFS | 13.8× (9.5–20.0), 2nd of 59 | 13.8× (9.3–20.4), 3rd of 60 |
  | Long COVID (RECOVER estimated) | 0.74× (0.5–1.0), 35th | 0.76× (0.5–1.1), 35th |
  | Long COVID + classic ME/CFS | 0.87× (0.6–1.2), 30th | 0.86× (0.6–1.2), 33rd |

## Results (FY2025, 176 diseases, 2026-12-17)

- Trend of the 56 common worldwide diseases. US burden: log10($M) = −1.093 + 0.562 × log10(DALYs), R² = 0.48.
  Global burden: −1.316 + 0.487 ×, R² = 0.31.
- Furthest below the trend, US burden: hepatitis A ($1M, 15×), peptic ulcer disease (7.8×), gallstones & biliary
  disease (6.6×), migraine (6.5×), sudden infant death syndrome (4.9×), polycystic ovary syndrome (3.8×). Global burden:
  hepatitis A (61×), peptic ulcer disease (14×), then the same. Furthest above, US burden: infertility (0.08×, $242M for
  19k DALYs), Alzheimer's & other dementias (0.10×), neuroblastoma (0.16×), macular degeneration (0.18×), breast cancer
  and Down syndrome (about 0.3×).

  | Group | US burden: shortfall (90% range), rank | Global burden |
  |---|---|---|
  | Classic ME/CFS | 8.8× (5.1–14.3), 2nd | 9.1× (5.4–14.9), 3rd |
  | All ME/CFS | 13.5× (9.2–19.7), 2nd of 60 | 13.5× (9.2–19.9), 3rd of 61 |
  | Long COVID (RECOVER estimated) | 0.72× (0.5–1.0), 36th | 0.75× (0.5–1.1), 35th |
  | Long COVID + classic ME/CFS | 0.86× (0.6–1.2), 31st | 0.85× (0.6–1.2), 34th |

## Results (FY2025, 120 diseases, until 2026-12-17)

- Trend of the 48 common worldwide diseases. US burden: log10($M) = −1.111 + 0.566 × log10(DALYs), R² = 0.52.
  Global burden: −1.370 + 0.498 ×, R² = 0.37. Ten times the burden goes with about 3–4 times the funding. Earlier
  studies found burden explains part of how NIH divides its money, with R² from below 0.03 (Carter & Gevorkian 2024,
  HIV/AIDS left out) to 0.33 (Gillum et al. 2011).

  | Group | US burden: shortfall (90% range), rank | Global burden |
  |---|---|---|
  | Classic ME/CFS | 9.0× (5.2–14.8), 1st | 9.5× (5.6–15.6), 2nd |
  | All ME/CFS | **13.8× (9.3–20.3), 1st of 52** | **14.3× (9.6–21.4), 2nd of 53** |
  | Long COVID (RECOVER estimated) | 0.74× (0.5–1.0), 31st | 0.79× (0.6–1.1), 30th |
  | Long COVID + classic ME/CFS | 0.88× (0.6–1.2), 26th | 0.90× (0.6–1.3), 29th |

  Shortfalls above 1 are below the trend, below 1 above it. Against all included diseases instead: All ME/CFS 14.6×
  with US and with global burden.
- Furthest below the trend, US burden: peptic ulcer disease (8×), gallstones & biliary disease (7×), migraine (7×),
  polycystic ovary syndrome (4×), psoriasis (3×), COPD (3×). With global burden peptic ulcer disease (14×) comes
  first. Furthest above, US burden: Alzheimer's & other dementias (10×), macular degeneration (6×), breast cancer,
  Down syndrome, ALS and brain cancer (about 3×), and tuberculosis (17×, against all 51).
- Mainly low-income diseases with global burden: malaria 1.4× below the trend (0.9–2.2), hepatitis B on it (0.94×),
  sickle cell disease 1.8× above, tuberculosis 2.2× above. With US burden their own trend rests on 3 diseases and
  means little.

## Caveats

- The slope matters. With a shallow trend, a disease's expected funding changes little with burden. A different set
  of diseases would give a somewhat different slope and so a different shortfall.
- The rule keeps only diseases NIH reports by name, about half of the 120. Diseases without a category of their own
  are left out whatever their funding; they are not counted as unfunded.
- RCDC categories are found by text mining and overlap: one grant can count in several categories. They are not
  NIH's budget lines. Even a category with the same name can miss work filed elsewhere (e.g. some ischemic heart
  disease research sits under Atherosclerosis) or include work beyond the disease.
- US or global: NIH is a US funder, but much of its research serves patients everywhere, and some of it (malaria,
  tuberculosis) mainly serves other countries. Neither view is the single right one.
- ME/CFS and long COVID burden comes from a model, not from GBD (GBD has no ME/CFS cause). Their 90% ranges carry
  that uncertainty. The groups overlap: post-COVID ME counts in both all ME/CFS and long COVID.
- The ME/CFS category may include some long COVID work and the reverse.
- One year is noisier than an average, and FY2025 had grant terminations and NIH's method change. For most diseases
  FY2025 is close to earlier years (see Method).
- GBD and WHO data have non-commercial terms (see the licence note on the page).
