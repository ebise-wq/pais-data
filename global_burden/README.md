# Global ME/CFS burden

Question: how many people worldwide have ME/CFS, and how much disease burden (DALYs) does it cause?
Nobody has counted this, so it is a model. It also estimates all long COVID, a 2040 projection and
figures for 24 rich countries.

The model was built as a stand-alone page in a separate session (v11.2) and then moved into the
catalog. Its code was added to the repo on 2026-11-28, together with Japan, South Korea and Israel.
Page: https://data.howtosolveadisease.org/global-burden.html

The ME/CFS burden in the research-vs-burden charts (`analysis/`, `expanded/`) comes from this model
(v11.2, CCC, 2026).

## Files

- `burden_interactive.html`: the interactive page (v11.9). Tabs: distribution, by age, countries;
  "How it's built" follows below them rather than as a tab. A sticky "Sections" menu in the page header
  names the part in view and jumps to any part; "How it's built" opens with a flowchart of the model (its
  adjustments folded; tap to unfold, tap one to see its step). The sections run results → building the
  estimate → people to burden → testing the model → the 2040 projection → sources → changes (the last three
  folded). Each step is marked data, judgement, or data + judgement (`TAGS` and `tagOf()` in the fragment),
  and an opened step offers a link to itself (`#gme-s-<part>-<step>`). A list of changes sits at the end. `tools/build_catalog.py` inserts it into
  `docs/global-burden.html` only, because its data are large (about 380 KB). Ids start with `gme-` and all styles sit under `.gme`. Text, sources and reasoning for every step
  are in this file.
- `overview.html`: the snapshot on the catalog overview: since v11.8 the flowchart of the model (CCC, both
  routes averaged, now; medians and 90% ranges), downloadable, every box linking to its part of the model page.
  The build gives it only the seven parts of the model output it shows.
- `flowchart.html`: the flowchart itself (`window.gmeFlow()`), shared by the model page and the overview; the
  build puts it in place of their `<!-- include:global_burden/flowchart.html -->` comment.
- `model_output_2026-11-28.json`: the model output the page reads: ranges for people and DALYs by
  criteria, post-COVID route, age group, year and country (per country also children under 15 in 2026,
  `u15`), and the inputs of each step.
- `me_model.py`: the Monte Carlo model. Reads the inputs file and writes the output file. Run it from
  the repo root with `python3 -I global_burden/me_model.py` (about 1 minute; needs numpy and scipy).
- `build_inputs.py` (with `rda_reader.py`, a small reader for R `.rda` files): makes
  `model_inputs_2026-11-28.json` from UN WPP 2024 age bands and Our World in Data cases and
  vaccination. Its docstring gives the git commands that fetch the source data.
- `model_inputs_2026-11-28.json`: world and UK age bands, and per country: age bands for 2026 and
  2040, confirmed cases in mid-November and mid-December 2021, share fully vaccinated in mid-January
  2022 and IHME's share infected by 14 November 2021 (Barber 2022) where the model uses it.

## Method

- Classic ME (started before or without COVID): starts from the Chicago community study (Jason 1999,
  0.42% of adults, doctor-confirmed), converted between definitions with ratios from English primary
  care (Nacul 2011) and Dutch patients (MECVS Nederland 2023), then adjusted by age and from rich
  countries to the world.
- Post-COVID ME, two routes from different studies:
  1. US study: extra ME after infection in RECOVER (Vernon 2025), using only people who joined soon
     after infection, corrected for doctor confirmation, criteria, variant and vaccination, recovery,
     reinfections and the rich-to-world step.
  2. UK survey: all long COVID from the ONS survey (winter 2023–24), then the share that meets
     ME/CFS criteria.
  The page averages the two on a multiplying scale (the geometric mean, in each draw).
- All long COVID: a separate route from the ONS survey, corrected for symptoms not caused by infection.
- Burden: people × disability weight, plus an addition for early death (7%, range 2–25%, from
  Roberts 2016). ME/CFS weights are GBD 2010 weights of states with similar loss of function, averaged
  over a severity mix based on DecodeME and the European ME Alliance survey. The CCC average is 0.36
  (0.28–0.45).
