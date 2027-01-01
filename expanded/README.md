# Burden vs research with every named GBD disease

Since 2026-12-17 (user's decision) the interactive charts use the 120 diseases below plus the 56 of
`diseases_more.py`, with weighted trial counts. See "The site's data: 176 diseases" below. Since 2026-12-18 the
counts also include research filed under related terms, and three diseases are left out, so the chart has 173
diseases. See "Match check" below. The rest of this README
describes the 120-disease version and the checks that led to the switch.


This extends `../analysis/` from 13 comparator diseases to 120. The 107 new ones are GBD 2023 causes
(level 3 or 4) with a name a title search can find. Papers and trials use the same method as before.

Four more causes were fetched but are left out (`EXCLUDE` in `analyse.py`): conduct disorder,
tension-type headache, low back pain and neck pain. Their diagnoses are loosely bounded, and research on
them is spread across many labels, so a title search misses most of it. For example, wider searches
raised conduct disorder from 68 to 159–296 papers a year, and tension-type headache from 53 to 121–695.
Including them made ME/CFS look closer to the bottom of the ranking than it is.

## Files

- `diseases.py`: the 111 fetched causes (107 used). Each has its GBD cause name(s), a PubMed title query, a
  ClinicalTrials.gov condition query, and a regex that a listed condition must match.
- `fetch.py`: pulls papers per year (PubMed, title search, by `[edat]`) and interventional trials per
  start year (ClinicalTrials.gov), 2021–2025. Writes `counts_<date>.csv` and `queries_<date>.csv`.
  Raw API pages go to `cache/` (not committed).
- `fetch_per_year.py` → `per_year_<date>.csv`: the same searches for every year 1996–2025 (one row per
  disease and year), for the per-year chart on the catalog page. Since 2026-12-17 (`per_year_2026-12-17.csv`): every
  disease of the 176-disease chart, ME/CFS, long COVID and nine conditions without a GBD estimate, with weighted trials
  (and raw) and the searches of `build_data.py`. Before: the 111 causes of `diseases.py`, raw trials
  (`per_year_2026-11-26.csv`, which matched `counts_2026-11-11.csv` within 4 papers and 62 trials in total). Trials
  before about 2005 are badly undercounted, because registration was not yet expected.
- `clean_papers.py`, `clean_trials.py`: the automatic clean-ups (see below). Both write into
  `cleaned_counts_2021-2025.csv`, each its own columns (`papers_*`, `trials_*`). `clean_trials.py`
  needs the `cache/` pages, so it can only be re-run after `fetch.py`.
- `analyse.py`: joins counts to GBD DALYs, adds the 13 original comparators and ME/CFS from
  `../analysis/plot_data_2021-2025.csv`, fits trends and draws the plots.
- `export_table.py` → `research_vs_burden_2021-2025.csv`: the current numbers of the page as a plain table, one row per
  disease or group, remade on every site build. `*_expected_per_year` is the trend of the common worldwide diseases at
  that burden; `*_shortfall_ratio` = expected ÷ actual, with its 90% range (`_p5`, `_p95`); rank 1 = largest shortfall.
  Trials are all interventional trials, weighted. Burden: GBD 2023 with its 95% range; for the ME/CFS and long COVID
  groups the ME/CFS burden model (2026) with its 90% range. Measles has no trials figure.
- The next two files are the earlier 120-disease analysis. Their shortfalls differ from the page; a few scripts still
  read the disease list from the first.
- `burden_vs_research_expanded_2021-2025.csv`: one row per disease. `*_trend` is the value of the
  120-disease trend at that disease's DALYs. `*_shortfall` = trend ÷ actual; above 1 means fewer
  papers or trials than the trend predicts. `papers_cleaned_per_year` and `trials_weighted_per_year`
  are the cleaned counts. Sorted by paper shortfall.
- `fits_2021-2025.csv`: log-log fits for several subsets, with the ME/CFS shortfall under each. The
  `All, cleaned counts` rows refit the 120-disease trend on the cleaned counts.
- `papers_vs_dalys_expanded.png`, `trials_vs_dalys_expanded.png`: static charts, now replaced on the
  catalog site by the interactive charts below.
- `burden_interactive.html` + `burden_interactive_2021-2025.json`: interactive charts on the catalog site
  (https://data.howtosolveadisease.org/research-vs-burden.html): scatterplots with log/linear switch (Full / 4× / 8× zoom in
  the linear view), category toggles (ME/CFS and long COVID: highlighted, blended, hidden; trend lines shown one at a time, a Papers / Trials switch (one card since v84), a country picker on the papers-vs-burden scatterplot (all countries: global burden; picking a country switches to its national burden, and a switch sets it back to global) (data
  from `../burden_countries/`), the list "Diseases ranked by shortfall" with 90% ranges, the ME/CFS shortfall per
  country, and download buttons (the papers and trials shortfall rankings are one list with a
  Papers / Trials switch). The per-disease counts, burden, groups and "mainly low-income regions"
  flag in the JSON were assembled in an earlier claude.ai session; since 2026-11-28 the shortfalls, ranges, ranks,
  fits and comparator-set table are computed by `shortfalls.py` (see "Two trends" below). The comparator-set table
  ("Does the choice of diseases matter?") was taken off the page in v118 at the user's request; it stays in the JSON (`sens`).
- `shortfalls.py`: rewrites those derived fields of the JSON. `--check` also runs the old method (one trend over
  all 120, no counting noise): ME/CFS papers 10.30× (7.41–14.65) and trials 7.67× (5.04–11.76), against the
  published 10.3× (7.5–14.5) and 7.7× (5.0–11.7); the small differences are random draws.

Run from the repo root: `python3 -I expanded/fetch.py`, then `clean_papers.py` and `clean_trials.py`,
then `python3 -I expanded/analyse.py`, then `python3 -I expanded/shortfalls.py`.

## Check against the old pipeline

The new code reproduces the old MS counts: 16,435 papers 2021–2025 (the same number) and 737 trials
(734 three days earlier).

## Two trends (since 2026-11-28, at the user's request)

The 30 diseases "mainly in low-income regions" (all neglected tropical diseases, malaria, TB, typhoid, measles,
rabies, dengue, yellow fever, meningitis, pertussis, hepatitis B, rheumatic heart disease, neonatal sepsis and
encephalopathy, maternal haemorrhage, sickle cell disease, thalassaemia) mostly sit below a shared trend, partly
because their burden falls where little research is done. The charts now use:

- ME/CFS, long COVID and the 90 common worldwide diseases: against the trend of the 90 common worldwide diseases.
- The 30 mainly low-income diseases: against the trend of all 120.

These defaults are the numbers below. On the page (since v56, at the user's request) the reader picks the trend in the
legend, and every disease, ME/CFS included, is measured against that one trend, so the lists always compare like with
like: against all 120, ME/CFS papers are 10.3× (7.4–14.2) below. `shortfalls.py` writes each row's shortfall and
range against all three trends (`ref`). The lists can also be sorted the other way, furthest above the trend first.

Absolute shortfall (v120, 2026-12-19, user's request): the list can also rank by trend − actual, in papers or trials a
year, instead of trend ÷ actual. `ref` holds its 90% range too ([trend, ratio, p5, p95, g5, g95]), from the same draws as
the ratio's range, so no other number moved. For a country the page works out that range itself, with the method of
`burden_countries/analyse.py` (`absRange()` in the fragment; storing it would add about 100 KB to the page); against
the Python figures the ends differed by 1% (median), 5% or less for 90% of them. The ratio treats small and large diseases
alike; the absolute gap puts diseases with a large burden first more often. Largest gaps, papers, against the common
worldwide trend: neonatal encephalopathy 5,201 a year, iron deficiency 4,010, COPD 3,494, migraine 3,162, hearing loss
3,091; furthest above: breast cancer −11,471, lung cancer −7,434, Alzheimer's & other dementias −7,424. All ME/CFS:
2,832 (8th of 174).

| | Common-worldwide trend: slope, R² | All-120 trend: slope, R² | Own trend of the 30: slope, R² |
|---|---|---|---|
| Papers | 0.43, 0.43 | 0.45, 0.39 | 0.27, 0.23 |
| Trials | 0.47, 0.41 | 0.60, 0.38 | 0.45, 0.42 |

Results (90% ranges add counting noise to burden uncertainty and the bootstrap; seed 2558632273):

| | Papers shortfall | Rank of 121 | Trials shortfall | Rank of 121 |
|---|---|---|---|---|
| All ME/CFS | 13.6× (9.9–18.3) | 1 | 11.4× (7.5–16.7) | 10 |
| Classic ME/CFS | 11.0× (7.4–16.8) | 2 | 12.3× (7.3–21.2) | 10 |
| Long COVID | 2.3× (1.8–3.0) | 32 | 1.2× (0.9–1.5) | 65 |

- Against the common worldwide diseases, ME/CFS falls further below the trend than any of the 120 diseases on papers
  (neonatal encephalopathy, 12.3× against the all-120 trend, is next). On trials the 9 diseases further below are
  all mainly low-income diseases measured against the all-120 trend (lymphatic filariasis 30×, cysticercosis 26×,
  measles 25×, ...); among the common worldwide diseases none falls further below.
- Ranks are as before: the 120 and All ME/CFS among those 121, the other groups among the 120 + itself.
  Since v163 (2026-12-31, user's request) Long COVID is ranked among the diseases too, like All ME/CFS, on the page and in
  `research_vs_burden_2021-2025.csv` (175 rows ranked on papers), so every disease with a smaller shortfall than Long COVID
  moved down one place. No shortfall changed. The two overlapping mixes (classic ME/CFS; long COVID + classic ME/CFS) stay
  under "Other groups". The `rank` fields in `burden_interactive_2021-2025.json` keep the earlier rule; the page doesn't use them.
- The tables below are the earlier analysis with one trend over all 120 (10.3× and 7.7×).

## Check: every named GBD disease (176 diseases, 2026-12-17, user's request)

Are the 120 a fair sample? GBD 2023 has 349 causes in our downloads. This check adds every named disease the 120 left
out, by a rule at the top of `diseases_more.py`: no injuries, carrier states, single symptoms or ways of dying; no
vague causes (leftover "Other ..." groups, bundles such as "Thyroid diseases" or "Fungal skin diseases"); a title
search must find research on the condition and not much else; at least 10,000 DALYs (which drops Ebola, Zika, guinea
worm, Turner and Klinefelter syndromes); parent and child never both. That gives 56 more causes, for 176 in all
(1.90 to 2.13 billion DALYs in 2023). The interactive charts still use the 120.

Files: `diseases_more.py` (rule and searches), `more_diseases.py` (`--fetch`: counts → `more_counts_2026-12-17.csv`;
then the comparison → `more_diseases_2021-2025.csv`), `search_check.py` (→ `search_checks_2026-12-17.csv`). The
comparison reuses the method of `shortfalls.py` exactly (same seed and draws), and reproduces the published
120-disease numbers.

### Search check

Written down before any of its counts or samples (rule 3 in `diseases_more.py`). It ran on the 8 diseases furthest
above and the 8 furthest below the papers trend (176 diseases, first version), on ME/CFS, and on three searches in
question: hypertensive heart disease, tension-type headache and conduct disorder. For each: 25 random titles from the
search (2021–2025), labelled on topic, borderline (counts half) or off topic; a wider search, also fixed in advance; and
25 random titles of those only the wider search finds, if it adds more than half again. A search passes at 80% on topic.
A search that failed got one fix, also written down before counting.

| Disease | On topic | Papers a year: search → wider | Titles only the wider search adds, on topic | Outcome |
|---|---|---|---|---|
| COVID-19 | 56%, after fix 72% | 60,735 → 62,186; after fix 44,725 | – | Fails: left out |
| Pyoderma (impetigo, skin abscess) | 44%, after fix 54% | 87 → 160; after fix 50 → 124 | 44%, after fix 48% | Fails: left out |
| Hypertensive heart disease | 96% | 42 → 153 | 86% | Wider search used (about 89% on topic) |
| Invasive non-typhoidal Salmonella | 94% | 15 → 26 | 62% | Search stands |
| Acute glomerulonephritis | 100% | 34 → 51 | 46% | Search stands |
| Conduct disorder | 96% | 68 → 174 | 48% | Passes: added |
| Tension-type headache | 86% | 53 → 58 | – | Passes: added |
| Premenstrual syndrome | 98% | 123 → 182 (under half again) | – | Search stands |
| Presbyopia, SIDS, neonatal encephalopathy | 100%, 90%, 100% | 74 → 86, 60 → 67, 304 → 370 | – | Search stands |
| Multiple sclerosis, leprosy, breast cancer, fatty liver disease | 98%, 100%, 100%, 100% | under half again | – | Search stands |
| Melanoma, infertility, glaucoma | 86%, 92%, 98% | under half again | – | Search stands |
| ME/CFS | 96% | 217 → 258 | – | Search stands |

- COVID-19: many titles use it as a time or setting ("education in the age of COVID-19", "during the pandemic").
  Leaving out titles that name the pandemic, lockdowns or the COVID era still left 4 off topic and 6 borderline in 25.
- Pyoderma: "folliculitis" and "furuncular" catch many other conditions (eosinophilic and drug-induced folliculitis,
  furuncular myiasis, which is a fly larva in the skin). The wider search adds skin and soft tissue infections as a
  group, which mixes pyoderma with cellulitis and wound infections.
- Conduct disorder and tension-type headache had been left out of the 120 by an earlier session for their searches.
  Their searches pass this check, and the rule does not judge whether a diagnosis is valid, so they are counted here.
  The wider conduct disorder search mostly adds antisocial and disruptive behaviour in general.
- After the changes, the 10 diseases furthest below the papers trend were all checked. Of the 8 furthest above, 7
  were; Brain & CNS cancer moved up when COVID-19 left and was not checked.
- Only paper searches were checked. The trials searches were not: hypertensive heart disease's trials search still
  names only the disease (1 trial a year).

### Trials search check (2026-12-17, user's request)

Same steps and thresholds, written down before counting (`trial_check.py` → `trial_checks_2026-12-17.csv`): the 8
diseases furthest below and the 8 furthest above the trials trend, ME/CFS, tension-type headache and conduct disorder.
The wider search also looks in keywords and titles, and searches all fields with extra terms. Sets of 25 or fewer
trials were labelled in full. The base counts reproduce the published ones (for example MS 147.2 a year against 146.8).

| Disease | Trials a year: search → wider | On topic | Added by the wider search, on topic | By the rule |
|---|---|---|---|---|
| Hypertensive heart disease | 1.0 → 12.2 | 50% (5 trials, all mixed) | 18% | Fails |
| Invasive non-typhoidal Salmonella | 0.4 → 1.2 | 50% (2 trials) | 50% (4) | Fails |
| Lymphatic filariasis | 0.6 → 41.2 | 50% (3, all mixed) | 0% (lymphoedema after cancer) | Fails |
| Measles | 2.6 → 11.4 | 58% (13; most are combined vaccines) | 14% | Fails |
| Melanoma | 135.2 → 146.0 | 48% (basket trials of many cancers, uveal melanoma) | – | Fails |
| Conduct disorder | 7.6 → 13.0 | 54% (mostly mixed behaviour problems, ADHD) | 30% | Fails |
| ME/CFS | 10.4 → 16.2 | 78% (mostly mixed with long COVID or fibromyalgia) | 24% | Fails (just) |
| Non-Hodgkin lymphoma, Crohn's disease | 375 → 416, 70.6 → 122.6 | 80%, 80% | –, 38% | Pass; search stands |
| Infertility | 91.0 → 140.6 | 94% | 84% | Wider search replaces it |
| Breast cancer, prostate cancer, multiple myeloma | under half again | 84%, 90%, 84% | – | Pass |
| Multiple sclerosis, hepatitis A, cysticercosis, food-borne trematodes, tension-type headache | under half again (TTH exactly 1.5×) | 98%, 93%, 100%, 100%, 86% | – | Pass |
| Acute glomerulonephritis | 0 → 0.2 | – | 1 trial, mixed | No trials either way |

- Unlike titles, trials often enrol several conditions at once (basket trials, combined vaccines, "behaviour
  problems"), and borderline counts half, so many searches fall below 80% even when they find the right trials.
- The hypertensive heart disease wider pattern was meant to leave out pulmonary hypertension, but its look-ahead was
  not anchored. Fixed in round 2.

Round 2 (user's choices after round 1, written down before its numbers): every trial counts with a weight (1 if its
title names the disease, else the share of its listed conditions that do; the rule of `clean_trials.py`), the share on
topic is weighted the same way, and the bar for trials is 70%. The bar was set after the round 1 results were seen.
Round 3: the one search fix of step c for melanoma, invasive non-typhoidal Salmonella and conduct disorder.

| Disease | Weighted trials a year | On topic, weighted | Outcome |
|---|---|---|---|
| Multiple sclerosis, breast cancer, prostate cancer, multiple myeloma | 134, 588, 261, 141 | 99%, 90%, 96%, 94% | Pass |
| Non-Hodgkin lymphoma, Crohn's disease, infertility | 319, 56, 78 | 84%, 90%, 96% | Pass; wider searches stand (infertility 1.47×, under half again) |
| Hepatitis A, cysticercosis, food-borne trematodes | 1.3, 0.6, 0.5 | 96%, 100%, 100% | Pass |
| ME/CFS, tension-type headache | 8.7, 7.8 | 82%, 89% | Pass |
| Hypertensive heart disease | 0.4 → 1.2 with the wider search | 50%; wider search 82% | Wider search used |
| Invasive non-typhoidal Salmonella | 0.03 → 0.42 after the fix (leaves out a cancer therapy made from Salmonella) | 100% | Wider search used |
| Conduct disorder | 1.8 after the fix (leaves out the ADHD label "attention deficit and disruptive behavior disorders" and dementia) | 75% | Passes |
| Melanoma | 82.8 after the fix (leaves out uveal, mucosal and "non-melanoma") | 69% | Fails |
| Measles | 2.0 | 60% (combined vaccines) | Fails |
| Lymphatic filariasis | 0.3 | 50% (3 trials, drugs for several worm diseases) | Fails |
| Acute glomerulonephritis | 0 | – | No trials |

- Final scoring (user's choice after rounds 2–3): with weights, a mixed trial already counts only its share, so
  scoring it "borderline" as well penalised it twice. A borderline trial now counts as on topic when its weight is
  below 1; a mixed group listed as one condition ("inflammatory bowel disease", "measles-mumps-rubella") gets weight 1,
  so it still counts half. Searches: the round 3 fixes where made, otherwise round 2's.

| Final | Weighted trials a year | On topic | Used |
|---|---|---|---|
| Hypertensive heart disease | 0.44 → 1.24 | 77%; added 100% | Wider search |
| Invasive non-typhoidal Salmonella | 0.03 → 0.42 (fixed) | 100%; added 100% | Wider search |
| Acute glomerulonephritis | 0 → 0.01 | added: 1 trial, on topic | Wider search (one trial listing it among many) |
| Melanoma (fixed), conduct disorder (fixed) | 82.8, 1.8 | 77%, 96% (wider adds 53%) | Fixed search |
| Lymphatic filariasis, ME/CFS, tension-type headache | 0.33, 8.73, 7.81 | 70%, 86%, 91% | Search stands |
| Crohn's disease, infertility | 56.1, 77.7 | 100%, 100% (wider: 49% added; 1.47×) | Search stands |
| Others | | 89–100% | Search stands |
| Measles | 2.02 | 65% | Fails: left out of the trials comparison (kept for papers) |

### Results

| All ME/CFS | 120 diseases | 176 diseases |
|---|---|---|
| Papers, common worldwide trend | 13.6× (9.9–18.3), rank 1 of 121 | 10.4× (7.3–15.1), rank 8 of 177 |
| Papers, trend of all diseases | 10.3× (7.4–14.2), rank 2 | 7.8× (5.5–11.4), rank 9 |
| Trials, common worldwide trend | 11.4× (7.5–16.7), rank 10 | 9.1× (5.8–14.3), rank 17 |
| Trials, trend of all diseases | 7.7× (4.6–12.3), rank 14 | 6.3× (3.9–10.3), rank 23 |
| Papers trend (common): slope, R² | 0.43, 0.43 (90 diseases) | 0.51, 0.35 (133 diseases) |

- The trend gets steeper and looser with the 56 added, and every shortfall moves with it. Most of the added diseases
  are chronic conditions with high burden and little research.
- Added diseases furthest below the papers trend (each against its default trend): invasive non-typhoidal Salmonella
  (67×), tension-type headache (22×), hypertensive heart disease (19×, with the wider search), conduct disorder (17×),
  presbyopia (17×), sudden infant death syndrome (14×), premenstrual syndrome (13×).
  - Hypertensive heart disease is heart damage caused by high blood pressure, and its research is mostly titled
    "hypertension" with "hypertrophy" or "heart failure". The wider search names the disease's own forms, as the
    ischemic heart disease search names myocardial infarction and angina.
  - SIDS: safe-sleep research is prevention research on a risk factor; for no other disease does research on its risk
    factors count (smoking for lung cancer, blood pressure for stroke). Part of it is also about accidental suffocation
    in bed, which GBD counts as an injury. So it is not counted.
  - Presbyopia is corrected cheaply with reading glasses, so a low research count may reflect low need. The trend
    compares research with burden, not with need.
- Acute glomerulonephritis had no trials at all: it stays out of the trials trend and counts as further below than
  every disease with trials in the trials rank.
- Known overlaps: the non-Hodgkin lymphoma paper search (`lymphoma*`) also counts Hodgkin lymphoma titles; the
  cholangiocarcinoma search includes intrahepatic tumours, which GBD counts as liver cancer; "edentulous" includes
  partial tooth loss. The first 120 diseases were not refetched, so their counts are from 2026-11-11.

## Match check (2026-12-18, user's go-ahead)

Why: some diseases sat far from the trend because the search and GBD's burden did not cover the same thing. The
clearest case was hypertensive heart disease: its search found 153 papers a year, but most research that serves it is
filed as heart failure or hypertension. The user asked for a check of every disease ("Either we fix it with proper
search, or we exclude them"). Rules 6–8 were written and committed before any count was made; they are at the top of
`match_check.py`.

What was done:
- Rule 6, research under other names. For every disease (and ME/CFS and long COVID), the topics where research that
  serves it is published without naming it were listed in advance: other names and defining forms (PTSD and OCD for
  anxiety disorders, which GBD includes), a specific cause (H. pylori for peptic ulcer), main treatments (joint
  replacement for osteoarthritis), and conditions that trials list instead. Risk factors and prevention alone do not
  count, nor topics that serve more than five diseases. Each topic was counted for 2021–2025 without the titles the
  disease's own search already finds (`match_check_2026-12-18.csv`).
- Every topic was sampled: 40 random titles each, and 120 more for the 9 topics whose estimate was still too uncertain
  (160 in all). 6,143 titles were labelled by one reader (`match_samples_2026-12-18.csv`): about this disease (1),
  borderline (½), about several diseases without saying which (1 ÷ the number of diseases it serves), or about
  something else (0). At first (rounds 1 and 2) a topic that could not move the dot outside its own 90% range, even if
  every title counted, was not read. That made the correction one-sided: those diseases could only be counted too low.
  At the user's request the 46 topics left out this way were sampled too (round 3, 1,780 titles, column `round`; the
  47th, for sudden infant death syndrome, was not needed after rule 7).
- Option C (user's choice): every sampled topic adds its count × its average label, minus the titles two topics share
  (`match_corrections_2026-12-18.json`; `extra()` in `match_check.py`). This changed 135 counts, of 99 diseases and the
  ME/CFS and long COVID rows. For the ME/CFS and long COVID rows: a topic sampled for all ME/CFS counts in full there;
  for classic ME/CFS and for long COVID + classic ME/CFS its titles that name COVID-19 count 0. A long COVID topic
  counts for long COVID and for long COVID + classic ME/CFS. `build_data.py --correct` applies it (`n` = own search `n0` + estimated extra `x`); the
  pop-up shows the extra. The 90% ranges now include the sampling error: each of the 2,000 draws in `shortfalls.py`
  resamples the labels and the topic counts.
- Rule 7, burden not measured the same way. Left out: hypertensive heart disease, sudden infant death syndrome and
  pressure ulcers. Their share of burden differs up to 24-fold among the 22 high-income countries with national data,
  with no known reason, and published studies trace this to how deaths are coded.
- Rule 8, "A fix exists": 19 diseases with a cheap, proven fix that are now rare in high-income countries (DALY rate
  below a tenth of the world rate). They stay on the chart and in the trends; the pop-up names the fix.
- `match_decisions_2026-12-18.csv` keeps what the strict rules said for each disease before option C, and
  `match_extras_2026-12-18.csv` the estimated extras.

Effect on the trend: the corrections make the diseases sit closer to the trend. Common worldwide diseases: papers
R² 0.35 → 0.45, trials 0.34 → 0.43; the typical distance from the trend (a factor) fell from 3.0 to 2.5 for papers and
from 3.8 to 3.3 for trials. Slopes: papers 0.51 → 0.53, trials 0.60 → 0.66. (After rounds 1 and 2 alone, papers R² was
0.46; round 3 added papers to diseases near or above the trend as well as below it, which lowered it slightly.)

Largest changes (shortfall, papers): rheumatic heart disease 7.6× → 1.5×, anxiety disorders 4.6× → 1.2×, laryngeal
cancer 3.4× → 1.1×, tension-type headache 21.9× → 7.5×, conduct disorder 17.4× → 7.1×, invasive non-typhoidal
Salmonella 66.7× → 28.0×. Trials: laryngeal cancer 6.7× → 0.63×, ascariasis 28× → 8.4×. Above the trend, Crohn's
disease moved further up (0.29× → 0.15×): half of the papers on inflammatory bowel disease that name neither type count
for it, and half for ulcerative colitis.

Round 3 (the 46 topics first left unread) added up to 1.4 times a disease's papers. Largest: neonatal encephalopathy
304 → 436 a year (cooling, resuscitation and seizures of newborns; 13.3× → 9.6×), chlamydia 198 → 278 (papers that
name chlamydia without the species; 1.3× → 0.97×), lymphatic filariasis 101 → 136 (5.9× → 4.5×), contact dermatitis
279 → 371 (hand eczema, patch tests; 4.6× → 3.6×), hookworm 99 → 132 (3.2× → 2.5×),
preterm birth complications 3,148 → 3,981 (2.0× → 1.6×). Trials: non-rheumatic valvular heart disease 72 → 85 a year,
long COVID 102 → 114, ischaemic heart disease 258 → 279. All ME/CFS papers: 37 a year under "chronic fatigue",
"post-exertional malaise" and similar words without ME/CFS in the title; of 40 sampled, 23 were about fatigue in other
diseases, 15 borderline and 2 about ME/CFS, so they add 8.8 a year (13.7× → 13.6×). Because the trend moved a little, diseases without a round 3 topic moved by about
3% (shortfalls up). Before round 3, a bound gave 13.7×, 12.8× or 12.1× for all ME/CFS if none, half or all of its
unread topics counted; the labels put it near "none".

Other parts that follow the corrections: papers by country (`../burden_countries/`, each topic counted per country,
point estimates only; the shared titles are scaled by the country's share), the per-year chart (topics counted per
year and weighted by their 2021–2025 share on topic), NIH and Horizon Europe funding (the 3 diseases left out), the
sex analysis, ICTRP and the commercial-sponsor comparison (own searches only).

Furthest from the trend in both directions (173 diseases, each against its default trend; own search, extra from
related terms, trend value, shortfall with 90% range, rank):

| Papers | Own search / yr | Extra / yr | Trend | Shortfall | Rank |
|---|---|---|---|---|---|
| Invasive non-typhoidal Salmonella | 14.8 | 30.5 | 1,270 | 28.0× (20.8–38.8) | 1 |
| Presbyopia | 74.4 | 7.1 | 1,669 | 20.5× (14.1–29.7) | 2 |
| Premenstrual syndrome | 123 | 0 | 2,045 | 16.6× (12.9–21.2) | 3 |
| Neonatal encephalopathy | 304 | 132 | 4,190 | 9.6× (7.2–12.3) | 5 |
| Iodine deficiency | 85.6 | 0 | 762 | 8.9× (6.4–12.3) | 6 |
| Tension-type headache | 52.8 | 149 | 1,503 | 7.5× (5.9–9.5) | 7 |
| Vitamin A deficiency | 70.0 | 0 | 516 | 7.4× (5.7–9.8) | 8 |
| Scabies | 127 | 0 | 921 | 7.3× (5.5–9.5) | 9 |
| Fatty liver disease (NAFLD/MASLD) | 4,382 | 353 | 1,087 | 0.23× (0.19–0.28) | 170 |
| Infertility | 2,417 | 537 | 645 | 0.22× (0.14–0.35) | 171 |
| Multiple sclerosis | 3,287 | 0 | 686 | 0.21× (0.17–0.26) | 172 |
| Leprosy | 314 | 0 | 59.3 | 0.19× (0.12–0.31) | 173 |
| Crohn's disease | 1,355 | 1,368 | 413 | 0.15× (0.12–0.20) | 174 |
| Classic ME/CFS | 187 | 6.0 | 1,972 | 10.2× (6.3–16.5) | 4 |
| All ME/CFS | 217 | 8.8 | 3,058 | 13.6× (9.5–19.2) | 4 |
| Long COVID | 1,349 | 494 | 3,266 | 1.8× (1.3–2.4) | 62 |
| Long COVID + classic ME/CFS | 1,536 | 500 | 3,954 | 1.9× (1.4–2.7) | 58 |

| Trials | Own search / yr | Extra / yr | Trend | Shortfall | Rank |
|---|---|---|---|---|---|
| Acute glomerulonephritis | 0.01 | 0 | 7.1 | 711× (18.9–10,985) | 1 |
| Invasive non-typhoidal Salmonella | 0.42 | 0.40 | 31.1 | 37.9× (16.8–101) | 2 |
| Lymphatic filariasis | 0.33 | 0 | 11.9 | 36.0× (11.5–149) | 3 |
| Hepatitis A | 1.3 | 0 | 25.9 | 19.9× (10.1–42.6) | 4 |
| Food-borne trematodiases | 0.47 | 0 | 9.2 | 19.5× (7.2–63.0) | 5 |
| Cysticercosis | 0.60 | 0 | 10.1 | 16.8× (6.9–48.9) | 6 |
| Neonatal encephalopathy | 8.9 | 0.90 | 151 | 15.3× (10.2–21.6) | 7 |
| Rheumatic heart disease | 4.1 | 0 | 58.9 | 14.4× (9.0–22.6) | 8 |
| Infertility | 77.7 | 0 | 14.4 | 0.18× (0.10–0.34) | 169 |
| Macular degeneration | 52.7 | 0 | 9.6 | 0.18× (0.12–0.28) | 170 |
| Glaucoma | 67.8 | 0 | 11.6 | 0.17× (0.12–0.26) | 171 |
| Crohn's disease | 56.1 | 0 | 8.3 | 0.15× (0.10–0.23) | 172 |
| Multiple sclerosis | 134 | 0 | 15.5 | 0.12× (0.09–0.16) | 173 |
| Classic ME/CFS | 5.7 | 1.0 | 56.7 | 8.4× (4.3–16.5) | 19 |
| All ME/CFS | 8.7 | 3.6 | 97.2 | 7.9× (4.8–12.6) | 20 |
| Long COVID | 102 | 11.3 | 105 | 0.93× (0.64–1.3) | 99 |
| Long COVID + classic ME/CFS | 108 | 12.3 | 133 | 1.1× (0.75–1.6) | 89 |

- Ranks are among the 173 diseases plus the row (172 + 1 for trials, without measles). In these tables, vitamin A
  deficiency, hepatitis A and leprosy carry the "A fix exists" tag.
- Acute glomerulonephritis still has one trial in five years that lists it among other conditions, so its trials
  shortfall stays huge and very uncertain.

## Diseases with a fix (v121, 2026-12-19, user's request)

Both shortfall lists on that page can show the ratio (predicted ÷ actual) or the absolute gap (actual − predicted, a year),
in either order (v149).

`fix_adjust.py` writes `fix_adjusted_2021-2025.json`, shown on its own page (`fix_page.html`, section `fix-exists`:
`fix_card.html` and `fix_scatter.html`). For the 28 diseases with a cheap, proven fix listed in `match_check.FIX` (rule 8,
test 1; tagged or not), the rate ratio is the DALY rate of the 22 high-income countries pooled ÷ the world rate (GBD
2023, all ages; `match_check.rule8(None)`). Below 0.90 (cut chosen by the user) the burden becomes world DALYs × ratio,
and the shortfall is measured against the common worldwide trend, not refitted. 0.90 or more: not adjusted (only
hepatitis C, 1.06). The adjusted 90% range (v122) comes from `shortfalls.py`: in the same 4,000 draws, the trend at the
drawn burden × ratio (row field `fx`, against each of the three trends; `fxr` = the ratio). No earlier number moved
(checked: the JSON is identical without the new keys). It does not include uncertainty in the ratio itself. Rank after
adjustment on the card: with only that disease adjusted.

Since v144 (user's request) everything about fixes is on the fix page: a measles example, a scatterplot with the fix
diseases highlighted (`fix_scatter.html`; "If the fix reached everyone" slides them to their adjusted burden), the list
and the tables. The research vs burden page only points to it with a sentence and a picture card. The "As it is / Adjust
for fixes" switch, the "A fix exists" legend button and tag, and the fix line in pop-ups are gone from that page. The
fix page shows each rich-country rate as a percentage of the world rate, not as a ratio.

The other 145 diseases and ME/CFS are ranked on the same page with the 28 left out of the list (`fix_rest.html`, v147), against the
same trend line. Fitting the common worldwide trend without the 8 of the 28 in it (130 → 122 diseases) raises the other
diseases' shortfalls by 6–8% for papers and 5–14% for trials, so the 28 stay in the trend and in the scatterplot.

The fix page also lists the 10 diseases that failed test 1 (`match_check.NOT_FIX`, the reasons written down with rule 8;
v124, user's request after asking about malaria), with the same rate ratio and their shortfall as it is, not adjusted
(`considered` in the JSON). Malaria (ratio about 0), lymphatic filariasis and trichuriasis would pass test 2 easily;
tuberculosis, HIV and gonorrhoea are above their papers trend already.

Trial search check (v125, 2026-12-19, user's request after lymphatic filariasis showed 36× below its trials trend): the
condition filters missed ClinicalTrials.gov's plural condition names ("Lymphatic Filariases", "Cholelithiases",
"Pulmonary Fibroses, Idiopathic"). A scan of every disease's filter found only these three; their filters now accept
both forms (`diseases.py`). Trials a year: lymphatic filariasis 0.33 → 0.47 (shortfall 36× → 25×), gallstones 20.45 →
21.3, interstitial lung disease 56.68 → 56.88. Re-run with PULL_DATE=2026-12-17 (build_data.py, fetch_per_year.py; all
from the cache), then shortfalls.py, fix_adjust.py, sex and ICTRP. Both trial lists were read in full against wider
ClinicalTrials.gov searches: lymphatic filariasis has very few trials on ClinicalTrials.gov (perhaps because studies of
mass drug administration are registered elsewhere or run as programmes rather than trials; not checked); rheumatic heart disease's 26 are all on topic, and the
nearby trials not counted (mitral stenosis of any cause, group A strep vaccines and throat infections) are other topics
under rule 6, which was applied to papers only for this disease.

Papers: 27 adjusted, 25 below the trend today, 8 after (presbyopia 20× → 9.0×, iodine deficiency 12× → 5.6×, scabies 9.7× → 3.9×, iron deficiency 6.7× → 3.3×, neonatal jaundice 6.4× → 1.4×, hepatitis A 5.0× → 1.4×, trichomoniasis 3.4× → 2.8×, malnutrition 2.4× → 1.4×). Trials: 26 adjusted (measles has no trial
figure), 24 below today, 7 after (iodine deficiency 22× → 8.9×, hepatitis A 20× → 4.2×, scabies 10× → 3.3×, trichomoniasis 8.5× → 6.7×, iron deficiency 5.4× → 2.3×, malnutrition 2.2× → 1.1×, chlamydia 1.9× → 1.5×).
Every disease is measured against the common worldwide trend, as on the research vs burden page (v144; before that the
mainly low-income diseases were measured against the trend of all diseases here, so the two pages gave different
numbers for them, and trials still short were 6).
Yellow fever, schistosomiasis and onchocerciasis have no recorded burden in the 22 countries (adjusted shortfall 0).

Caveats: all-ages rates (the files in `gbd/` have no age-standardised rates; to do: download them), so ratios are too
high for diseases of old age and too low for diseases of children; not every rich-poor difference comes from the fix;
the trend is not refitted.

## The site's data: 176 diseases (2026-12-17)

(Before the match check of 2026-12-18; the numbers below are of that version.)

`build_data.py` writes the input rows of `burden_interactive_2021-2025.json` (and `counts_all_2026-12-17.csv`); then
`shortfalls.py` adds the trends, shortfalls, ranges and ranks. Run from the repo root:
`python3 -I expanded/build_data.py`, then `python3 -I expanded/shortfalls.py`, then
`python3 -I burden_countries/fetch.py` (and `--eu`) and `python3 -I burden_countries/analyse.py`, then rebuild.

- Diseases: the 13 original comparators, the 107 of `diseases.py` and the 56 of `diseases_more.py` (176), plus the
  four ME/CFS and long COVID groups. Row order: the earlier 124 rows keep their place, the 56 follow.
- Every count was pulled on 2026-12-17 (the first 120 diseases were refetched). Papers: PubMed title searches,
  raw, as before; the 120's counts are within 3% of the 2026-11-11 pull.
- Trials: weighted for every disease (title names the disease → 1, else the share of listed conditions that match),
  with the searches the trials check chose: wider searches for hypertensive heart disease, invasive non-typhoidal
  Salmonella and acute glomerulonephritis, round 3 fixes for melanoma, invasive non-typhoidal Salmonella and conduct
  disorder. Measles has no trials figure (`n` null; it failed the check) and is left out of the trials trend, ranks and
  lists; it stays in the papers-vs-burden scatterplots.
- Groups: classic ME/CFS papers = ME/CFS minus papers that also name long COVID (8, 29, 31, 40, 42 a year,
  2021–2025, as before); classic ME/CFS trials = ME/CFS trials not also found by the long COVID search; long COVID +
  classic ME/CFS trials count 1 if the title names either, else the share of conditions matching either.
- Burden: GBD 2023 as before (reproduces the old JSON exactly); groups from Rozendal, 2026. ME/CFS burden model (CCC,
  2026), unchanged.
- The fragment no longer writes "120"/"121": counts come from the data. The world view's y axis now reaches the
  lowest counts (invasive non-typhoidal Salmonella, 14.8 papers a year; acute glomerulonephritis, 0.01 trials a year).

Trends (common worldwide, 133 diseases): papers slope 0.51, R² 0.35; trials slope 0.60, R² 0.34. All 176: papers
0.49, R² 0.33; trials 0.66, R² 0.36. Furthest from the trend in both directions, each against its default trend
(low-income diseases against all 176); per year, trend value, shortfall (90% range), rank:

| Papers | Per year | Trend | Shortfall | Rank |
|---|---|---|---|---|
| Invasive non-typhoidal Salmonella | 14.8 | 988 | 66.7× (51.1–87.7) | 1 |
| Tension-type headache | 52.8 | 1,160 | 21.9× (17.2–28) | 2 |
| Hypertensive heart disease | 153.2 | 2,890 | 18.9× (14.4–24.2) | 3 |
| Conduct disorder | 67.6 | 1,180 | 17.4× (13.2–22.8) | 4 |
| Presbyopia | 74.4 | 1,280 | 17.2× (11.8–24.9) | 5 |
| Sudden infant death syndrome | 60 | 810 | 13.5× (10.4–17.7) | 6 |
| Premenstrual syndrome | 123.2 | 1,550 | 12.6× (9.6–16.1) | 7 |
| Neonatal encephalopathy | 304.2 | 2,990 | 9.8× (7.2–12.9) | 9 |
| Melanoma | 3,601 | 721 | 0.20× (0.17–0.24) | 173 |
| Fatty liver disease | 4,382 | 850 | 0.19× (0.16–0.24) | 174 |
| Leprosy | 313.6 | 57.5 | 0.18× (0.12–0.30) | 175 |
| Breast cancer | 15,141 | 2,690 | 0.18× (0.14–0.22) | 176 |
| Multiple sclerosis | 3,287 | 550 | 0.17× (0.14–0.21) | 177 |
| Classic ME/CFS | 186.8 | 1,490 | 8.0× (5.0–12.8) | 10 |
| All ME/CFS | 216.8 | 2,260 | 10.4× (7.3–15.0) | 8 |
| Long COVID | 1,348.8 | 2,410 | 1.8× (1.3–2.4) | 62 |
| Long COVID + classic ME/CFS | 1,535.6 | 2,890 | 1.9× (1.4–2.6) | 61 |

| Trials | Per year | Trend | Shortfall | Rank |
|---|---|---|---|---|
| Acute glomerulonephritis | 0.01 | 6.9 | 694× (17–10,300) | 1 |
| Hypertensive heart disease | 1.24 | 103 | 83× (42–167) | 2 |
| Invasive non-typhoidal Salmonella | 0.42 | 26.5 | 63× (23–228) | 3 |
| Lymphatic filariasis | 0.33 | 10.7 | 33× (10–139) | 4 |
| Ascariasis | 0.25 | 7.1 | 28× (8–145) | 5 |
| Conduct disorder | 1.8 | 35.3 | 20× (11–37) | 6 |
| Food-borne trematodiases | 0.47 | 8.4 | 18× (6.5–63) | 7 |
| Hepatitis A | 1.3 | 22.8 | 18× (9.4–37) | 8 |
| Breast cancer | 588.2 | 94.7 | 0.16× (0.12–0.20) | 172 |
| Glaucoma | 67.8 | 10.9 | 0.16× (0.11–0.24) | 173 |
| Non-Hodgkin lymphoma | 318.6 | 49.2 | 0.15× (0.13–0.19) | 174 |
| Crohn's disease | 56.1 | 8.0 | 0.14× (0.10–0.22) | 175 |
| Multiple sclerosis | 133.7 | 14.2 | 0.11× (0.08–0.15) | 176 |
| Classic ME/CFS | 5.71 | 46.9 | 8.2× (4.4–15.6) | 21 |
| All ME/CFS | 8.73 | 77.1 | 8.8× (5.4–14.2) | 18 |
| Long COVID | 102.3 | 83.0 | 0.81× (0.56–1.16) | 102 |
| Long COVID + classic ME/CFS | 108.3 | 103 | 0.95× (0.64–1.36) | 98 |

- Acute glomerulonephritis has one trial in five years that lists it among other conditions (weight about 0.05), so
  its trials shortfall is huge and very uncertain. Ranks among 176 diseases + the row (175 + 1 for trials).
- Weighting moved four diseases the check had not read into the 10 furthest from the trend: ascariasis and neonatal
  sepsis (below), glaucoma and macular degeneration (above). They were checked afterwards (round 4 of
  `trial_check.py`, user's request; wider searches written before their numbers, final scoring from the start). All
  four base searches pass, so nothing changes:

  | Disease | Base, weighted/yr | Base on topic | Wider, weighted/yr | Added on topic | Outcome |
  |---|---|---|---|---|---|
  | Ascariasis | 0.25 | 100% (4 trials, all mixed soil-transmitted worm trials) | 2.02 | 64% | Base stands |
  | Neonatal sepsis | 3.74 | 95% | 7.26 | 54% | Base stands |
  | Glaucoma | 67.83 | 98% | 76.2 (less than half again) | not sampled | Base stands |
  | Macular degeneration | 52.67 | 95% | 53.94 (less than half again) | not sampled | Base stands |
- Comparator-set table (`sens` in the JSON): All ME/CFS papers 10.4× against common worldwide (133), 7.8× against all
  176, 7.8× non-communicable only (86), 10.6× non-communicable + cancer (117), 20.3× original 13; trials 8.8×, 6.3×,
  7.4×, 9.7×, 13.5×.

## Results (pulled 2026-11-11, 120 diseases)

| Set | n | Papers slope | Papers R² | ME/CFS papers shortfall | Trials slope | Trials R² | ME/CFS trials shortfall |
|---|---|---|---|---|---|---|---|
| Original 13 | 13 | 0.34 | 0.50 | 20.3× (12.4–29.8) | 0.23 | 0.30 | 13.4× (8.9–18.9) |
| All | 120 | 0.45 | 0.39 | 10.3× (7.5–14.5) | 0.60 | 0.38 | 7.7× (5.0–11.7) |
| All except cancers | 100 | 0.41 | 0.38 | 8.1× (5.9–11.2) | 0.55 | 0.37 | 5.6× (3.7–8.5) |
| Non-cancer chronic (NCD) | 61 | 0.34 | 0.31 | 10.6× (7.8–14.3) | 0.38 | 0.33 | 9.3× (6.8–12.7) |

Ranges: 90% interval from ME/CFS burden uncertainty (CCC, model v11.2) and trend uncertainty
(4,000 bootstrap resamples).

- The 13 original diseases sit above the broader trend. Most are well-funded chronic diseases (MS,
  Parkinson's, Crohn's, HIV). So the old 20× and 13× were measured against a high bar. Against all
  120 diseases ME/CFS is about 10× below on papers and 7.7× below on trials.
- The scatter is much wider: residual SD 0.45 log10 for papers (a factor of about 3), against 0.21 for the
  13. One trend line is a rough summary.
- Rank is a steadier measure than the multiple. On papers, ME/CFS falls further below the trend than
  119 of the 120 diseases. Only neonatal encephalopathy (birth asphyxia) falls further. Among the 61
  non-cancer chronic diseases, none falls further. On trials, 13 of 120 fall further below, mostly
  tropical, childhood and newborn infections.

### Diseases far below the trend

Papers: neonatal encephalopathy (12×), rheumatic heart disease (10×), neonatal sepsis (9×),
ascariasis, scabies, lymphatic filariasis, onchocerciasis, typhoid, pertussis (7–9×).

Trials: lymphatic filariasis (30×), cysticercosis (26×), measles (25×), food-borne trematodes (24×),
neonatal sepsis (18×), ascariasis, rheumatic heart disease, typhoid, neonatal encephalopathy (13–15×).

**Malaria is not far below.** For papers it sits close to the trend (51.6M DALYs, 2,766 papers a year,
trend 3,652, 1.3×, rank 44 of 120). For trials it is 3.3× below (45 a year against 150; rank 25).
TB is above the trend for papers (0.6×) and 2.5× below for trials. The big-name infections
(HIV, TB, malaria) get far more attention than the smaller neglected tropical diseases, newborn
conditions and childhood vaccine-preventable infections.

Far above the trend: breast cancer, melanoma, liver and brain cancer, fatty liver disease, MS,
Crohn's, glaucoma and lymphomas.

## Caveats

- **ClinicalTrials.gov only.** Trials in LMICs are often registered only in PACTR, CTRI, ISRCTN or
  ChiCTR. So trial counts for tropical, newborn and maternal conditions are likely too low, and their
  trial shortfalls too high.
- **Title searches are not equally sensitive.** Depression uses `depression OR depressive` (broad).
  Anxiety uses named anxiety disorders only (narrow), which probably explains part of its 4.2× paper
  shortfall. It is kept because the diagnosis is well defined; the search could be widened. Type 2 diabetes misses papers that say only "diabetes". Lower respiratory infections
  leave out influenza and COVID-19 pneumonia. Non-Hodgkin lymphoma uses `lymphoma*`, so it includes
  Hodgkin papers (about 10%). African trypanosomiasis includes *T. brucei* lab biology. Queries are
  in `queries_2026-11-11.csv`, and spot checks of sampled titles looked on-topic.
- **Choice of causes shapes the trend.** Left out: the four vague causes above, injuries, "other …" residual causes, risk factors,
  COVID-19 (its 2021–2025 research volume reflects the pandemic), and causes with tiny burden (Ebola,
  Zika, guinea worm). Parent and child causes are never both used.
- Hepatitis B and C each sum chronic and acute GBD causes. Liver cancer due to hepatitis is not
  included. Summed uncertainty bounds are approximate.
- Comparator DALYs are global GBD 2023. Most research is funded in high-income countries, so diseases
  that mostly affect poor countries will sit low for reasons that have nothing to do with ME/CFS.
- ME/CFS burden (2026, CCC) is from [Rozendal, 2026. ME/CFS burden model.](https://data.howtosolveadisease.org/global-burden.html), not GBD. ME/CFS papers and trials are the
  "All ME/CFS" counts from `../analysis/`.

## Automatic clean-up (sensitivity check)

Two automatic clean-ups, then the trend refitted on the cleaned counts (`analyse.py`, rows
`All, cleaned counts` in `fits_2021-2025.csv`).

**Trials** (`clean_trials.py` → `trials_*` columns of `cleaned_counts_2021-2025.csv`). Rules were tested on 171
hand-labelled trials (51 ME/CFS, 60 MS, 60 RA; see `ictrp/`). Raw counts overstate trials that are
mainly in the disease by 1.42× (ME/CFS), 1.20× (MS) and 1.62× (RA).
- "Title names the disease" matched the hand labels best for these three, but dropped many genuine
  surgical, device and vaccine trials elsewhere (hearing aids, kidney-stone surgery, cholecystectomy,
  meningococcal vaccines), so it is not used.
- Used: weighted count. Title names the disease = 1; otherwise the share of listed conditions that
  match. Overstatement falls to 1.18× / 1.06× / 1.33×, keeping 89–99% of genuine trials.
- The share kept does not depend on disease size (correlation with log trial count 0.13; median 0.90
  for diseases with under 5 trials a year, 0.86 for over 80). ME/CFS keeps 0.84.

**Papers** (`clean_papers.py` → `papers_*` columns of `cleaned_counts_2021-2025.csv`).
- Veterinary filter for all diseases (livestock and pet animal words in the title; lab mice and rats
  kept). Largest effects: rabies 0.79, food-borne trematodes 0.81, diarrhoeal diseases 0.85,
  hookworm, cysticercosis, ascariasis 0.88–0.89. Median 0.997; ME/CFS 1.00. Smaller diseases lose a
  bit more (correlation with log size 0.30).
- Abbreviation checks (15 sampled abbreviation-only titles each): ALS picks up "et al's" (fixed,
  −2.4%); TB terbium and AMD "acid mine drainage" (~2% each, fixed); SLE, COPD, hepatitis C clean.

**Result**

| | Main | Cleaned |
|---|---|---|
| Papers: ME/CFS below trend | 10.3× (7.5–14.5), 1 disease lower | 10.2× (7.4–14.2), 1 lower |
| Trials: ME/CFS below trend | 7.7× (5.0–11.7), 13 lower | 7.5× (4.9–11.6), 11 lower |

The clean-ups shift individual small diseases a little but leave the ME/CFS result unchanged.
