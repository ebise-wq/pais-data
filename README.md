# pais-data

How much research do ME/CFS and Long Covid get, compared with other diseases of similar burden?
This repo holds the data pulls, scripts and charts: papers (PubMed), trials (ClinicalTrials.gov and
WHO ICTRP), trial sponsors, and disease burden (GBD 2023 DALYs) for 173 comparison diseases.

**Browse everything on one page:** https://data.howtosolveadisease.org/ (every chart and data
file, with short notes and download links). Vercel serves it from
the `docs/` folder on `main`.

## Folders

| Folder | What is in it |
|---|---|
| [`expanded/`](expanded/) | Main analysis: research vs burden for 173 diseases, with search checks |
| [`expanded/ictrp/`](expanded/ictrp/) | Trials in all registries (WHO ICTRP) vs ClinicalTrials.gov; ME/CFS trial criteria |
| [`sex/`](sex/) | Does research differ by which sex a disease mostly affects? |
| [`analysis/`](analysis/) | First 13-disease comparison, trial sponsor types, Long Covid trials over time |
| [`clinicaltrials/`](clinicaltrials/) | ClinicalTrials.gov pulls for 24 diseases, and the sponsor pull |
| [`pubmed/`](pubmed/) | PubMed papers per year for 24 diseases |
| [`gbd/`](gbd/) | GBD 2023 burden files (IHME) |
| [`fda_guidance/`](fda_guidance/) | Do companies start more trials in a disease after FDA guidance? |
| [`tools/`](tools/) | `build_catalog.py`, which builds the page in `docs/` and the catalog below |

Each folder has its own README with methods, choices and caveats.

## Running the scripts

Run everything from the repo root, for example `python3 -I expanded/analyse.py`. Scripts need
Python 3 with matplotlib; the `sex/` scripts also need pandas, numpy, scipy and statsmodels. Fetch scripts
call the PubMed and ClinicalTrials.gov APIs and keep raw pages in `cache/` folders, which are not
committed. Data files carry the date they were pulled in their name.

## Adding new work

1. Put scripts, data and charts in the folder for that topic (or a new folder with a README).
2. Add each new chart and data file to [`catalog.json`](catalog.json).
3. Run `python3 -I tools/build_catalog.py`. It rebuilds `docs/index.html` and the catalog below, and lists
   any chart or data file that is not in the catalog yet.
4. Merge into `main`. `main` is the only long-lived branch.

## Licence and data terms

Charts, text and the tables made here are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). You can
share, copy and adapt them, also commercially (an article, a talk, a company's fundraising deck), if you give credit with
the name Siebe Rozendal or a link to the site (either is enough), and say if you
changed anything. The credit line on each chart is enough. Removing it, or presenting the work as your own, is
not allowed.

Some data keep their own terms. GBD 2023 data (IHME) is free for non-commercial use only; cite as in
[`gbd/citation.txt`](gbd/citation.txt). WHO ICTRP exports: attribute WHO ICTRP, no commercial use. Commercial
users should check those terms for charts built on them. PubMed and ClinicalTrials.gov counts have no such limit.

Code is GPL-3.0 (see [`LICENSE`](LICENSE)).

## Catalog

<!-- catalog:start -->
<!-- Made by tools/build_catalog.py from catalog.json. Do not edit by hand. -->

### Research vs disease burden, 173 diseases

This chart compares how much research a disease gets with how much health it costs people worldwide.

The trend line shows the **usual amount of research** for a given burden. It is a rough guide: burden explains **a bit under half** of the differences between diseases.

ME/CFS has **13.6× fewer papers** and **7.9× fewer trials** than the trend line predicts.

- Research: papers and clinical trials per year, 2021–2025.
- Burden: years of healthy life lost to illness and early death, called DALYs (Global Burden of Disease study, GBD 2023).
- Diseases: every named disease in GBD whose burden can be compared between countries.
- Trend line: goes through the 130 diseases common worldwide. The other 43 are found mainly in low-income regions. In the legend you can pick the line through all 173.
- Trials with several conditions: count as a share for each condition.
- Research under other names: is added for 99 diseases. Valve surgery, for example, counts towards valvular heart disease. A sample was read to see what share is about the disease, and only that share is added.
- ME/CFS: includes ME/CFS after COVID-19. The 90% range is 9.5–19.2× for papers and 4.8–12.6× for trials.
- Fit of the trend line: R² is 0.45 for papers and 0.43 for trials.

Page: https://data.howtosolveadisease.org/research-vs-burden.html

| File | What it is | Rows |
|---|---|---|
| [`expanded/research_vs_burden_2021-2025.csv`](expanded/research_vs_burden_2021-2025.csv) | Start here: the page's current numbers, one row per disease or group (173 diseases and 4 ME/CFS and Long Covid groups). Burden in DALYs, papers and interventional trials per year (2021–2025), the number expected for that burden, the shortfall (expected ÷ actual; above 1 = less research than expected) with its 90% range, and the rank (1 = largest shortfall). Measured against the trend of the common worldwide diseases. | 177 |
| [`expanded/burden_interactive_2021-2025.json`](expanded/burden_interactive_2021-2025.json) | Data behind the interactive charts: each disease's counts, burden, group, shortfall against its reference trend with 90% range and rank (and against its own group's trend for diseases mainly in low-income regions), and the comparator-set table. | 177 |
| [`expanded/counts_all_2026-12-17.csv`](expanded/counts_all_2026-12-17.csv) | The 176 named diseases and 4 groups from the own searches: burden, papers per year and weighted trials per year, 2021–2025, all pulled on 2026-12-17. The chart adds research filed under other names (match check) and leaves out 3 diseases. | 180 |
| [`expanded/queries_2026-11-11.csv`](expanded/queries_2026-11-11.csv) | The exact PubMed and ClinicalTrials.gov search for each cause. | 111 |
| [`expanded/search_checks_2026-12-17.csv`](expanded/search_checks_2026-12-17.csv) | Search check for the 176 diseases: share of 25 random titles on topic for each search and its wider version, then every sampled title with its label. | 698 |
| [`expanded/trial_checks_2026-12-17.csv`](expanded/trial_checks_2026-12-17.csv) | Trials search check: share of sampled ClinicalTrials.gov trials on topic for each search and its wider version, then every sampled trial with its label. | 673 |
| [`expanded/match_check_2026-12-18.csv`](expanded/match_check_2026-12-18.csv) | Match check: papers and trials per year, 2021–2025, in fields where research on a disease is filed under other names, minus the disease's own search. | 157 |
| [`expanded/match_samples_2026-12-18.csv`](expanded/match_samples_2026-12-18.csv) | Match check: 40 random titles from each field that could move a dot, with the label given to each (which disease it is about, if any). | 6,151 |
| [`expanded/match_extras_2026-12-18.csv`](expanded/match_extras_2026-12-18.csv) | Match check: the extra papers and trials per year each disease would get from those fields, and whether that moves its dot outside its 90% range. | 88 |
| [`expanded/match_corrections_2026-12-18.json`](expanded/match_corrections_2026-12-18.json) | Match check, as used on the chart: for each corrected disease, its related topics (search, papers or trials per year, the label value of every sampled item) and their overlaps; the 3 diseases left out; the 19 "A fix exists" tags. | 3 |
| [`expanded/match_decisions_2026-12-18.csv`](expanded/match_decisions_2026-12-18.csv) | Match check: per disease, the fix each field allows under rules 6–8, the burden spread among 22 high-income countries, and the "A fix exists" tag. | 180 |