- Each step is a range. The model draws from all ranges 300,000 times (seed 20260821).
- Sensitivity analyses (v11.8): one method for each part (classic ME, post-COVID ME by each route and
  averaged, all long COVID) and for the whole model (people and DALYs, for each route choice). Each part is
  written as a function of its steps (`f_classic()`, `f_route1()`, `f_lc()`, `f_route2()` in `me_model.py`,
  checked against the main simulation). For every step: the median result with that step held at the 5th or
  95th percentile of its range while the rest vary as usual; the median result with the step left out (no
  adjustment), where that means something; and its share of the uncertainty (Spearman r², scaled to 100%).
  Steps that share an underlying number (e.g. reinfection risk) count as separate inputs. Up to v11.7 the
  page showed three different analyses for the US study route only. For the whole model with both routes
  averaged (CCC, DALYs), the classic ME prevalence step (Jason 1999 range) now explains the most uncertainty
  (26%), then the disability weight (16%) and the extra ME after infection in RECOVER (12%).
- YLD and YLL (v11.8): reported apart (`yld`, `yll` in the output). YLL is the early-death addition, a
  share of YLD (7%, 2–25%), not a count of deaths times years of life left. CCC, both routes, now:
  YLD 16.1M (9.2–28.7M), YLL 1.1M (0.28–4.6M), DALYs 17.5M.
- The classic ME prevalence step has a middle value of 0.37%, below the Chicago figure of 0.42%: like every
  range in the model it is a lognormal between the ends given (0.20–0.70%), whose middle is the geometric
  mean of the two ends.
- Criteria: ICC, CCC, IOM and Fukuda. No population study has applied ICC, so ICC rests on ratios
  from patient samples.
- Reference diseases: people from GBD 2021 studies and WHO; DALYs from GBD 2023. Population by age:
  UN World Population Prospects 2024.

## Results (now, medians with 90% ranges)

| Criteria | People with ME/CFS | DALYs per year |
|---|---|---|
| ICC | 27.3M (15.2–50.2M) | 11.3M (6.0–21.9M) |
| CCC (default) | 45.1M (27.0–76.9M) | 17.5M (9.9–31.7M) |
| IOM | 64.8M (40.5–106M) | 24.5M (14.4–42.8M) |
| Fukuda | 80.1M (49.8–130M) | 28.6M (16.7–49.5M) |

- CCC: classic ME 19.7M (8.5–46.1M), post-COVID ME 23.4M (12.7–43.2M). Medians of parts do not add
  up to the median of the total. 0.54% of the world population; 210 DALYs per 100,000 people.
- The two post-COVID routes differ 2.4-fold for CCC: US study 36.0M, UK survey 15.2M.
- All long COVID: 87.8M people (56.3–137M), 19.8M DALYs (12.4–31.7M).
- 2040 (CCC): 48.7M people (26.8–92.7M), 18.9M DALYs (9.9–37.9M), with a 25% chance of another
  pandemic built in.
- Compared with multiple sclerosis (1.9M people, 1.1M DALYs): 24× as many people and 16× the DALYs.

## National figures

The same rates as for rich countries in general, with each country's ages, its share of first
infections before Omicron and its vaccination when Omicron came. Classic ME/CFS is assumed equally
common in all of them.

Added on 2026-11-28 (CCC, both routes, now, medians with 90% ranges). The UK, for comparison, has
390,000 (240,000–646,000), 0.56%.

| Country | People with ME/CFS | Share of people | All long COVID | Infections before Omicron | Long COVID risk vs UK |
|---|---|---|---|---|---|
| Japan | 580,000 (348,000–992,000) | 0.48% | 837,000 | 5.5% | 0.67× |
| South Korea | 255,000 (152,000–440,000) | 0.49% | 350,000 | 2.6% | 0.63× |
| Israel | 49,000 (30,000–81,000) | 0.50% | 83,000 | 27% | 0.93× |

