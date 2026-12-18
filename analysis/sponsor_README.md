# Drug trials by sponsor type (commercial vs other)

Scripts: `clinicaltrials/sponsor_class.py` (fetch, one row per trial) → `analysis/sponsor_summary.py`
(tables) → `analysis/sponsor_charts.py` (charts). From the ClinicalTrials.gov API v2: the per-year charts from the
pull of 25 Nov 2026 (`sponsor_class.py --first-120`), the comparison chart from the pull of 18 Dec 2026 (default
mode; see below). Run: `python3 -I analysis/sponsor_summary.py clinicaltrials/sponsor_trials_2026-12-18.csv
clinicaltrials/sponsor_trials_2026-11-25.csv`, then `python3 -I analysis/sponsor_charts.py`.

- **Commercial** = lead sponsor class `INDUSTRY`. **Other** = every other class (universities, hospitals,
  charities, NIH and other government, networks, individuals).
- **Trials**: interventional with a drug, biological or genetic arm, start year 2020–2026.
  Long COVID, ME/CFS, schizophrenia and epilepsy use the NCT IDs in `nct_ids_2026-11-08.json` (same as the
  drug-trial chart). The other 22 comparators use the queries in `expanded/diseases.py`.
- **Comparators** (25 Nov pull): the 24 causes in `expanded/burden_vs_research_expanded_2021-2025.csv` with 10–30M
  DALYs (GBD 2023); since 18 Dec, 25 of the 173 (below). Long COVID (19.8M) and all ME/CFS (17.5M) are in the same range ([Rozendal, 2026. ME/CFS burden model.](https://data.howtosolveadisease.org/global-burden.html), v11.2).
- `large_pharma_led`: commercial trials whose lead sponsor matches one of the ~20 largest drug companies
  (name regex in `sponsor_summary.py`; approximate).

Files: `clinicaltrials/sponsor_trials_2026-11-25.csv`, `clinicaltrials/sponsor_trials_2026-12-18.csv`, `clinicaltrials/sponsor_all_types_2026-11-26.csv`,
`sponsor_by_disease_2021-2025.csv`, `sponsor_by_year_2020-2026.csv`, the four per-year charts and
`sponsor_comparison.png`.

The four per-year charts share one layout, so the catalog page switches between them with two switches:
drug trials or all trial types, and commercial sponsors shown or not.

| | All sponsors | Commercial sponsor shown |
|---|---|---|
| Drug or biologic trials | `drug_trials_per_year.png` | `sponsor_per_year.png` |
| All interventional trials | `all_trials_per_year.png` | `all_trials_sponsor_per_year.png` |

The drug views use `sponsor_by_year_2020-2026.csv`. Both all-types views use
`clinicaltrials/sponsor_all_types_2026-11-26.csv` (from `clinicaltrials/sponsor_all_types.py`, pulled
26 Nov 2026: the same NCT IDs, re-fetched with their lead sponsor). Its drug trials match the 25 Nov pull
exactly; its yearly totals of all types match `clinicaltrials/trials_per_year_2026-11-08.csv` to within one
trial a year (a few start dates were changed in the registry since).

Every chart is also saved on solid green in `analysis/solid/`, for pasting on white backgrounds.

## Comparison with similar-burden diseases (since 2026-12-18, 173 diseases)

The comparison chart (`sponsor_comparison.png`) now uses the trials of the 173-disease page, for every row alike
(`sponsor_class.py`, default mode → `clinicaltrials/sponsor_trials_2026-12-18.csv`):
- Comparators: the 173 diseases with 10–30M DALYs (GBD 2023), except measles, whose trial search failed the check: 25
  diseases. Added since the 120: tooth loss (edentulism) and protein-energy malnutrition. Hypertensive heart disease
  was a comparator until the match check of 2026-12-18 left it out of the site (its GBD burden is coded far more widely
  than anywhere else; see `expanded/README.md`).
- Only trials found by each disease's own search count here. Trials that the 173-disease page adds from related terms
  (estimated from a labelled sample, so not a list of trials) are not in this comparison.
- Trials: the ones that page counts (checked searches, interventional, started 2021–2025, pulled 17 Dec 2026), with the
  same weights: 1 if the brief title names the disease, else the share of its listed conditions that match. Their lead
  sponsor and interventions were fetched again on 18 Dec 2026; all were found. Drug or biologic as before.
- All ME/CFS and long COVID (incl. post-COVID ME) use that page's searches too, not the NCT ids of 8 Nov.
- Shares and per-year figures are weighted sums; `sponsor_by_disease_2021-2025.csv` also gives the unweighted counts.

| | Drug trials (weighted) | Commercial | Share | Large pharma | Commercial / yr | Other / yr |
|---|---|---|---|---|---|---|
| Long COVID | 136.0 | 31.4 | 23% | 0 | 6.3 | 20.9 |
| ME/CFS | 10.4 | 1.0 | 10% | 0 | 0.2 | 1.9 |
| 25 comparators, median | | | 27% | | 13.1 | 17.3 |
| 17 non-cancer comparators, median | | | 33% | | 3.8 | 11.9 |

(With hypertensive heart disease, until 2026-12-18: 26 comparators, median 25%; 18 non-cancer, 28%.)

What changed against the 25 Nov version (24 comparators, median 35%):
- The trials are almost the same: for the 23 diseases in both versions the unweighted drug trial counts differ by at
  most 2 per disease, and their unweighted median share is 35%, as before.
- Weighting lowers the cancers most: breast 34% → 28%, colorectal 31% → 22%, stomach 35% → 23%, pancreatic 40% → 27%,
  cervical 42% → 30%, oesophageal 35% → 19%. Company-run cancer trials often enrol many cancers at once, so each cancer
  gets only part of them; hospital-run trials more often name one cancer in their title. Non-cancer diseases barely move.
- The added diseases have few drug trials and almost none from companies (0–3%), which lowers the median a little.
  (Hypertensive heart disease, a comparator until 2026-12-18, had 2 commercial drug trials in its search, both with
  weight 0.)
- ME/CFS: the same single commercial drug trial (Heilongjiang Quanle's Ciwujia granules, phase 4); 13 drug trials of which
  some count fractionally, so its share is 10% instead of 8%.
- Pooled comparators: 29–36% commercial each year 2021–2025 (weighted).

## Results of the 25 Nov 2026 pull (per-year charts; comparison chart until 2026-12-18)

| | Drug trials | Commercial | Share | Large pharma | Commercial / yr | Other / yr |
|---|---|---|---|---|---|---|
| Long COVID | 141 | 32 | 23% | 0 | 6.4 | 21.8 |
| ME/CFS | 13 | 1 | 8% | 0 | 0.2 | 2.4 |
| 24 comparators, median | | | 35% | | 23.0 | 19.2 |
| 16 non-cancer comparators, median | | | 41% | | 4.1 | 13.8 |

- None of the 39 commercial long COVID drug trials (2020–2026) is led by a large drug company. Sponsors are
  small biotechs (e.g. argenx, Tonix, AIM ImmunoTech, Berlin Cures, ImmunityBio, Invivyd), stem-cell
  companies and supplement firms.
- Trend: the long COVID commercial share fell from 37% (17/46) in 2021–22 to 16% (15/95) in 2023–25
  (Fisher p = 0.009, but the split was chosen after looking at the data). Commercial counts fell from
  8–9 a year to 3–4. Pooled comparators stayed at 34–39% each year.

All trial types, 2021–2025 (from the 26 Nov pull): long COVID 536 trials, 52 with a commercial lead
sponsor (10%); ME/CFS 51 trials, 4 commercial (8%). Most non-drug trials are behavioural, device, "other" or
supplement studies. The 3 commercial non-drug ME/CFS trials are 2 supplement studies (Vitae Health
Innovation; Laboratorios Viñas) and 1 "other" (Terra Biological).

## Caveats

- Lead sponsor only. 10 long COVID trials led by universities list a company as collaborator (often drug
  supply, e.g. Pfizer for Paxlovid). Counting those would raise the share to about 30%.
- Lead sponsor can hide company funding. Cortene's CT38 ME/CFS trial (NCT03613129) lists the site PI as lead
  sponsor and no company. It is corrected to commercial in `OVERRIDES` in `sponsor_class.py`. It started in
  2018, so it falls outside 2020–2026 and changes no number here.
- "Commercial" covers very different firms, from large pharma to supplement makers and stem-cell clinics.
- Vaccine trials count as biologics. This pushes up pertussis, meningitis and hepatitis B.
- Many cancer trials are led by Chinese hospitals (class OTHER), which lowers cancer commercial shares.
- ClinicalTrials.gov only. ME/CFS counts are small, so its share is very uncertain (1 commercial of 13 drug trials).
- Weighting is a choice (made for the site's disease page): an unweighted count gives cancers about 10 points more.
