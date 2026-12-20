# pais-data

How much research do ME/CFS and long COVID get, compared with other diseases of similar burden?
This repo holds the data pulls, scripts and charts: papers (PubMed), trials (ClinicalTrials.gov and
WHO ICTRP), trial sponsors, and disease burden (GBD 2023 DALYs) for up to 176 comparison diseases.

**Browse everything on one page:** https://data.howtosolveadisease.org/ (every chart and data
file, with short notes and download links). It is served by GitHub Pages from
[`docs/index.html`](docs/index.html) on `main` (Settings → Pages → Deploy from a branch → `main`,
folder `/docs`).

## Folders

| Folder | What is in it |
|---|---|
| [`expanded/`](expanded/) | Main analysis: research vs burden for 176 diseases, with search checks |
| [`expanded/ictrp/`](expanded/ictrp/) | Trials in all registries (WHO ICTRP) vs ClinicalTrials.gov; ME/CFS trial criteria |
| [`sex/`](sex/) | Does research differ by which sex a disease mostly affects? |
| [`analysis/`](analysis/) | First 13-disease comparison, trial sponsor types, long COVID trials over time |
| [`clinicaltrials/`](clinicaltrials/) | ClinicalTrials.gov pulls for 24 diseases, and the sponsor pull |
| [`pubmed/`](pubmed/) | PubMed papers per year for 24 diseases |
| [`gbd/`](gbd/) | GBD 2023 burden files (IHME) |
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
share, copy and adapt them, also commercially (an article, a talk, a company's fundraising deck), if you credit
"Siebe Rozendal · How To Solve A Disease?" with a link to https://ebise-wq.github.io/pais-data/ and say if you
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

Papers and trials per year (2021–2025) set against global DALYs (GBD 2023) for 173 diseases: every named disease in GBD whose burden can be compared between countries. ME/CFS, long COVID and the 130 common worldwide diseases are measured against the trend of the common worldwide diseases; the 43 found mainly in low-income regions against the trend of all 173. Trials are weighted: a trial listing several conditions counts a share for each. For 99 diseases, research filed under other names is added (for example valve surgery for valvular heart disease), weighted by the share of a labelled sample that is about the disease. All ME/CFS has 13.6× fewer papers than the trend predicts for its burden (90% range 9.5–19.2) and 7.9× fewer trials (4.8–12.6). Pick a country to see its own papers, against global or national burden. The trends are loose (R² 0.45 for papers, 0.43 for trials).

Page: https://data.howtosolveadisease.org/burden-120.html

| File | What it is | Rows |
|---|---|---|
| [`expanded/burden_interactive_2021-2025.json`](expanded/burden_interactive_2021-2025.json) | Data behind the interactive charts: each disease's counts, burden, group, shortfall against its reference trend with 90% range and rank (and against its own group's trend for diseases mainly in low-income regions), and the comparator-set table. | 177 |
| [`expanded/counts_all_2026-12-17.csv`](expanded/counts_all_2026-12-17.csv) | The 176 named diseases and 4 groups from the own searches: burden, papers per year and weighted trials per year, 2021–2025, all pulled on 2026-12-17. The chart adds research filed under other names (match check) and leaves out 3 diseases. | 180 |
| [`expanded/burden_vs_research_expanded_2021-2025.csv`](expanded/burden_vs_research_expanded_2021-2025.csv) | One row per disease: DALYs, papers and trials per year (raw and cleaned), trend value and shortfall. | 120 |
| [`expanded/fits_2021-2025.csv`](expanded/fits_2021-2025.csv) | Log-log trend fits for several disease subsets and for the cleaned counts, with the ME/CFS shortfall under each. | 16 |
| [`expanded/queries_2026-11-11.csv`](expanded/queries_2026-11-11.csv) | The exact PubMed and ClinicalTrials.gov search for each cause. | 111 |
| [`expanded/more_diseases_2021-2025.csv`](expanded/more_diseases_2021-2025.csv) | Check with 176 diseases: the 56 named GBD diseases the 120 left out, each with burden, papers and trials per year, shortfall and rank, then the ME/CFS shortfall with 120 and with 176 diseases. | 66 |
| [`expanded/search_checks_2026-12-17.csv`](expanded/search_checks_2026-12-17.csv) | Search check for the 176 diseases: share of 25 random titles on topic for each search and its wider version, then every sampled title with its label. | 698 |
| [`expanded/trial_checks_2026-12-17.csv`](expanded/trial_checks_2026-12-17.csv) | Trials search check: share of sampled ClinicalTrials.gov trials on topic for each search and its wider version, then every sampled trial with its label. | 673 |
| [`expanded/match_check_2026-12-18.csv`](expanded/match_check_2026-12-18.csv) | Match check: papers and trials per year, 2021–2025, in fields where research on a disease is filed under other names, minus the disease's own search. | 157 |
| [`expanded/match_samples_2026-12-18.csv`](expanded/match_samples_2026-12-18.csv) | Match check: 40 random titles from each field that could move a dot, with the label given to each (which disease it is about, if any). | 6,151 |
| [`expanded/match_extras_2026-12-18.csv`](expanded/match_extras_2026-12-18.csv) | Match check: the extra papers and trials per year each disease would get from those fields, and whether that moves its dot outside its 90% range. | 88 |
| [`expanded/match_corrections_2026-12-18.json`](expanded/match_corrections_2026-12-18.json) | Match check, as used on the chart: for each corrected disease, its related topics (search, papers or trials per year, the label value of every sampled item) and their overlaps; the 3 diseases left out; the 19 "A fix exists" tags. | 3 |
| [`expanded/match_decisions_2026-12-18.csv`](expanded/match_decisions_2026-12-18.csv) | Match check: per disease, the fix each field allows under rules 6–8, the burden spread among 22 high-income countries, and the "A fix exists" tag. | 180 |