Notes: [`expanded/README.md`](expanded/README.md)

#### By country (25 countries and the EU)

Pick a country in the scatterplot above to see its own papers. Each country has its own trend line.

ME/CFS has fewer papers than the trend line predicts in every country. **Norway** comes closest and **India** is furthest below.

- Papers: from 2021–2025. A paper counts for every country with an author there.
- Research under other names: is added for each country, as in the worldwide chart.
- National burden: gives almost the same result: Norway 1.8×, UK 4.9×, US 10.5×. The national ME/CFS burden comes from Rozendal, 2026. ME/CFS burden model. It covers 22 of the 25 countries (not China, India or Brazil).
- European Union: 14 member states with about 85% of its people, counted as one. ME/CFS has 8.7× fewer papers there (90% range 6.4–12.3), on EU burden.
- Norway: the 90% range is 1.1–3.0×.

Page: https://data.howtosolveadisease.org/research-vs-burden.html#burden-countries

| File | What it is | Rows |
|---|---|---|
| [`burden_countries/papers_by_country_2026-12-17.csv`](burden_countries/papers_by_country_2026-12-17.csv) | PubMed papers 2021–2025 for each of the 180 diseases and groups (176 + 4) in each of 25 countries (whole counting by author affiliation), in 14 EU member states as one, and worldwide, with and without animal-only studies; all pulled 2026-12-17. | 4,860 |
| [`burden_countries/field_papers_by_country_2026-12-18.csv`](burden_countries/field_papers_by_country_2026-12-18.csv) | Match check by country: papers 2021–2025 on each related topic that the chart adds to a disease, in each country, the 14 EU members as one and worldwide; pulled 2026-12-18. | 3,321 |
| [`burden_countries/countries_interactive_2021-2025.json`](burden_countries/countries_interactive_2021-2025.json) | Data behind the interactive charts: counts, burden, each country's trend fit, and the ME/CFS and Long Covid shortfalls with 90% ranges and ranks. | 177 |
| [`burden_countries/term_test_2026-11-28.csv`](burden_countries/term_test_2026-11-28.csv) | Test of the country affiliation filters against OpenAlex on samples of real papers: recall and precision per country. | 25 |

Notes: [`burden_countries/README.md`](burden_countries/README.md)

#### Trials in all registries (WHO ICTRP)

ClinicalTrials.gov misses trials that are registered elsewhere.

Counting **all registries** gives a typical disease **1.9× as many trials**. ME/CFS gains 2.5×.

With that correction, ME/CFS has **6.0–7.8× fewer trials** than the trend line predicts, instead of 7.9×.

- Typical disease: the median of 18 diseases with enough trials to compare.
- Coverage: we have data from all registries for 30 of the 173 diseases.
- Chinese registries: without the two Chinese registries, ME/CFS gains 1.8×.
- Groups: common worldwide diseases and those of low-income regions gain about equally.