- Japan and South Korea kept COVID out until Omicron and were well vaccinated by then, so they look
  like Australia and New Zealand. Israel had large waves before Omicron. Its young population keeps
  the share of people with ME/CFS below the UK's.
- For these three, infections per confirmed case come from IHME (Japan 5.0% infected by
  14 November 2021, South Korea 1.8%, Israel 24.3%). IHME also gives a figure for the 10 earlier
  countries that use the 1.9–3.0 multiplier (UK, Ireland, Netherlands, Switzerland, Italy, Spain,
  Portugal, Greece, Sweden, Norway). They were left as they were so the published numbers stay the
  same.
- The new countries' random draws come from a separate generator (seed 20260822), so every other
  number is the same as in v11.2. Rerunning the code gives the same output, except in the last
  digits and in two counts of rare draws that the page doesn't show.
- Local data do not contradict the equal classic ME/CFS assumption: a meta-analysis of population
  studies gave 0.77% in Korea and 0.76% in Japan with the Fukuda definition (Lim 2021), mostly
  from questionnaires. Korean insurance claims show only 0.058% with a doctor's diagnosis.

## Compared with the Australian Burden of Disease Study 2026

Added in v11.9 (2026-12-17) as a folded panel under "How much health is lost". The AIHW's study
(released 10 December 2026) counted ME/CFS separately for the first time since 2003. Its numbers
below are typed in from the report's technical notes and Emerge Australia's fact sheet (which
cites supplementary tables S5 and S10).

| | Ours | Australia (AIHW) |
|---|---|---|
| Mild | 0.22 | 0.073 |
| Moderate | 0.35 | 0.352 |
| Severe | 0.55 | 0.465 |
| Very severe | 0.71 | 0.649 |
| Average, CCC mix | 0.36 | 0.30 with their weights on our mix; about 0.26 in their own study |
| All long COVID | 0.19 (0.16–0.23) | 0.033 (Howe 2023) |
| Prevalence | classic CCC 0.26% of all ages in Australia (Fukuda 0.44%) | 950 per 100,000 aged 13+ (Lim 2020), about 220,000 people, 0.80% of all ages |
| Burden, Australia | classic CCC 27,870 DALYs; with post-COVID ME (both routes) 50,240 | 57,248 YLD |

- How they set the weights: GBD 2013 has no ME/CFS state, so for each level they combined GBD 2013
  weights for the symptoms in their description (PEM, cognitive impairment, pain, orthostatic
  intolerance, sleep disturbance) as 1 − (1 − w1)(1 − w2)…. The report doesn't name the states used.
- Severity mix: 2018 ABS Survey of Disability, Ageing and Carers, people naming CFS as their main
  disabling condition. People reporting no limit on core activities count as mild, and the very
  severe are probably missed; the AIHW says so itself.
- Their "about 0.26" is 57,248 YLD over about 220,000 people (our estimate of their 13+
  population), after their comorbidity adjustment, so their unadjusted average is a bit higher.
- The biggest gap in weights is mild. With their mild weight and ours for the rest, the CCC
  average falls from 0.36 to 0.31 (about 12% less burden). Our model's range for the average
  weight (0.28–0.45) already covers that. Nobody has measured a weight for mild ME/CFS.
- Their prevalence comes from the Lim 2020 review, which we passed over because it pools
  questionnaire surveys with doctors' diagnoses. It is pre-pandemic, so post-COVID ME is missing
  or counted at the long COVID weight of 0.033, which is close to our weight for long COVID that
  does not limit people (0.03).
- The AIHW gives no uncertainty ranges for any disease.

## Caveats

- Four steps explain 90% of the spread in post-COVID ME: extra ME after infection in RECOVER, the
  share a doctor would confirm, the share meeting CCC, and recovery. Two are judgement and two rest
  on a single study.
- The US route probably runs high (questionnaire answers overstate ME); the UK route may run low
  (the survey misses the sickest and people who no longer link their illness to COVID).
- No step has been measured in a low- or middle-income country.
- The disability weights are borrowed from other conditions, not measured for ME/CFS. Compare with
  other diseases loosely.
- The 2040 inputs about new infections are judgement.
