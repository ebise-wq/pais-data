# Research activity vs global disease burden

`burden_vs_research.py` plots average yearly PubMed papers and interventional trials (2021–2025)
against global DALYs from GBD 2023 (`../gbd/`: one level-3 and one level-4 cause file; global, both sexes, all ages, 2023).

- ME/CFS DALYs are set by hand to 25 million (including post-COVID ME/CFS). GBD has no ME/CFS cause.
- Only the 13 repo diseases with a matching GBD cause are shown: MS, RA, Crohn's, UC, psoriasis,
  epilepsy (GBD "Idiopathic epilepsy"), schizophrenia, bipolar disorder, Parkinson's, HIV/AIDS,
  ALS (GBD "Motor neuron disease"), endometriosis, type 1 diabetes (level 4).
- Type 1 diabetes uses GBD "Diabetes mellitus type 1" (3.14M). GBD counts "Chronic kidney disease
  due to diabetes mellitus type 1" (3.06M) under CKD, so it is not included.
- Left out, no GBD cause at level 3 or 4: long COVID, celiac, SLE, fibromyalgia, POTS, IBS,
  Sjögren's, Gulf War illness, post-treatment Lyme, cystic fibrosis.
- Dashed line: least-squares fit in log-log space, excluding ME/CFS. The fit is weak
  (R² 0.50 for papers, 0.30 for trials, n=13), so the "expected" values are rough.
- Whiskers: GBD 95% uncertainty interval.

## Shortfall with CCC burden estimates

`shortfall_ccc.py` gives the shortfall (expected / actual papers or trials per year, 2021–2025) for four
ways of grouping ME/CFS and long COVID, using the CCC column of [Rozendal, 2026. ME/CFS burden model.](https://data.howtosolveadisease.org/global-burden.html) (v11.2)
(Monte Carlo, 300,000 draws, year 2026). Output: `shortfall_ccc_2021-2025.csv`.

- Expected = the log-log trend through the 13 GBD comparison diseases, read off at the group's DALYs.
- All ME/CFS uses every ME/CFS paper or trial (including those that also name long COVID). Classic
  ME/CFS leaves out the ones that also name long COVID (2021–2025: 150 papers, 19 trials). Long COVID
  uses the long COVID counts. The combined row is long COVID + classic ME/CFS.
- `p5/p95_burden`: 90% range from the burden estimate alone. The trend is monotonic, so the DALY
  percentiles map straight onto shortfall percentiles.
- `p5/p95_burden_and_fit`: also includes uncertainty in the trend line (4,000 bootstrap resamples of the
  13 diseases, with lognormal DALY draws fitted to the median and 90% range).
- The trend is shallow (slope 0.34 for papers, 0.23 for trials in log-log), so the expected count changes
  little with burden. Comparator DALYs are GBD 2023; the ME/CFS model is for 2026.
- Plots: `papers_vs_dalys_ccc_2021-2025.png` and `trials_vs_dalys_ccc_2021-2025.png` show All ME/CFS (CCC median
  and 90% range) on the scatter with the 13 GBD diseases (GBD intervals left off to reduce clutter), square, sized for phone screens. The trend key gives R².
  The shortfall range on the plots is the wider one (burden and trend-fit uncertainty).

## Long COVID trials over time

`long_covid_trials.py` → `long_covid_trials_per_year.png`: interventional long COVID trials on
ClinicalTrials.gov by start year, 2020–2026 (2026 to the 8 Nov 2026 pull), with ME/CFS as a second
series (trials naming both count in both). Two long COVID studies with start
years 2016 and 2018 are left out (older studies that later added long COVID).
The drug or biologic version (interventional with a DRUG, BIOLOGICAL or GENETIC intervention) is
`drug_trials_per_year.png`, drawn by `sponsor_charts.py` from `sponsor_by_year_2020-2026.csv`; see
`sponsor_README.md`. An earlier version of it and its separate per-year file (re-fetched 11 Nov 2026)
were removed on 25 Nov 2026 because they repeated the same counts.

## Expanded comparison

See `../expanded/` for the same comparison with 120 GBD causes instead of 13.
