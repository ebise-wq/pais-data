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
- `analyse.py` → `funding_vs_burden_fy2025.csv`: one row per matched disease (66, including HIV/AIDS and malaria) and
  the four ME/CFS and long COVID groups. Columns: `kind` (c = common worldwide, g = mainly low-income regions,
  h = HIV/AIDS, m = ME/CFS, l = long COVID), `group` (Cancer, NCD, Infectious, Maternal/neonatal, ME/CFS or
  long COVID), FY2025 funding; then for `us` and `global` burden: DALYs with range (GBD 95%, model 90%), rank against
  the default trend, and shortfall (trend ÷ actual; above 1 = below the trend) with its 90% range against each trend
  (`_common`, `_all`, `_own` = the low-income diseases alone; blank where the burden is 0); then the RCDC categories,
  GBD causes and where the match comes from.
- `funding_burden_interactive.html`: the chart on the page, built from the papers and trials chart
  (`../expanded/burden_interactive.html`) with the same trend lines and 90% bands, log/linear switch with zoom,
  legend groups, trend picker, shortfall list, data table and downloads, plus a US / global burden switch.
  Ids and classes start with `nfb-`.

Run from the repo root: `python3 -I nih_funding/fetch.py`, then `python3 -I nih_funding/analyse.py`, then
`python3 -I tools/build_catalog.py`. Needs numpy.

## Method

- Funding: NIH's FY2025 figure (October 2024 to September 2025), the latest year. For the 74 categories matched at first, FY2025 was a median 1.01× FY2024 (typical change
  ±16%); only 7 differ from their FY2023–2025 average by more than about 15%: COVID-19 (0.6×), psoriasis (1.4×),
  uterine fibroids, atopic dermatitis, endometriosis (about 1.2×), thalassaemia and bipolar disorder (about 0.8×).