Page: https://data.howtosolveadisease.org/research-vs-burden.html#ictrp

| File | What it is | Rows |
|---|---|---|
| [`expanded/ictrp/ictrp_vs_ctgov_2021-2025.csv`](expanded/ictrp/ictrp_vs_ctgov_2021-2025.csv) | Trials per disease in all registries vs ClinicalTrials.gov, 31 diseases. | 31 |
| [`expanded/ictrp/mecfs_trial_criteria.csv`](expanded/ictrp/mecfs_trial_criteria.csv) | Every ME/CFS trial started 2021–2025, classified by diagnostic criteria. Checked by hand. | 114 |
| [`expanded/ictrp/ms_ra_trial_sample.csv`](expanded/ictrp/ms_ra_trial_sample.csv) | Random sample of 60 MS and 60 RA trials, classified by hand for comparison. | 120 |
| [`expanded/ictrp/raw/export*.xml.gz`](expanded/ictrp/raw) | Raw ICTRP XML exports (5 files), downloaded by hand on 19 Nov 2026. WHO ICTRP terms: no commercial use. |  |

Notes: [`expanded/ictrp/README.md`](expanded/ictrp/README.md)

### Long Covid and ME/CFS trials

New Long Covid trials **peaked in 2023** and have fallen since. ME/CFS has had few new trials every year.

Companies led **23%** of the Long Covid drug trials and **10%** of the ME/CFS ones (one trial). For diseases with a similar burden, a typical share is **27%**.

- Year: the year a trial started.
- Drug trials: include biologics, such as antibodies.
- Led by a company: the lead sponsor is commercial. Shares are for 2021–2025.
- Similar burden: 25 diseases with 10–30 million DALYs (years of healthy life lost) a year. 27% is the median; the shares run from 0% to 83%.
- Trials with several conditions: count as a share for each condition in the company comparison.

Page: https://data.howtosolveadisease.org/trials.html

<a href="analysis/drug_trials_per_year.png"><img src="analysis/drug_trials_per_year.png" width="260" alt="Long Covid and ME/CFS trials per year"></a> <a href="analysis/sponsor_comparison.png"><img src="analysis/sponsor_comparison.png" width="260" alt="Commercial drug trials vs similar-burden diseases"></a>

Long Covid and ME/CFS trials per year, drug trials, commercial sponsor: [`analysis/sponsor_per_year.png`](analysis/sponsor_per_year.png)

Long Covid and ME/CFS trials per year, all trial types: [`analysis/all_trials_per_year.png`](analysis/all_trials_per_year.png)

Long Covid and ME/CFS trials per year, all trial types, commercial sponsor: [`analysis/all_trials_sponsor_per_year.png`](analysis/all_trials_sponsor_per_year.png)

| File | What it is | Rows |
|---|---|---|
| [`analysis/sponsor_by_disease_2021-2025.csv`](analysis/sponsor_by_disease_2021-2025.csv) | Per disease (25 with 10–30M DALYs, Long Covid, ME/CFS): drug trials, commercial count and share, large-pharma-led trials; weighted, with unweighted counts. | 27 |
| [`analysis/sponsor_by_year_2020-2026.csv`](analysis/sponsor_by_year_2020-2026.csv) | Drug trials and commercial trials per disease per start year, from the pull of 25 Nov 2026 (the per-year charts show Long Covid and ME/CFS). | 182 |
| [`clinicaltrials/sponsor_trials_2026-12-18.csv`](clinicaltrials/sponsor_trials_2026-12-18.csv) | One row per drug trial per disease for the comparison chart: the 173-disease page's trials from each disease's own search, with their weights, lead sponsor, sponsor class, phase, title. | 10,091 |
| [`clinicaltrials/sponsor_trials_2026-11-25.csv`](clinicaltrials/sponsor_trials_2026-11-25.csv) | Pull of 25 Nov 2026: one row per drug trial per disease (lead sponsor, sponsor class, phase, title). Input of the per-year charts. | 13,865 |
| [`clinicaltrials/sponsor_all_types_2026-11-26.csv`](clinicaltrials/sponsor_all_types_2026-11-26.csv) | Every interventional Long Covid and ME/CFS trial started 2020–2026, any type, with its lead sponsor class. | 662 |

Notes: [`analysis/README.md`](analysis/README.md), [`analysis/sponsor_README.md`](analysis/sponsor_README.md)

### Research by which sex a disease mostly affects, 173 diseases

Diseases that mostly affect women do not get clearly more or less research than others with the same burden.

For every 10 percentage points more women, a disease gets **1.01× the papers** and **1.02× the trials**. That is almost no difference.

Within disease groups, such as cancer or infections, diseases with more women get **somewhat more** of both. The share of women per disease is a **best guess**.

- All diseases: the 95% interval is 0.89–1.15 for papers and 0.86–1.22 for trials.
- Within disease groups: 1.13× the papers (1.00–1.27) and 1.19× the trials (1.01–1.40). The groups are cancer, infectious, neglected tropical, maternal and newborn, nutritional, and other non-communicable diseases.
- Share of women: entered by hand for each of the 173 diseases.

Page: https://data.howtosolveadisease.org/sex.html