Notes: [`expanded/README.md`](expanded/README.md)

#### By country (25 countries and the EU)

Papers 2021–2025 by country (whole counting: a paper counts for every country with an author there), shown in the papers-vs-burden scatterplot above. Each country is measured against its own trend of common worldwide diseases; research filed under other names is added for each country as on the global chart. All ME/CFS sits below the trend in every country; Norway is closest (1.8×, 90% range 1.1–3.0), then New Zealand (2.5×). The UK is at 5.4×, the US at 11×, India furthest below at 49×. National burden gives almost the same: Norway 1.8×, UK 4.9×, US 10.5×. National ME/CFS burden comes from Rozendal, 2026. ME/CFS burden model. It covers 22 of the 25 countries (not China, India or Brazil). The European Union as one (14 member states, about 85% of its people; a paper counts once if any author is in one of them): 8.7× (6.4–12.3) on EU burden.

Page: https://data.howtosolveadisease.org/burden-120.html#burden-countries

| File | What it is | Rows |
|---|---|---|
| [`burden_countries/papers_by_country_2026-12-17.csv`](burden_countries/papers_by_country_2026-12-17.csv) | PubMed papers 2021–2025 for each of the 180 diseases and groups (176 + 4) in each of 25 countries (whole counting by author affiliation), in 14 EU member states as one, and worldwide, with and without animal-only studies; all pulled 2026-12-17. | 4,860 |
| [`burden_countries/field_papers_by_country_2026-12-18.csv`](burden_countries/field_papers_by_country_2026-12-18.csv) | Match check by country: papers 2021–2025 on each related topic that the chart adds to a disease, in each country, the 14 EU members as one and worldwide; pulled 2026-12-18. | 3,321 |
| [`burden_countries/countries_interactive_2021-2025.json`](burden_countries/countries_interactive_2021-2025.json) | Data behind the interactive charts: counts, burden, each country's trend fit, and the ME/CFS and long COVID shortfalls with 90% ranges and ranks. | 177 |
| [`burden_countries/term_test_2026-11-28.csv`](burden_countries/term_test_2026-11-28.csv) | Test of the country affiliation filters against OpenAlex on samples of real papers: recall and precision per country. | 25 |

Notes: [`burden_countries/README.md`](burden_countries/README.md)

#### Trials in all registries (WHO ICTRP)

ClinicalTrials.gov misses trials registered elsewhere. For 18 diseases with enough trials, all registries hold a median of 1.9× as many; common worldwide and low-income diseases gain about equally. ME/CFS gains 2.5× (1.8× without the two Chinese registries). Adjusted for this, the ME/CFS trial shortfall on the 173-disease chart is 6.0–7.8× instead of 7.9×. No new registry data: 30 of the 173 diseases are covered.