- Burden: GBD 2023 DALYs, 2023, all ages, both sexes, for the United States or the world (files in `../gbd/`).
- ME/CFS and long COVID: the four groups of the papers and trials charts. Burden from the ME/CFS model (CCC criteria,
  2026, both post-COVID routes averaged): US from `../global_burden/model_output_2026-11-28.json` (the US national view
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
  wrong for FY2025. Without RECOVER, long COVID would be $98M, 1.9× below the US trend.
  Sources: recovercovid.org news, 12 Dec 2024; The Sick Times, 12 Dec 2024; STAT, 31 May 2024; C&EN, March 2025.
- Matching: NIH's own matching of RCDC categories to GBD causes, from its 2019 report "NIH funding vs. global burden
  of disease" (https://report.nih.gov/report-nih-funding-vs-global-burden-disease, source file "Burden 2017
  Matching_Final.xlsx", 74 categories). Changes:
  - Left out broad groups that hold many of the other dots (Cancer, Heart Disease, Lung, Digestive Diseases,
    Injury, Mental Illness, Nutrition, Substance Abuse).
  - Left out nested duplicates: Anorexia (inside Eating Disorders), Headaches (Migraine kept), Hodgkin's (inside
    Lymphoma), Preterm birth (inside Neonatal disorders), Drug Abuse (NIDA only; reported differently, footnote 6,
    and it holds Opioids and Methamphetamine).
  - Left out the four hepatitis categories (NIH matched them to acute hepatitis only, which misses almost all of
    their burden).
  - Alzheimer's uses the AD/ADRD category, which matches GBD's "Alzheimer's disease and other dementias" better than
    Alzheimer's alone. Prescription Drug Abuse no longer exists; Opioid Misuse and Addiction takes its place.
  - Added 15 one-to-one matches NIH did not have: ALS, bipolar disorder, COVID-19, esophageal, stomach and skin
    cancer, osteoarthritis, atopic dermatitis, PCOS, cocaine use, congenital heart disease, pulmonary hypertension,
    hearing loss, thalassemia, maternal disorders, pulmonary fibrosis and sarcoidosis (column `match` = "added").
  - Left out (`EXCLUDE`), as in the 120-disease charts (`../expanded/README.md`), because the funding and the burden
    cover different things. Neck pain and low back pain are loosely bounded, and most research on them is filed under
    broader categories (Chronic Pain, Pain Research), so their own categories ($4M and $80M in FY2025) miss most of
    it. Alcohol: NIH's "Alcoholism, Alcohol Use
    and Health" ($613M) covers all research on drinking and its effects, roughly the portfolio of NIAAA, NIH's
    alcohol institute, while GBD's alcohol use disorders count the disorder alone (alcohol-caused cirrhosis, cancers
    and injuries sit under other causes). This is a mismatch on the funding side only: in the papers charts the search
    and the burden both cover the disorder, and wider searches for the disorder itself (other names for it) add only
    20–35%, so it stays there. Tension-type headache and conduct disorder, the other two left out there, have no RCDC
    category.
  - Left out injuries (interpersonal violence, matched to Violence Research; self-harm, matched to Suicide): they are
    not diseases. GBD counts them as causes because it sorts injuries by what caused them (road, falls, violence,
    self-harm). Lumping suicide with depression was considered and rejected: much self-harm burden is not due to
    depression, NIH's Suicide and Depression categories share grants (summing them counts those twice), and NIH's
    suicide research also covers prevention, crisis services, firearms and substance use.
  - Left out risk factors: NIH's Hypertension category is research on high blood pressure, a risk factor for many
    diseases, while its match, hypertensive heart disease, is one of them. (User's choices, 2026-12-02.)
  - Malaria has no US burden (GBD: 0 DALYs; cases brought back by travellers are not counted), so it appears only
    with global burden.
- Groups, as in the papers and trials charts: "mainly low-income regions" uses the same hand-made list
  (`../expanded/README.md`); of the matched diseases only malaria, tuberculosis, sickle cell disease and thalassaemia
  are on it. The other 62 are "common worldwide".
- Trends, as in `../expanded/shortfalls.py`, for each burden view: least squares of log10(funding) on log10(DALYs). By
  default ME/CFS, long COVID and the 62 common worldwide diseases are measured against the trend of the common
  worldwide diseases, and the low-income ones against the trend of all comparators (65 with US burden, 66 global). On
  the page the reader picks the trend in the legend, and every row is then measured against it. HIV/AIDS is shown
  (ringed) but left out of every trend: NIH reports its whole AIDS budget for it, overhead and buildings included
  (footnote 8).
- Shortfall = trend at the burden ÷ funding. 90% range: 4,000 draws, each with a bootstrap resample of the diseases
  behind the trend and every row's burden drawn from a lognormal fitted to its interval. Unlike papers and trials,
  funding is not a count, so there is no counting noise. Random seed 1825514938. The band around a trend line on the
  chart is its 90% confidence band.

## Results (FY2025)

- Trend of the 62 common worldwide diseases. US burden: log10($M) = −0.487 + 0.476 × log10(DALYs), R² = 0.36.
  Global burden: −1.034 + 0.465 ×, R² = 0.32. Ten times the burden goes with about 3 times the funding, and burden
  explains about a third of the spread. Earlier studies also found that burden explains only part of how NIH divides
  its money (Gillum et al. 2011, PLoS One; Ballreich et al. 2021, JAMA Network Open).

  | Group | US burden: shortfall (90% range), rank | Global burden |
  |---|---|---|
  | Classic ME/CFS | 12.0× (7.3–18.6), 1st | 12.4× (7.6–19.2), 2nd |
  | All ME/CFS | **17.1× (12.0–24.3), 1st of 66** | **18.1× (12.9–25.9), 2nd of 67** |
  | Long COVID (RECOVER estimated) | 0.91× (0.7–1.2), 31st | 1.00× (0.7–1.4), 30th |
  | Long COVID + classic ME/CFS | 1.05× (0.8–1.4), 26th | 1.12× (0.8–1.6), 29th |

  Against all comparators instead the numbers barely change (All ME/CFS 17.6× US, 18.0× global). Shortfalls above 1
  are below the trend; long COVID sits on it.
- Furthest below the trend after All ME/CFS, US burden: peptic ulcer (12×), gallbladder disease (9×), migraine (7.5×),
  sudden infant death (7×), PCOS (6×), psoriasis (5×). With global burden peptic ulcer (19×) comes before ME/CFS.
  Furthest above, US burden: Alzheimer's (9×), sexually transmitted infections (8×), infertility (7×), maternal
  disorders (6×), and tuberculosis (11×, against all 65).
- Low-income diseases with global burden: malaria 1.6× below the trend (1.1–2.4), tuberculosis 1.8× above, sickle
  cell close to it (0.89×), thalassaemia 4.4× below.

## Caveats

- The slope matters. With a shallow trend, a disease's expected funding changes little with burden. A different set
  of diseases would give a somewhat different slope and so a different shortfall.
- RCDC categories are found by text mining and overlap: one grant can count in several categories. They are not
  NIH's budget lines.
- RCDC and GBD categories rarely match exactly. The clearest cases are left out (above), but some research categories
  are still broader than the disease (e.g. Dental, Oral, and Craniofacial Disease vs oral disorders; Perinatal
  conditions vs neonatal disorders).
- US or global: NIH is a US funder, but much of its research serves patients everywhere, and some of it (malaria,
  tuberculosis) mainly serves other countries. Neither view is the single right one.
- ME/CFS and long COVID burden comes from a model, not from GBD (GBD has no ME/CFS cause). Their 90% ranges carry
  that uncertainty. The groups overlap: post-COVID ME counts in both all ME/CFS and long COVID.
- The ME/CFS category may include some long COVID work and the reverse.
- One year is noisier than an average, and FY2025 had grant terminations and NIH's method change. For most diseases
  FY2025 is close to earlier years (see Method); COVID-19 dropped by 40% against its three-year average.
- GBD and WHO data have non-commercial terms (see the licence note on the page).
