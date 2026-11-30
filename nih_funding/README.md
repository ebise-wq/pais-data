# NIH funding vs US disease burden

Question: how much does the US National Institutes of Health (NIH) spend on each disease, compared with how much
harm the disease does in the US? And where do ME/CFS and long COVID sit?

## Files

- `fetch.py` → `nih_rcdc_2026-11-30.csv`: NIH's RCDC table (Research, Condition, and Disease Categorization), all
  332 categories, funding in millions of US dollars for FY2008–FY2025. Taken from the API behind
  https://report.nih.gov/funding/categorical-spending (published 23 June 2026). FY2009 and FY2010 leave out the
  one-off Recovery Act (ARRA) money. `fy2023_new_method` and `fy2024_new_method` are NIH's recalculations with the
  FY2025 method, given where the change is 2% or more (NIH footnote 16). `footnotes` holds NIH's footnote numbers;
  their text is in `cache/` after a run, and the ones that matter here are below.
- `analyse.py` → `funding_vs_burden_us_fy2023-2025.csv`: one row per matched disease (71, plus HIV/AIDS), and ME/CFS,
  long COVID (NIH category) and long COVID with RECOVER. Columns: `kind` (c = common worldwide, g = mainly low-income
  regions, h = HIV/AIDS, m = ME/CFS, l = long COVID), `group` (Cancer, NCD, Infectious, Maternal/neonatal, Injuries),
  `ringed` (1 = drawn as a ring), funding a year, US DALYs with GBD's 95% range (model: 90%), then the default trend,
  shortfall (trend ÷ actual; above 1 = below the trend), 90% range and rank, then the same against each trend
  (`_common`, `_all`, `_own` = the low-income diseases alone), and the RCDC categories, GBD causes and where the match
  comes from.
- `funding_burden_interactive.html`: the chart on the page, built from the papers and trials chart
  (`../expanded/burden_interactive.html`) with the same trend lines and 90% bands, log/linear switch with zoom,
  legend groups, trend picker, shortfall list, data table and downloads. Ids and classes start with `nfb-`.

Run from the repo root: `python3 -I nih_funding/fetch.py`, then `python3 -I nih_funding/analyse.py`, then
`python3 -I tools/build_catalog.py`. Needs numpy.

## Method

- Funding: mean NIH funding a year over FY2023–FY2025, all on NIH's current method (FY2023 and FY2024 use the
  recalculated amounts where NIH gives them). Skin Cancer starts in FY2024, so it uses FY2024–2025.
- Burden: GBD 2023 DALYs for the United States, 2023, all ages, both sexes (national files in `../gbd/`).
  ME/CFS and long COVID come from the ME/CFS model (`../global_burden/`), US, 2026, CCC criteria, both post-COVID
  routes averaged: all ME/CFS 757,000 DALYs (90% range 438,000–1.33 million); long COVID including post-COVID ME
  796,000 (511,000–1.25 million). These are the same figures as the US national view of the 120-disease chart.
- Matching: NIH's own matching of RCDC categories to GBD causes, from its 2019 report "NIH funding vs. global burden
  of disease" (https://report.nih.gov/report-nih-funding-vs-global-burden-disease, source file "Burden 2017
  Matching_Final.xlsx", 74 categories). Changes:
  - Left out broad groups that hold many of the other dots (Cancer, Heart Disease, Lung, Digestive Diseases,
    Injury, Mental Illness, Nutrition, Substance Abuse).
  - Left out nested duplicates: Anorexia (inside Eating Disorders), Headaches (Migraine kept), Hodgkin's (inside
    Lymphoma), Preterm birth (inside Neonatal disorders), Drug Abuse (NIDA only; reported differently, footnote 6,
    and it holds Opioids and Methamphetamine).
  - Left out the four hepatitis categories (NIH matched them to acute hepatitis only, which misses almost all of
    their burden) and malaria (no US burden).
  - Alzheimer's uses the AD/ADRD category, which matches GBD's "Alzheimer's disease and other dementias" better than
    Alzheimer's alone. Prescription Drug Abuse no longer exists; Opioid Misuse and Addiction takes its place.
  - Added 18 one-to-one matches NIH did not have: ALS, bipolar disorder, COVID-19, esophageal, stomach and skin
    cancer, low back pain, neck pain, osteoarthritis, atopic dermatitis, PCOS, cocaine use, congenital heart disease,
    pulmonary hypertension, hearing loss, thalassemia, maternal disorders, pulmonary fibrosis and sarcoidosis
    (column `match` = "added").