Page: https://data.howtosolveadisease.org/burden-120.html#ictrp

| File | What it is | Rows |
|---|---|---|
| [`expanded/ictrp/ictrp_vs_ctgov_2021-2025.csv`](expanded/ictrp/ictrp_vs_ctgov_2021-2025.csv) | Trials per disease in all registries vs ClinicalTrials.gov, 31 diseases. | 31 |
| [`expanded/ictrp/mecfs_trial_criteria.csv`](expanded/ictrp/mecfs_trial_criteria.csv) | Every ME/CFS trial started 2021–2025, classified by diagnostic criteria. Checked by hand. | 114 |
| [`expanded/ictrp/ms_ra_trial_sample.csv`](expanded/ictrp/ms_ra_trial_sample.csv) | Random sample of 60 MS and 60 RA trials, classified by hand for comparison. | 120 |
| [`expanded/ictrp/raw/export*.xml.gz`](expanded/ictrp/raw) | Raw ICTRP XML exports (5 files), downloaded by hand on 19 Nov 2026. WHO ICTRP terms: no commercial use. |  |

Notes: [`expanded/ictrp/README.md`](expanded/ictrp/README.md)

### Long COVID and ME/CFS trials

Long COVID trial starts peaked at 155 in 2023 and fell to 70 in 2025. ME/CFS stayed at 8–12 a year. Drug or biologic trials only: long COVID went from 47 in 2023 to 23 in 2025, and ME/CFS had 1–6 a year. Among 25 diseases with 10–30M DALYs, a median of 27% of drug trials in 2021–2025 had a commercial lead sponsor (weighted as on the 173-disease page; from 0% to 83%). Long COVID: 23%; ME/CFS: 10% (1 commercial trial).

Page: https://data.howtosolveadisease.org/trials.html

<a href="analysis/drug_trials_per_year.png"><img src="analysis/drug_trials_per_year.png" width="260" alt="Long COVID and ME/CFS trials per year"></a> <a href="analysis/sponsor_comparison.png"><img src="analysis/sponsor_comparison.png" width="260" alt="Commercial drug trials vs similar-burden diseases"></a>

Long COVID and ME/CFS trials per year, drug trials, commercial sponsor: [`analysis/sponsor_per_year.png`](analysis/sponsor_per_year.png)

Long COVID and ME/CFS trials per year, all trial types: [`analysis/all_trials_per_year.png`](analysis/all_trials_per_year.png)

Long COVID and ME/CFS trials per year, all trial types, commercial sponsor: [`analysis/all_trials_sponsor_per_year.png`](analysis/all_trials_sponsor_per_year.png)

| File | What it is | Rows |
|---|---|---|
| [`analysis/sponsor_by_disease_2021-2025.csv`](analysis/sponsor_by_disease_2021-2025.csv) | Per disease (25 with 10–30M DALYs, long COVID, ME/CFS): drug trials, commercial count and share, large-pharma-led trials; weighted, with unweighted counts. | 27 |
| [`analysis/sponsor_by_year_2020-2026.csv`](analysis/sponsor_by_year_2020-2026.csv) | Drug trials and commercial trials per disease per start year, from the pull of 25 Nov 2026 (the per-year charts show long COVID and ME/CFS). | 182 |
| [`clinicaltrials/sponsor_trials_2026-12-18.csv`](clinicaltrials/sponsor_trials_2026-12-18.csv) | One row per drug trial per disease for the comparison chart: the 173-disease page's trials from each disease's own search, with their weights, lead sponsor, sponsor class, phase, title. | 10,091 |
| [`clinicaltrials/sponsor_trials_2026-11-25.csv`](clinicaltrials/sponsor_trials_2026-11-25.csv) | Pull of 25 Nov 2026: one row per drug trial per disease (lead sponsor, sponsor class, phase, title). Input of the per-year charts. | 13,865 |
| [`clinicaltrials/sponsor_all_types_2026-11-26.csv`](clinicaltrials/sponsor_all_types_2026-11-26.csv) | Every interventional long COVID and ME/CFS trial started 2020–2026, any type, with its lead sponsor class. | 662 |

Notes: [`analysis/README.md`](analysis/README.md), [`analysis/sponsor_README.md`](analysis/sponsor_README.md)

### Research by which sex a disease mostly affects, 173 diseases