| File | What it is | Rows |
|---|---|---|
| [`sex/sex_by_disease_2021-2025.csv`](sex/sex_by_disease_2021-2025.csv) | Per disease: sex group, female share with its basis and confidence, DALYs, papers and trials per year and their ratio to the trend. | 173 |
| [`sex/sex_results_2021-2025.csv`](sex/sex_results_2021-2025.csv) | Every regression model, robustness check and sex-class average in one table (column `table` says which). | 81 |

Notes: [`sex/README.md`](sex/README.md)

### Research shortfall of diseases with a fix, 28 diseases

The question behind this site is: **which diseases are neglected in research and development (R&D), and by how much?**

For some, the neglect is in research. But where a cheap, proven fix exists, such as a vaccine or glasses, much of the neglect is in **delivery**: getting it to people.

If the fix reached everyone, **8 of 27** such diseases would still get fewer papers than their burden predicts, down from 25. For trials it is **7 of 26**, down from 24.

- Shortfall: the papers (or trials) a year that a disease’s burden predicts, divided by the number it gets. 2× means it gets half.
- Which diseases: 28 have a fix. 27 of them are clearly rarer in high-income countries than in the world, and only those are adjusted.
- Trials: cover 26 diseases, because measles has no trials figure.

Page: https://data.howtosolveadisease.org/fix-exists.html

| File | What it is | Rows |
|---|---|---|
| [`expanded/fix_adjusted_2021-2025.json`](expanded/fix_adjusted_2021-2025.json) | Per disease with a listed fix: the fix, the rate ratio (high-income ÷ world, all ages), burden as it is and adjusted, and papers and trials shortfall and rank as it is and adjusted. | 28 |

Notes: [`expanded/README.md`](expanded/README.md)

### Public biomedical R&D funding and output, 2024

Countries with bigger biomedical research budgets publish more papers, but not in proportion.

**Portugal** publishes the most for its budget. **Japan and the US** publish the least.

This is a **rough signal**, not a ranking of efficiency. Seven budgets are estimates, and China’s is a guess.

- Budgets: government money for biomedical research in 2024, for 19 countries.
- Unit: PPS, a currency unit that buys the same in every country. The US spends 32 billion and China about 14 billion.
- Output: medical papers and citations.
- Not in proportion: the slope is 0.76 on log scales: twice the budget goes with about 1.7 times the papers.

Page: https://data.howtosolveadisease.org/funding.html

| File | What it is | Rows |
|---|---|---|
| [`funding/biomedical_rnd_2024.csv`](funding/biomedical_rnd_2024.csv) | One row per country or funder: 2024 budget (reported, estimated or guessed, with range and % of GDP), its split by funding type, medicine papers 1999–2024 and 2024 citations, and how each estimate was built. Compiled in a separate session; that code is not in the repo. | 24 |

Notes: [`funding/README.md`](funding/README.md)

### Funding vs disease burden, NIH and Horizon Europe

Diseases with a bigger burden get more NIH money, but not in proportion. Ten times the burden brings about 3–4 times the money.

For its burden, **hepatitis A** gets the least. **Infertility** and **Alzheimer’s and other dementias** are among those that get the most.

ME/CFS gets **$12M**, where the trend line predicts **$166M**. Long Covid is about on the line.

- NIH money: fiscal year 2025, from the US National Institutes of Health.
- Burden: years of healthy life lost (DALYs, GBD 2023). The numbers above use US burden.
- Diseases: 59 of the 173 diseases in the papers-vs-burden scatterplot, because NIH reports only these by name.
- Also far below the line: peptic ulcer disease, gallstones, migraine and polycystic ovary syndrome.
- Also far above the line: neuroblastoma and macular degeneration.
- ME/CFS: 13.8× below the line (90% range 9.5–20.0).
- Long Covid: includes an estimate for RECOVER, NIH’s main Long Covid programme.
- Horizon Europe: pick it in the chart. It covers EU projects signed 2021–2026, against global burden, for the first 120 diseases. ME/CFS gets €17.4M from 4 projects, 2.5× below the line (90% range 1.7–3.8). Long Covid is not shown there; the caveats explain why.
- Fit of the trend line: R² is 0.48 with US burden.

Page: https://data.howtosolveadisease.org/nih-funding.html

| File | What it is | Rows |
|---|---|---|
| [`nih_funding/funding_vs_burden_fy2025.csv`](nih_funding/funding_vs_burden_fy2025.csv) | One row per disease or group: NIH funding in FY2025, US and global DALYs with range, group (common worldwide or mainly low-income regions), shortfall with 90% range against each trend, rank, and the RCDC categories and GBD causes matched. | 63 |
| [`nih_funding/nih_rcdc_2026-11-30.csv`](nih_funding/nih_rcdc_2026-11-30.csv) | NIH's RCDC table: all 332 categories, funding in $ millions for FY2008–FY2025, FY2023–24 on the new method, and NIH's footnote numbers. | 332 |

Notes: [`nih_funding/README.md`](nih_funding/README.md)

#### Horizon Europe, 2021–2026

Horizon Europe is the EU’s research programme. **2,146 of its 25,144 projects** target at least one of the diseases we looked for. They get €5.1 billion of the €69.0 billion.

ME/CFS has **4 projects** (€17.4M). The largest, DISCOVER-ME (€7.6M), is the only one about ME/CFS alone.