- Groups, as in the papers and trials charts: "mainly low-income regions" uses the same hand-made list
  (`../expanded/README.md`); of the matched diseases only tuberculosis, sickle cell disease and thalassaemia are on it.
  The other 68 are "common worldwide".
- Trends, as in `../expanded/shortfalls.py`: least squares of log10(funding) on log10(US DALYs). By default ME/CFS,
  long COVID and the 68 common worldwide diseases are measured against the trend of the common worldwide diseases,
  and the 3 low-income ones against the trend of all 71. On the page the reader picks the trend in the legend, and every
  row is then measured against it. HIV/AIDS is shown (ringed) but left out of every trend: NIH reports its whole AIDS
  budget for it, overhead and buildings included (footnote 8).
- Shortfall = trend at the burden ÷ actual funding. 90% range: 4,000 draws, each with a bootstrap resample of the
  diseases behind the trend and every row's burden drawn from a lognormal fitted to its interval (GBD 95%, model 90%).
  Unlike papers and trials, funding is not a count, so there is no counting noise. Random seed 1825514938. The band
  around a trend line on the chart is its 90% confidence band.
- Long COVID with RECOVER: NIH's long COVID category leaves out RECOVER, its main long COVID programme, which is paid
  from separate pandemic money (footnote 11). RECOVER got $1.15 billion over four years from 2021 and $515 million over
  four years from 2024/25 (NIH statements). Spread evenly, that adds about $235 million a year to FY2023–2025. This is
  rough: real yearly spending was uneven.

## Results

- Trend of the 68 common worldwide diseases: log10($M) = −0.404 + 0.455 × log10(DALYs), R² = 0.29. Ten times the
  burden goes with only about 3 times the funding, and burden explains less than a third of the spread. All 71:
  slope 0.394, R² 0.27. Earlier studies also found that burden explains only part of how NIH divides its money
  (Gillum et al. 2011, PLoS One; Ballreich et al. 2021, JAMA Network Open).
- ME/CFS: $12.7 million a year. The common worldwide trend predicts $187 million for its burden: **14.7× below the
  trend** (90% range 10.4–20.9). Only neck pain is further below (rank 2 of 69). Against all 71: 15.2× (11.2–21.0).
- Long COVID: $112 million a year in NIH's category, 1.7× below the trend (1.3–2.3), rank 18. With RECOVER spread
  evenly, $347 million: 1.8× above the trend.
- Furthest below the trend after ME/CFS: neck pain (47×), peptic ulcer (11×), gallbladder disease (8×), sudden infant
  death (7×), migraine (7×), psoriasis (6×), low back pain (6×), PCOS (5.5×). Furthest above: tuberculosis and
  Alzheimer's (about 10×), sexually transmitted infections (8×), infertility and maternal disorders (6–7×), COVID-19
  (5×).

## Caveats

- The slope matters. With a shallow trend, a disease's expected funding changes little with burden. A different set
  of diseases would give a somewhat different slope and so a different shortfall.
- RCDC categories are found by text mining and overlap: one grant can count in several categories. They are not
  NIH's budget lines.
- RCDC and GBD categories rarely match exactly. Some research categories are broader than the disease (e.g. Violence
  Research vs interpersonal violence; Hypertension vs hypertensive heart disease, which leaves out most of the
  stroke and heart attacks that high blood pressure causes).
- US burden says nothing about global need. Tuberculosis and HIV sit high partly because NIH funds research for the
  world, not only for the US.
- ME/CFS and long COVID burden comes from a model, not from GBD (GBD has no ME/CFS cause). Their 90% ranges carry
  that uncertainty. The two overlap: post-COVID ME counts in both.
- The ME/CFS category may include some long COVID work and the reverse.
- FY2025 had grant terminations and the method change; averaging three years softens both.
- GBD and WHO data have non-commercial terms (see the licence note on the page).