After adjusting for burden, the share of patients who are women shows no clear link with research volume across 173 diseases: 1.01× papers per 10 percentage points more women (95% CI 0.89–1.15) and 1.02× trials (0.86–1.22). Adjusting also for disease group, diseases with more women get somewhat more trials (1.19×, 1.01–1.40) and papers (1.13×, 1.00–1.27). The female shares are hand-coded best guesses.

Page: https://data.howtosolveadisease.org/sex.html

| File | What it is | Rows |
|---|---|---|
| [`sex/sex_by_disease_2021-2025.csv`](sex/sex_by_disease_2021-2025.csv) | Per disease: sex group, female share with its basis and confidence, DALYs, papers and trials per year and their ratio to the trend. | 173 |
| [`sex/sex_results_2021-2025.csv`](sex/sex_results_2021-2025.csv) | Every regression model, robustness check and sex-class average in one table (column `table` says which). | 81 |

Notes: [`sex/README.md`](sex/README.md)

### Research shortfall of diseases with a fix, 28 diseases

How short of research are the 28 diseases with a cheap, proven fix, such as a vaccine, a short course of a cheap drug or glasses? The shortfall is the number of papers (or trials) a year that a disease's burden predicts, divided by the number it gets: 2× means half. Most research is done in high-income countries, where 27 of these diseases are rarer than in the world. With the burden at high-income rates, 8 of the 27 adjusted diseases stay below the papers trend (25 before) and 6 of 26 below the trials trend (24 before).

Page: https://data.howtosolveadisease.org/fix-exists.html

| File | What it is | Rows |
|---|---|---|
| [`expanded/fix_adjusted_2021-2025.json`](expanded/fix_adjusted_2021-2025.json) | Per disease with a listed fix: the fix, the rate ratio (high-income ÷ world, all ages), burden as it is and adjusted, and papers and trials shortfall and rank as it is and adjusted. | 28 |

Notes: [`expanded/README.md`](expanded/README.md)

### Public biomedical R&D funding and output, 2024

Government biomedical R&D budgets set against medical papers and citations, 19 countries. The US spends 32 bn PPS; China's budget is a guess (about 14 bn). Papers grow more slowly than budgets (log-log slope 0.76). Portugal publishes most per unit of budget, Japan and the US least. Seven budgets are estimates, so this is a rough signal, not an efficiency ranking.

Page: https://data.howtosolveadisease.org/funding.html

| File | What it is | Rows |
|---|---|---|
| [`funding/biomedical_rnd_2024.csv`](funding/biomedical_rnd_2024.csv) | One row per country or funder: 2024 budget (reported, estimated or guessed, with range and % of GDP), its split by funding type, medicine papers 1999–2024 and 2024 citations, and how each estimate was built. Compiled in a separate session; that code is not in the repo. | 24 |

Notes: [`funding/README.md`](funding/README.md)

### Funding vs disease burden, NIH and Horizon Europe

NIH funding in FY2025 against disease burden (GBD 2023, US or global) for the 59 diseases (of the 173 in the papers-vs-burden scatterplot) that NIH reports by name. Funding rises with burden, but slowly (10× the burden, about 3–4× the money; R² 0.48 with US burden). Furthest below the trend with US burden: hepatitis A ($1M, 16×), peptic ulcer disease, gallstones, migraine and polycystic ovary syndrome; furthest above: infertility, Alzheimer's & other dementias, neuroblastoma and macular degeneration. All ME/CFS gets $12M where the trend of common worldwide diseases predicts $166M: 13.8× below (90% range 9.5–20.0). Long COVID, with an estimate for RECOVER, sits about on the trend. Horizon Europe (EU projects signed 2021–2026, global burden; projects labelled for the first 120 diseases): All ME/CFS gets €17.4M from 4 projects, 2.5× below the trend (90% range 1.7–3.8). Long COVID is left off the Horizon Europe view (see its notes). Pick the funder in the chart.

Page: https://data.howtosolveadisease.org/nih-funding.html

