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
- `analyse.py` → `funding_vs_burden_fy2025.csv`: one row per matched disease (72, including HIV/AIDS and malaria) and
  the four ME/CFS and long COVID groups. Columns: `kind` (c = common worldwide, g = mainly low-income regions,
  h = HIV/AIDS, m = ME/CFS, l = long COVID), `group` (Cancer, NCD, Infectious, Maternal/neonatal, Injuries, ME/CFS or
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

- Funding: NIH's FY2025 figure (October 2024 to September 2025). FY2025 is the latest year and the one after
  RECOVER's money stopped (below). For the 74 matched categories, FY2025 was a median 1.01× FY2024 (typical change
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
  | Long COVID, incl. post-COVID ME | long COVID $98M + RECOVER $0.1M | 796k (511k–1.25M) | 19.8M (12.4M–31.7M) |
  | Long COVID + classic ME/CFS | the two, $110M | 1.18M (782k–1.84M) | 28.3M (18.3M–44.7M) |

- RECOVER: NIH's long COVID category leaves out RECOVER, its main long COVID programme, because RECOVER is paid from
  American Rescue Plan money (footnote 11). NIH announced $1.15 billion over four years in 2021 and $515 million over
  four years in 2024. RCDC counts money in the year it is obligated (committed to a grant), so FY2025 adds RECOVER's
  FY2025 obligations. Its two main awards in NIH RePORTER (searched 2026-11-30): OT2HL161847 (NYU Langone, clinical
  science core) and OT2HL161841 (iDRAW, data resource core):

  | Fiscal year | 2021 | 2022 | 2023 | 2024 | 2025 |
  |---|---|---|---|---|---|
  | Obligated ($M) | 558 | 35 | 98 | 142 | 0.1 |

  Together $833M; the rest of the announced money may sit in awards with other names, which this search may miss.
  An earlier version of this chart spread RECOVER evenly over the years ($288M a year to FY2024, $129M from FY2025);
  the RePORTER figures show that was wrong for FY2025. Money obligated earlier is still being spent, so FY2025 RECOVER
  work goes on, paid from earlier years' money.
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
  - Added 18 one-to-one matches NIH did not have: ALS, bipolar disorder, COVID-19, esophageal, stomach and skin
    cancer, low back pain, neck pain, osteoarthritis, atopic dermatitis, PCOS, cocaine use, congenital heart disease,
    pulmonary hypertension, hearing loss, thalassemia, maternal disorders, pulmonary fibrosis and sarcoidosis
    (column `match` = "added").
  - Malaria has no US burden (GBD: 0 DALYs; cases brought back by travellers are not counted), so it appears only
    with global burden.
- Groups, as in the papers and trials charts: "mainly low-income regions" uses the same hand-made list
  (`../expanded/README.md`); of the matched diseases only malaria, tuberculosis, sickle cell disease and thalassaemia
  are on it. The other 68 are "common worldwide".
- Trends, as in `../expanded/shortfalls.py`, for each burden view: least squares of log10(funding) on log10(DALYs). By
  default ME/CFS, long COVID and the 68 common worldwide diseases are measured against the trend of the common
  worldwide diseases, and the low-income ones against the trend of all comparators (71 with US burden, 72 global). On
  the page the reader picks the trend in the legend, and every row is then measured against it. HIV/AIDS is shown
  (ringed) but left out of every trend: NIH reports its whole AIDS budget for it, overhead and buildings included
  (footnote 8).
- Shortfall = trend at the burden ÷ funding. 90% range: 4,000 draws, each with a bootstrap resample of the diseases
  behind the trend and every row's burden drawn from a lognormal fitted to its interval. Unlike papers and trials,
  funding is not a count, so there is no counting noise. Random seed 1825514938. The band around a trend line on the
  chart is its 90% confidence band.

## Results (FY2025)

- Trend of the 68 common worldwide diseases. US burden: log10($M) = −0.316 + 0.440 × log10(DALYs), R² = 0.28.
  Global burden: −0.808 + 0.429 ×, R² = 0.24. Ten times the burden goes with under 3 times the funding, and burden
  explains a quarter to a third of the spread. Earlier studies also found that burden explains only part of how NIH
  divides its money (Gillum et al. 2011, PLoS One; Ballreich et al. 2021, JAMA Network Open).

  | Group | US burden: shortfall (90% range), rank | Global burden |
  |---|---|---|
  | Classic ME/CFS | 11.2× (7.1–16.9), 3rd | 11.6× (7.3–18.0), 3rd |
  | All ME/CFS | **15.6× (11.3–21.6), 2nd of 72** | **16.5× (11.7–23.4), 3rd of 73** |
  | Long COVID | 2.0× (1.4–2.6), 15th | 2.1× (1.5–2.9), 16th |
  | Long COVID + classic ME/CFS | 2.1× (1.5–2.8), 15th | 2.2× (1.6–3.1), 16th |

  Against all comparators instead the numbers barely change (All ME/CFS 16.0× US, 16.5× global).
- Further below the trend than All ME/CFS: only neck pain with US burden (51×); neck pain (53×) and peptic ulcer (18×)
  with global burden. Next: peptic ulcer (11× US), gallbladder disease (8×), sudden infant death (7×), migraine (7×),
  PCOS (6×), low back pain (5×). Furthest above, US burden: Alzheimer's (11×), sexually transmitted infections (8×),
  infertility (7×), maternal disorders (6×), and tuberculosis (11×, against all 71).
- Low-income diseases with global burden: malaria 1.5× below the trend (1.0–2.2), tuberculosis 2× above, sickle cell
  close to it (0.85×), thalassaemia 4.5× below.

## Caveats

- The slope matters. With a shallow trend, a disease's expected funding changes little with burden. A different set
  of diseases would give a somewhat different slope and so a different shortfall.
- RCDC categories are found by text mining and overlap: one grant can count in several categories. They are not
  NIH's budget lines.
- RCDC and GBD categories rarely match exactly. Some research categories are broader than the disease (e.g. Violence
  Research vs interpersonal violence; Hypertension vs hypertensive heart disease, which leaves out most of the
  stroke and heart attacks that high blood pressure causes).
- US or global: NIH is a US funder, but much of its research serves patients everywhere, and some of it (malaria,
  tuberculosis) mainly serves other countries. Neither view is the single right one.
- ME/CFS and long COVID burden comes from a model, not from GBD (GBD has no ME/CFS cause). Their 90% ranges carry
  that uncertainty. The groups overlap: post-COVID ME counts in both all ME/CFS and long COVID.
- The ME/CFS category may include some long COVID work and the reverse.
- One year is noisier than an average, and FY2025 had grant terminations and NIH's method change. For most diseases
  FY2025 is close to earlier years (see Method); COVID-19 dropped by 40% against its three-year average.
- GBD and WHO data have non-commercial terms (see the licence note on the page).