The 2026 call on long-term conditions after infection funded five projects. **Two are about Long Covid**: REALIGN (€7.9M) and RESTART (€8.0M, which also covers post-sepsis). **None is about ME/CFS**.

- Projects: signed from July 2021 to 22 December 2026.
- Labels: an AI model labelled the main target diseases of each project, following a fixed rule. About 10,200 projects with no sign of health research were not read.
- Diseases: the first 120 of the papers-vs-burden scatterplot, ME/CFS and Long Covid. The 56 diseases added in December 2026 were not labelled.
- No project: 13 of the 120 diseases have none.

Page: https://data.howtosolveadisease.org/nih-funding.html#horizon-europe

| File | What it is | Rows |
|---|---|---|
| [`horizon_europe/funding_vs_burden_he.csv`](horizon_europe/funding_vs_burden_he.csv) | One row per disease or group: EU funding (in full and split between a project's diseases), number of projects and of unclear ones, global DALYs with range, rank, shortfall with 90% range against each trend, and the three largest projects. | 124 |
| [`horizon_europe/labels_2026-12-31.csv`](horizon_europe/labels_2026-12-31.csv) | Every project with a disease label or marked unclear (2,566 of 25,144): acronym, signing date, status, EU contribution, diseases, and why it was unclear. Projects not listed have no disease. | 2,566 |

Notes: [`horizon_europe/README.md`](horizon_europe/README.md)

### ME/CFS + Long Covid funding over time, US, Netherlands and EU

Money set aside for ME/CFS and Long Covid is a small part of each funder’s budget for health research.

In 2025 it was **1.5%** in the Netherlands, **0.50%** at NIH in the US and **0.31%** in the EU. ME/CFS alone gets a small part of that.

Dutch Long Covid money ends in 2028.

- Reading the charts: tap a year for its amounts. Lighter, dashed years are money committed for later.
- Budget: government money for health research that is given out as grants.
- Netherlands: 1.4–2.1% a year since 2021.
- NIH: up to 0.86% in 2023, mostly from its Long Covid programme RECOVER.

Page: https://data.howtosolveadisease.org/funding-time.html

<a href="funding_over_time/amounts_us.png"><img src="funding_over_time/amounts_us.png" width="260" alt="ME/CFS + Long Covid funding"></a> <a href="funding_over_time/grants_share_both.png"><img src="funding_over_time/grants_share_both.png" width="260" alt="Share of the grants budget for health research"></a>

ME/CFS + Long Covid funding, netherlands: [`funding_over_time/amounts_nl.png`](funding_over_time/amounts_nl.png)

ME/CFS + Long Covid funding, eu: [`funding_over_time/amounts_eu.png`](funding_over_time/amounts_eu.png)

Share of the grants budget for health research, me/cfs: [`funding_over_time/grants_share_mecfs.png`](funding_over_time/grants_share_mecfs.png)

Share of the grants budget for health research, long covid: [`funding_over_time/grants_share_long_covid.png`](funding_over_time/grants_share_long_covid.png)

| File | What it is | Rows |
|---|---|---|
| [`funding_over_time/funding_by_year_2018-2030.csv`](funding_over_time/funding_by_year_2018-2030.csv) | Per year, funder and disease: amount in US$ or € million, € million, € per resident, grants budget for health research and % of it, and whether it is a later year with only committed money. | 72 |
| [`funding_over_time/eu_projects_2026-12-31.csv`](funding_over_time/eu_projects_2026-12-31.csv) | EU projects counted (CORDIS): dates, EU contribution, share for ME/CFS and Long Covid, and why. | 17 |

Notes: [`funding_over_time/README.md`](funding_over_time/README.md)

### PAIS burden and ME

This model shows how much disease burden long-term illness after infections (PAIS) causes in 24 high-income countries. You can switch to the Netherlands.

With the starting numbers, ME is **44% of patients** but **66% of the disease burden**, because it is more disabling than most other PAIS. Long Covid is also 66% of the burden: the two overlap in post-COVID ME.

It is an **illustration**. Some inputs are my own guesses, and you can change every one of them.

- PAIS: post-acute infection syndromes.
- Long Covid and ME: come from Rozendal, 2026. ME/CFS burden model.
- Post-Lyme and post-sepsis: are based on published studies.
- The other numbers: are my guesses, based on reading the literature.
- Uncertainty: a panel below shows the 90% range of each number and the steps behind it.

Page: https://data.howtosolveadisease.org/pais-burden.html

| File | What it is | Rows |
|---|---|---|
| [`global_burden/pais_draws_2026-11-28.json`](global_burden/pais_draws_2026-11-28.json) | Long Covid and ME from the ME/CFS burden model for the PAIS page: medians and 2,000 linked draws (CCC, 2026, both routes) for the Netherlands and summed over 24 high-income countries. | 7 |

Notes: [`pais/README.md`](pais/README.md)

### How disabling is each disease? GBD disability weights

A **disability weight** says how much health a person loses while living with a disease. It runs from 0 (full health) to 1 (as bad as death).

Disease burden is built on these weights: a year lived with a weight of 0.2 counts as **0.2 years of healthy life lost**. Years lost to early death are added to that.

Most diseases have several weights, from their lightest to their heaviest state. The dot shows the **average patient**.

- Health states: the Global Burden of Disease study (GBD) splits each disease into states, such as mild, moderate and severe. Each state has its own weight.
- Average patient: all healthy years lost to living with the disease, divided by the number of people who have it (whole world, 2021). People without symptoms count too.
- Which diseases: the 173 diseases on the research vs burden page, plus ME/CFS and Long Covid. Aortic aneurysm has no weight, because GBD only counts deaths from it.
- ME/CFS and Long Covid: these are **assumed**, not measured. GBD has no weight for ME/CFS. The ME/CFS numbers and the Long Covid average come from Rozendal, 2026. ME/CFS burden model.

Page: https://data.howtosolveadisease.org/disability-weights.html

| File | What it is | Rows |
|---|---|---|
| [`disability_weights/disability_weights_gbd2021.csv`](disability_weights/disability_weights_gbd2021.csv) | One row per disease: average weight per patient, people living with it and years lived with disability (world, 2021), lowest and highest weight of its health states, and the ids of those states. | 175 |
| [`disability_weights/health_states_gbd2021.csv`](disability_weights/health_states_gbd2021.csv) | One row per health state: name, disability weight with its 95% range, and the description used in the GBD surveys. | 196 |

Notes: [`disability_weights/README.md`](disability_weights/README.md)

### Global ME/CFS burden

This model estimates how many people worldwide have ME/CFS, and how much health they lose.

About **45 million people have ME/CFS now**, about half of them after COVID-19. Together they lose **17.5 million years of healthy life** a year.

These numbers are uncertain. The 90% range for the number of people runs from **27 to 77 million**.

- Definition: the Canadian Consensus Criteria.
- Years of healthy life: Disability-Adjusted Life Years (DALYs). The 90% range is 9.9–31.7 million.
- ME/CFS after COVID-19: there are no reliable estimates of how many people develop it. I used two different routes and took the average. Their estimates differ 2.4-fold.

Page: https://data.howtosolveadisease.org/global-burden.html

| File | What it is | Rows |
|---|---|---|
| [`global_burden/model_output_2026-11-28.json`](global_burden/model_output_2026-11-28.json) | Model output behind the interactive page: Monte Carlo ranges for people and DALYs by criteria, route, age group, year (now and 2040) and country (24 rich countries), with every step's inputs. | 6 |
| [`global_burden/model_inputs_2026-11-28.json`](global_burden/model_inputs_2026-11-28.json) | Model inputs: age bands (UN WPP 2024) for the world and each country, confirmed cases to mid-December 2021 and vaccination in mid-January 2022 (Our World in Data), and IHME's share infected. | 2 |

Notes: [`global_burden/README.md`](global_burden/README.md)

### ME/CFS papers by country, 1996–2025

The US and the UK used to write about **half of all ME/CFS papers**. Their share has fallen since.

The UK’s share fell the most. Germany, Spain and Australia grew.

International papers rose too, but partly because older records often lack the last author’s address.

- Country: the country of the first and last author. If those differ, the paper counts as International.
- Left out: 154 papers on traditional Chinese medicine and 55 studies in rats or mice. Most define the illness by fatigue alone or study animals. 154 of them are from China.

Page: https://data.howtosolveadisease.org/mecfs-countries.html

| File | What it is | Rows |
|---|---|---|
| [`mecfs_countries/papers_countries_2026-11-28.csv`](mecfs_countries/papers_countries_2026-11-28.csv) | One row per ME/CFS paper (4,885, 1996–2026): PMID, year added to PubMed, label (country, INT or UNK), first and last author country with the source of each (PubMed text or OpenAlex), number of authors, paper type, and left_out (tcm or animal: not on the chart). | 4,885 |

Notes: [`mecfs_countries/README.md`](mecfs_countries/README.md)

### Biomedical or psychosomatic? ME/CFS and Long Covid research, 1986–2026

How researchers see an illness shapes what they study: a psychosomatic view tends to lead to talking therapy and exercise, a biomedical view to a search for physical causes and drugs.

Most papers on ME/CFS and Long Covid do not treat them as psychosomatic. About half of both literatures is biomedical.

In 2021–2025, about **10% of ME/CFS papers** and **6% of Long Covid papers** were psychosomatic or about rehabilitation.

- Psychosomatic/rehab: a psychosomatic explanation, or exercise, activity or rehabilitation as the treatment.
- Papers: every paper with psychosomatic or rehab keywords was counted. The rest was estimated from a random sample.
- Trials: registered on ClinicalTrials.gov or ISRCTN.
- Long Covid papers: 3–8% psychosomatic/rehab in each year.

Page: https://data.howtosolveadisease.org/framing.html

<a href="framing/lines_mecfs.png"><img src="framing/lines_mecfs.png" width="260" alt="Psychosomatic/rehab share of ME/CFS research"></a>

| File | What it is | Rows |
|---|---|---|
| [`framing/frames_2026-11-29.csv`](framing/frames_2026-11-29.csv) | One row per sampled paper (1,300): PMID, disease, period, title, journal, PubMed publication types, citations (NIH iCite), the final study type, frame and design (treatment papers), and the Haiku and Opus labels with their reasons (opus_check says which check). | 1,300 |
| [`framing/trials_frames_2026-11-29.csv`](framing/trials_frames_2026-11-29.csv) | One row per registered ME/CFS or Long Covid trial per disease (796 rows): registry (ClinicalTrials.gov or ISRCTN), start year, design from the registry (randomised or not, arms, masking, phase), frame, a hand `override` where set, and the Haiku and Opus labels with reasons. Two off-topic trials are marked in `excluded`. | 798 |
| [`framing/census_frames_2026-12-02.csv`](framing/census_frames_2026-12-02.csv) | Every paper matching the psychosomatic or rehab keywords (3,146 rows, one per paper per disease): PMID, disease, period, title, frame (activity rule applied), activity_treatment, where the label came from (random sample, Haiku or Opus) and Haiku's reason. | 3,146 |
| [`framing/census_estimates_2026-12-02.csv`](framing/census_estimates_2026-12-02.csv) | Per period and frame: papers, keyword papers, the estimated share with its 95% range, total citations and citation-weighted share. The frame charts are drawn from this table. | 65 |

Notes: [`framing/README.md`](framing/README.md)

### Papers and drug trials per year, 184 diseases

See how many papers and drug trials each disease got per year, from 1996 to 2025. **Search and add diseases** to compare them.

The chart starts with ME/CFS and three long-term conditions of similar burden: **schizophrenia, epilepsy and osteoarthritis**.

- Sources: papers from PubMed and trials from ClinicalTrials.gov.
- Drug trials: trials that test a drug, biologic (such as a vaccine or antibody) or gene therapy, as labelled in the register. Trials of exercise, devices, talking therapy or supplements alone are left out.
- Diseases: the 173 of the burden comparison, ME/CFS, Long Covid, and nine conditions without a burden estimate, such as fibromyalgia, POTS and lupus.
- Cumulative: all papers or drug trials since 1996 added up. Earlier ones are not included.
- Mainly low-income regions: diseases much less common in high-income countries, the same group as in the burden comparison.
- Trials with several conditions: count as a share for each condition.
- Research under other names: is added as in the burden comparison. The share found for 2021–2025 is used for every year.

Page: https://data.howtosolveadisease.org/papers-and-trials-per-year.html

| File | What it is | Rows |
|---|---|---|
| [`clinicaltrials/counts_2026-11-08.csv`](clinicaltrials/counts_2026-11-08.csv) | Study counts for 24 diseases: all studies, trials, randomised, drug, phase and industry-led. | 24 |
| [`clinicaltrials/trials_per_year_2026-11-08.csv`](clinicaltrials/trials_per_year_2026-11-08.csv) | Interventional trials per start year, 1996–2026, for 24 diseases. | 24 |
| [`expanded/per_year_2026-12-17.csv`](expanded/per_year_2026-12-17.csv) | Papers and trials per year, 1996–2025, for every disease of the burden comparison (173), ME/CFS, Long Covid and nine conditions without a GBD estimate: trials weighted (and raw), with the searches of the 2021–2025 counts, plus the research found under related terms (papers_related, trials_related) since 2026-12-18. The chart shows drug trials (trials_drug, pulled 2026-12-25). | 5,520 |
| [`clinicaltrials/nct_ids_2026-11-08.json`](clinicaltrials/nct_ids_2026-11-08.json) | The trial IDs (NCT numbers) selected for each of the 24 diseases. | 24 |
| [`pubmed/pubs_per_year_long_2026-11-08.csv`](pubmed/pubs_per_year_long_2026-11-08.csv) | Papers per year with the disease in the title, 1996–2026, for 24 diseases, plus publication-date and MeSH counts. | 744 |
| [`pubmed/queries_2026-11-08.csv`](pubmed/queries_2026-11-08.csv) | The exact PubMed search string for each disease. | 24 |
| [`gbd/IHME-GBD_2023_DATA-*.csv`](gbd) | GBD 2023 DALYs, both sexes, all ages, level-3 and level-4 causes: global (2 files) and national for 25 countries (2 files, used by burden_countries/; Brazil lacks 85 causes). Cite as in gbd/citation.txt. | 79,953 |

Notes: [`clinicaltrials/README.md`](clinicaltrials/README.md), [`pubmed/README.md`](pubmed/README.md), [`gbd/citation.txt`](gbd/citation.txt)

### Does FDA guidance attract drug companies?

The FDA, the US medicines regulator, sometimes publishes **guidance** on testing drugs for a disease. It often names the **endpoint**: the result a trial has to improve, such as no migraine pain after two hours.

The guidance for ME/CFS is **outdated**. It is a draft from 2014 and names no useful endpoints. [I think it needs an update](https://x.com/PatientPersists/status/2136064701385658679), so I wanted to see if there is any evidence that guidance attracts companies.

I found no clear evidence. After guidance came out for **60 diseases**, company trials **rose or fell about as much as in similar diseases without it**. A modest effect could still be hidden: up to about a fifth fewer or a quarter more trials.

- Guidance: FDA documents on developing drugs for one disease, first published from January 2009 to September 2023.
- Company trials: phase 2 and 3 trials (also phase 1/2) of drugs, biologics and gene therapies on ClinicalTrials.gov, led by a company.
- Before and after: the five years before the guidance against years 2 to 6 after it. The first year is skipped, because those trials were planned earlier.
- Above 1×: company trials grew more than in similar diseases. Below 1×, they grew less.
- Similar diseases: for each disease, the ten with the closest number and trend of company trials before the guidance, out of 515 diseases without FDA guidance.
- Chance: the same sums were done 600 times for diseases without guidance, as if they had been given it. The shaded band holds 95% of those runs.
- Result: 0.97 times the change in similar diseases (95% range 0.77–1.19). Chance gives 0.97 too.
- Change of method: the first version gave growing diseases too much weight, and this was corrected after the first results were seen. It gave 1.11 (0.95–1.29), where chance gives 1.04. The conclusion is the same.
- Endpoints: an AI model read each guidance text and noted the endpoint before any trials were counted. Nobody checked its labels.

Page: https://data.howtosolveadisease.org/fda-guidance.html

<a href="fda_guidance/around_guidance.png"><img src="fda_guidance/around_guidance.png" width="260" alt="Company trials around FDA guidance"></a>

| File | What it is | Rows |
|---|---|---|
| [`fda_guidance/guidance.csv`](fda_guidance/guidance.csv) | The 72 guidance documents: date, earlier guidance, what they say about endpoints, and the search terms used to find trials. | 72 |
| [`fda_guidance/per_disease.csv`](fda_guidance/per_disease.csv) | One row per disease: company trials before and after, the change relative to similar diseases, and the share of trials using the named endpoint. | 60 |
| [`fda_guidance/results.json`](fda_guidance/results.json) | The planned results. | 13 |
| [`fda_guidance/checks.json`](fda_guidance/checks.json) | Checks added after the first results: corrected weights, trials with a US site, a planted effect. | 6 |
| [`fda_guidance/more_checks.json`](fda_guidance/more_checks.json) | Use of the named endpoint, two forgotten diseases, and the smallest diseases. | 5 |

Notes: [`fda_guidance/README.md`](fda_guidance/README.md)

### How often are brains studied after death?

Some questions about a neurological disease can only be answered by looking at **brain tissue**. That mostly comes from people who donated their brain.

ME/CFS **may or may not be a neurological disease**. The World Health Organization lists it as one, but its cause is unknown. Brain tissue could help settle that.

So far this has hardly been done. Two large brain banks, in the US and the Netherlands, hold **about 20 donors with ME/CFS** together. They hold more than 1,000 with schizophrenia.

Often fatal diseases get more of this research, so the charts show them apart. Among the others, migraine and fibromyalgia also have very few studies.

- Studies: PubMed papers with the disease in the title and post-mortem and brain words in the title or abstract. Many of those are reviews, animal work or scans, so a random sample was read to estimate how many really examined brains.
- What counts: original research on brain or spinal cord tissue of at least one person who had the disease, after death. Single cases count, and so do new analyses of existing data.
- Diseases: neurological and psychiatric conditions, plus fibromyalgia, ME/CFS and Long Covid. Being on the list does not mean that a disease is known to be neurological.
- Often fatal: at least 20 in every 1,000 patients die of it each year, from Global Burden of Disease figures. It has no figures for Huntington's, progressive supranuclear palsy and multiple system atrophy; they are in this group because of how long patients live.
- Ranges: 95%, from the size of the sample. Diseases without a bar had so few results that all were read.
- US donors: the public inventory of the NIH NeuroBioBank, by the diagnosis given during life. A donor with two diagnoses counts for both.
- Dutch donors: autopsies in the Netherlands Brain Bank's progress report for 2025. ME/CFS comes from a talk in February 2026.
- Order of work: the 17 diseases and the rules were set before any paper was read for the counts, but after a first look at the raw search results and the donor numbers.

Page: https://data.howtosolveadisease.org/brain-studies.html

<a href="brain_studies/studies_number.png"><img src="brain_studies/studies_number.png" width="260" alt="Post-mortem brain studies"></a> <a href="brain_studies/donors.png"><img src="brain_studies/donors.png" width="260" alt="Brains in two brain banks"></a>

Post-mortem brain studies, per 1,000 papers: [`brain_studies/studies_share.png`](brain_studies/studies_share.png)

| File | What it is | Rows |
|---|---|---|
| [`brain_studies/by_disease.csv`](brain_studies/by_disease.csv) | One row per disease: PubMed papers, search hits, hits read, estimated post-mortem brain studies with 95% range, and donors in the US and Dutch brain banks. | 17 |
| [`brain_studies/mecfs_brains.csv`](brain_studies/mecfs_brains.csv) | Every report found in which brains of people with ME/CFS were examined after death: cases, tissue, finding, status, link. | 8 |
| [`brain_studies/papers_labelled_2027-01-01.csv`](brain_studies/papers_labelled_2027-01-01.csv) | The 472 papers that were read, with the label each got (1 counts, 0.5 unclear, 0 does not). | 472 |
| [`brain_studies/nih_donors.json`](brain_studies/nih_donors.json) | Donors per disease in the NIH NeuroBioBank, with the diagnosis labels that were counted. | 4 |

Notes: [`brain_studies/README.md`](brain_studies/README.md)
<!-- catalog:end -->