| File | What it is | Rows |
|---|---|---|
| [`nih_funding/funding_vs_burden_fy2025.csv`](nih_funding/funding_vs_burden_fy2025.csv) | One row per disease or group: NIH funding in FY2025, US and global DALYs with range, group (common worldwide or mainly low-income regions), shortfall with 90% range against each trend, rank, and the RCDC categories and GBD causes matched. | 63 |
| [`nih_funding/nih_rcdc_2026-11-30.csv`](nih_funding/nih_rcdc_2026-11-30.csv) | NIH's RCDC table: all 332 categories, funding in $ millions for FY2008–FY2025, FY2023–24 on the new method, and NIH's footnote numbers. | 332 |

Notes: [`nih_funding/README.md`](nih_funding/README.md)

#### Horizon Europe, 2021–2026

Every Horizon Europe project (24,911, signed July 2021 to early December 2026) labelled with the diseases it mainly targets, by an AI model following a fixed rule. 2,134 projects (€5.1 billion of €67.6 billion) target at least one of the first 120 diseases of the papers-vs-burden scatterplot, ME/CFS or long COVID (the 56 diseases added in December 2026 were not labelled). ME/CFS: 4 projects, €17.4M, half of it from DISCOVER-ME, the only project about ME/CFS alone. The 2026 call on post-infection long-term conditions funded four projects; one is about long COVID (REALIGN, €7.9M) and none about ME/CFS. 13 of those 120 diseases have no project. Shown with the funder picker in the chart above.

Page: https://data.howtosolveadisease.org/nih-funding.html#horizon-europe

