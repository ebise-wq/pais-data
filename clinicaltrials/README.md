# ClinicalTrials.gov study counts by condition

Pulled 2026-11-08 from the ClinicalTrials.gov API v2 with `fetch_counts.py`.

Method: query `query.cond` for each disease, then keep only studies where a listed
condition (or, for ME/CFS, long COVID, celiac, POTS, Gulf War illness and Lyme, the title)
matches a disease regex. This drops loose matches such as cancer fatigue tagged with the
MeSH term "Fatigue Syndrome, Chronic", acute COVID studies, and celiac plexus nerve blocks.

Columns: `studies` = all registered studies (any type); `interventional` = trials;
`randomized`; `drug_or_biologic` = interventional with a drug, biological or genetic arm;
`phase2_or_3_drug` / `phase3_drug`; `industry_led` = lead sponsor class INDUSTRY.

Limits: ClinicalTrials.gov only (no EU CTR, ISRCTN, ChiCTR etc.). Regex filtering is
imperfect in both directions. 35 studies are counted under both ME/CFS and long COVID.

`per_year_interactive.html`: the interactive chart on the catalog page ("Papers and drug trials per year,
184 diseases"). Since 2026-12-17 it reads one file, `../expanded/per_year_*.csv` (from `../expanded/fetch_per_year.py`,
all pulled on one date): the 173 diseases of the burden comparison, ME/CFS, long COVID and the nine conditions below,
with the searches and the weighted trial counting of the 2021–2025 charts (a trial whose title names the disease counts
1, otherwise the share of its listed conditions that match; measles has no trials figure). Since 2026-12-18 it also adds
the research filed under related terms, as the burden comparison does (`../expanded/README.md`, "Match check"): each
related topic is counted per year and weighted by its share on topic in the 2021–2025 sample, so earlier years assume
the same share. Hypertensive heart disease, SIDS and pressure ulcers are left out, as there. DALYs come from
`../expanded/burden_interactive_2021-2025.json` (GBD 2023; ME/CFS 17.5M and long COVID 19.8M from
[Rozendal, 2026. ME/CFS burden model.](https://data.howtosolveadisease.org/global-burden.html)). Fibromyalgia, POTS,
Gulf War illness, Sjögren's, lupus, celiac disease, IBS, post-treatment Lyme and cystic fibrosis are not GBD causes, so
they have no DALYs. It shows 1996–2025, since 2026 is a partial year. The chart opens on a linear scale (v3, at the
user's request); log is a button away. Until 2026-12-17 it showed 131 diseases with raw trial counts, from this
folder's 24-disease files (8 Nov) and `../expanded/per_year_2026-11-26.csv` (26 Nov).

Since v163 (2026-12-31) a Per year / Cumulative switch adds up all papers or drug trials since 1996, and the "Add diseases"
list is grouped into common worldwide, mainly low-income regions (the `gh` field of the burden comparison), ME/CFS and Long
COVID, and no burden estimate, with a filter.

Drug trials (v156, 2026-12-25): the chart's trials view shows drug trials instead of all interventional trials (column
`trials_drug`; `fetch_per_year.py --drug`). Drug trial = a DRUG, BIOLOGICAL or GENETIC intervention, as in this folder's
other counts, any phase. Weights and related topics as before, but a related topic counts only its drug trials, weighted
by the on-topic share among the drug trials of its hand-labelled sample (the whole sample's share if it holds fewer than
10; rule set before counting). Trials were pulled again on 2026-12-25; counting all trials in that pull gives 199,454
against 199,442 in the 17 December table. Papers are still from 17 December. The register's labels are the sponsor's own,
so some supplements are filed as drugs. Weighted totals, 2021–2025:

| | All trials | Drug trials |
|---|---|---|
| Osteoarthritis | 1,880 | 566 |
| Long COVID | 568 | 156 |
| Schizophrenia | 506 | 203 |
| Epilepsy | 407 | 144 |
| Fibromyalgia | 269 | 46 |
| Sjögren's | 70 | 54 |
| ME/CFS | 62 | 13 |

`trials_per_year_*.csv` (from `trials_per_year.py`): interventional studies per start year,
1996–2026. Registration only became expected in 2005 (ICMJE) and required for many US trials
from 2007 (FDAAA), so years before about 2005–2008 are badly undercounted. 2026 is a partial year.

## Check of the ME/CFS drug-trial counts (11 Nov 2026)

ME/CFS drug or biologic trials look low (13 starting in 2021–2025), so they were checked:
- A broad full-text search (all fields, interventional, start 2021–2025) found no ME/CFS drug trial
  that the selection missed. The missed drug trials were on other conditions, or were labelled
  "post-viral" or "post-COVID fatigue" rather than ME/CFS.
- The filter does not match the inverted MeSH form "Fatigue Syndrome, Chronic" when the title has no
  ME/CFS term. That drops 43 studies (all years). Almost none are ME/CFS: they use the term for general
  fatigue in cancer, MS, iron deficiency and similar. The only drug trials among them (testosterone in
  cancer survivors, iron therapy) are not ME/CFS, so the filter was left as it is.
- If anything, "drug or biologic" is generous for ME/CFS. The 13 include a PET tracer imaging study,
  a probiotic, vitamin B1, a stellate ganglion block and two herbal products. Supplement and medical-food
  trials (oxaloacetate, melatonin + zinc, hydrogen water) are registered as dietary supplement or
  other, so they are not counted.

`sponsor_all_types.py` → `sponsor_all_types_2026-11-26.csv`: every interventional long COVID and ME/CFS
trial started 2020–2026 (any intervention type), with its lead sponsor and class, re-fetched on 26 Nov 2026
by the NCT IDs in `nct_ids_2026-11-08.json`. Columns: `drug_or_biologic` (1 if a drug, biological or genetic
arm), `intervention_types`, `commercial` (lead sponsor class INDUSTRY, with the same override as
`sponsor_class.py`). Used for the all-trial-types views of the trials chart; see `../analysis/sponsor_README.md`.