| File | What it is | Rows |
|---|---|---|
| [`horizon_europe/funding_vs_burden_he.csv`](horizon_europe/funding_vs_burden_he.csv) | One row per disease or group: EU funding (in full and split between a project's diseases), number of projects and of unclear ones, global DALYs with range, rank, shortfall with 90% range against each trend, and the three largest projects. | 177 |
| [`horizon_europe/labels_2026-12-13.csv`](horizon_europe/labels_2026-12-13.csv) | Every project with a disease label or marked unclear (2,547 of 24,911): acronym, signing date, status, EU contribution, diseases, and why it was unclear. Projects not listed have no disease. | 2,547 |

Notes: [`horizon_europe/README.md`](horizon_europe/README.md)

### ME/CFS + long COVID funding over time, US, Netherlands and EU

Dedicated research money for ME/CFS and long COVID as a share of each funder's grants budget for health research, 2025: the Netherlands 1.5% (1.4–2.1% a year since 2021), NIH 0.50% (up to 0.86% in 2023, mostly RECOVER), the EU 0.31%. For ME/CFS alone: the Netherlands 0.40%, NIH 0.025%, the EU 0.016%. In money, NIH peaked at €400M a year (2023), the Netherlands at €15M and the EU at €9.4M (2024). Dutch long COVID money ends in 2028.

Page: https://data.howtosolveadisease.org/funding-time.html

<a href="funding_over_time/amounts_us.png"><img src="funding_over_time/amounts_us.png" width="260" alt="ME/CFS + long COVID funding"></a> <a href="funding_over_time/grants_share_both.png"><img src="funding_over_time/grants_share_both.png" width="260" alt="Share of the grants budget for health research"></a>

ME/CFS + long COVID funding, netherlands: [`funding_over_time/amounts_nl.png`](funding_over_time/amounts_nl.png)

ME/CFS + long COVID funding, eu: [`funding_over_time/amounts_eu.png`](funding_over_time/amounts_eu.png)

Share of the grants budget for health research, me/cfs: [`funding_over_time/grants_share_mecfs.png`](funding_over_time/grants_share_mecfs.png)

Share of the grants budget for health research, long covid: [`funding_over_time/grants_share_long_covid.png`](funding_over_time/grants_share_long_covid.png)

| File | What it is | Rows |
|---|---|---|
| [`funding_over_time/funding_by_year_2018-2030.csv`](funding_over_time/funding_by_year_2018-2030.csv) | Per year, funder and disease: amount in US$ or € million, € million, € per resident, grants budget for health research and % of it, and whether it is a later year with only committed money. | 72 |
| [`funding_over_time/eu_projects_2026-12-13.csv`](funding_over_time/eu_projects_2026-12-13.csv) | EU projects counted (CORDIS): dates, EU contribution, share for ME/CFS and long COVID, and why. | 16 |

Notes: [`funding_over_time/README.md`](funding_over_time/README.md)

### PAIS burden and ME

An illustrative model of post-acute infection syndromes (PAIS) in the Netherlands. With the default assumptions, ME is about 40% of PAIS patients (90% range 26–61%) but about 65% of the PAIS disease burden (42–83%), because ME is more disabling than most PAIS without ME. A switch shows the same for 24 high-income countries (about 45% and 65%). A second view sketches how Long COVID, ME, dysautonomia and MCAS may overlap. Every input can be changed on the topic page. Note: Long COVID and ME come from Rozendal, 2026. ME/CFS burden model. Post-Lyme and post-sepsis are based on Dutch studies. The other numbers are my guesses based on reading the literature.

Page: https://data.howtosolveadisease.org/pais-burden.html

| File | What it is | Rows |
|---|---|---|
| [`global_burden/pais_draws_2026-11-28.json`](global_burden/pais_draws_2026-11-28.json) | Long COVID and ME from the ME/CFS burden model for the PAIS page: medians and 2,000 linked draws (CCC, 2026, both routes) for the Netherlands and summed over 24 high-income countries. | 7 |

Notes: [`pais/README.md`](pais/README.md)

### Global ME/CFS burden

A model of how many people worldwide have ME/CFS and how much disease burden it causes. With the Canadian Consensus Criteria, *about 45 million people have ME/CFS now* (90% range 27–77 million), about half of them post-COVID. That is 17.5 million Disability-Adjusted Life Years lost per year (9.9–31.7 million). Because there are no reliable estimates measuring how many people develop ME/CFS post-COVID, I used two different routes to estimate this and averaged between them. Their estimate differs 2.4-fold.

Page: https://data.howtosolveadisease.org/global-burden.html

| File | What it is | Rows |
|---|---|---|
| [`global_burden/model_output_2026-11-28.json`](global_burden/model_output_2026-11-28.json) | Model output behind the interactive page: Monte Carlo ranges for people and DALYs by criteria, route, age group, year (now and 2040) and country (24 rich countries), with every step's inputs. | 6 |
| [`global_burden/model_inputs_2026-11-28.json`](global_burden/model_inputs_2026-11-28.json) | Model inputs: age bands (UN WPP 2024) for the world and each country, confirmed cases to mid-December 2021 and vaccination in mid-January 2022 (Our World in Data), and IHME's share infected. | 2 |

Notes: [`global_burden/README.md`](global_burden/README.md)

### ME/CFS papers by country, 1996–2025

Each ME/CFS paper is labelled by the country of its first and last author, or International when those two are in different countries. Traditional Chinese medicine papers (154) and rat or mouse studies (55) are left out: most diagnose by fatigue alone or study animals; 154 of them are from China. The US and the UK wrote 53% of the remaining papers in 1996–2005 and 38% in 2016–2025. The UK fell most; Germany, Spain and Australia grew. International papers rose from 3% to 7%, partly because older records often lack the last author's affiliation.

Page: https://data.howtosolveadisease.org/mecfs-countries.html

| File | What it is | Rows |
|---|---|---|
| [`mecfs_countries/papers_countries_2026-11-28.csv`](mecfs_countries/papers_countries_2026-11-28.csv) | One row per ME/CFS paper (4,885, 1996–2026): PMID, year added to PubMed, label (country, INT or UNK), first and last author country with the source of each (PubMed text or OpenAlex), number of authors, paper type, and left_out (tcm or animal: not on the chart). | 4,885 |

Notes: [`mecfs_countries/README.md`](mecfs_countries/README.md)

### Biomedical or psychosomatic? ME/CFS and long COVID research, 1986–2026

Counting every paper with psychosomatic or rehab keywords and estimating the rest from a random sample, 12% of ME/CFS papers and 6% of long COVID papers are psychosomatic/rehab: a psychosomatic frame, or exercise, activity or rehabilitation as the treatment. The ME/CFS share rose from 4% in 1986–1990 to 18% in 2011–2015 and fell to 10% in 2021–2025; long COVID stays at 3–8% per year. About half of both literatures is biomedical. Registered ME/CFS trials (ClinicalTrials.gov and ISRCTN) fell from 36–46% psychosomatic/rehab before 2010 to 13–21% since; long COVID trials are 18–29% per year, almost all rehabilitation and exercise trials.

Page: https://data.howtosolveadisease.org/framing.html

<a href="framing/lines_mecfs.png"><img src="framing/lines_mecfs.png" width="260" alt="Psychosomatic/rehab share of ME/CFS research"></a>

| File | What it is | Rows |
|---|---|---|
| [`framing/frames_2026-11-29.csv`](framing/frames_2026-11-29.csv) | One row per sampled paper (1,300): PMID, disease, period, title, journal, PubMed publication types, citations (NIH iCite), the final study type, frame and design (treatment papers), and the Haiku and Opus labels with their reasons (opus_check says which check). | 1,300 |
| [`framing/trials_frames_2026-11-29.csv`](framing/trials_frames_2026-11-29.csv) | One row per registered ME/CFS or long COVID trial per disease (796 rows): registry (ClinicalTrials.gov or ISRCTN), start year, design from the registry (randomised or not, arms, masking, phase), frame, a hand `override` where set, and the Haiku and Opus labels with reasons. Two off-topic trials are marked in `excluded`. | 798 |
| [`framing/census_frames_2026-12-02.csv`](framing/census_frames_2026-12-02.csv) | Every paper matching the psychosomatic or rehab keywords (3,146 rows, one per paper per disease): PMID, disease, period, title, frame (activity rule applied), activity_treatment, where the label came from (random sample, Haiku or Opus) and Haiku's reason. | 3,146 |
| [`framing/census_estimates_2026-12-02.csv`](framing/census_estimates_2026-12-02.csv) | Per period and frame: papers, keyword papers, the estimated share with its 95% range, total citations and citation-weighted share. The frame charts are drawn from this table. | 65 |

Notes: [`framing/README.md`](framing/README.md)

### Papers and trials per year, 184 diseases

ClinicalTrials.gov trials and PubMed papers per year, 1996–2025, for the 173 diseases of the burden comparison, plus ME/CFS, long COVID and nine conditions without a GBD burden estimate (such as fibromyalgia, POTS and lupus). Trials are weighted as in the burden comparison: a trial listing several conditions counts a share for each. Research filed under related terms is added as in the burden comparison, using each topic's 2021–2025 share on topic for every year. Search and add diseases to compare. By default ME/CFS is shown with three long-term conditions of similar burden: schizophrenia, epilepsy and osteoarthritis.

Page: https://data.howtosolveadisease.org/sources.html

| File | What it is | Rows |
|---|---|---|
| [`clinicaltrials/counts_2026-11-08.csv`](clinicaltrials/counts_2026-11-08.csv) | Study counts for 24 diseases: all studies, trials, randomised, drug, phase and industry-led. | 24 |
| [`clinicaltrials/trials_per_year_2026-11-08.csv`](clinicaltrials/trials_per_year_2026-11-08.csv) | Interventional trials per start year, 1996–2026, for 24 diseases. | 24 |
| [`expanded/per_year_2026-12-17.csv`](expanded/per_year_2026-12-17.csv) | Papers and trials per year, 1996–2025, for every disease of the burden comparison (173), ME/CFS, long COVID and nine conditions without a GBD estimate: trials weighted (and raw), with the searches of the 2021–2025 counts, plus the research found under related terms (papers_related, trials_related) since 2026-12-18. | 5,520 |
| [`clinicaltrials/nct_ids_2026-11-08.json`](clinicaltrials/nct_ids_2026-11-08.json) | The trial IDs (NCT numbers) selected for each of the 24 diseases. | 24 |
| [`pubmed/pubs_per_year_long_2026-11-08.csv`](pubmed/pubs_per_year_long_2026-11-08.csv) | Papers per year with the disease in the title, 1996–2026, for 24 diseases, plus publication-date and MeSH counts. | 744 |
| [`pubmed/queries_2026-11-08.csv`](pubmed/queries_2026-11-08.csv) | The exact PubMed search string for each disease. | 24 |
| [`gbd/IHME-GBD_2023_DATA-*.csv`](gbd) | GBD 2023 DALYs, both sexes, all ages, level-3 and level-4 causes: global (2 files) and national for 25 countries (2 files, used by burden_countries/; Brazil lacks 85 causes). Cite as in gbd/citation.txt. | 79,953 |

Notes: [`clinicaltrials/README.md`](clinicaltrials/README.md), [`pubmed/README.md`](pubmed/README.md), [`gbd/citation.txt`](gbd/citation.txt)
<!-- catalog:end -->
