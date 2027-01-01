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

- `burden_interactive.html`: the interactive page (v11.9; its flowchart follows the Number / Percent setting). Tabs: distribution, by age, countries;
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

## All long COVID: a second route (2026-12-19, not yet on the page)

The page's all-long-COVID figure rests on one source: the UK ONS survey, where people say themselves whether they
have long COVID, plus a judgement of how much of it infection caused. Route 2 uses neither. It counts infections and
takes the risk of long COVID from studies that compared infected people with uninfected people, so the comparison
group removes symptoms that would have happened anyway. Code: the "ROUTE 2" section of `me_model.py`; output in
`model_output_2026-11-28.json` under `lc.route2`. It has its own random generator (seed 20260823), so every
earlier number is unchanged (checked: the output is identical apart from the new key).

**Method.** People with long COVID now = people ever infected × risk per infection (6 months after it, above the
uninfected) × share of those cases still ill now, summed over first infections (before Omicron, Omicron with and
without vaccination) and reinfections, then spread over ages and adjusted from rich countries to the world as in
route 1. Severity comes from a split into limited a lot / a little / not limited, with the same disability weights.

| Step | Range (5th–95th) | Evidence | Kind |
|---|---|---|---|
| Risk 6 months after a first Omicron infection, vaccinated adult, confirmed infection | 4.5–10% (6.7%) | Above uninfected: Netherlands RIVM 10.4% at 3 months (de Bruijn 2024, Heliyon); Scotland 7.9% at 6 months, adjusted (Hastie 2023, Nat Commun); Japan BA.5 6.3% (Iba 2024, EID); RECOVER-Adult 5.4% at 3 and 5.7% at 15 months on its stricter index (Thaweethai 2025, Nat Commun) | data |
| Who answers the survey | ×0.65–1.0 | Scotland had a 9% response; people still ill are likelier to answer. Lifelines and RECOVER-Adult enrolled people before the outcome was known | judgement |
| Unconfirmed infections | ×0.64–0.85 | The cohorts counted confirmed, mostly symptomatic infections; the model counts all. 25–45% of infections without symptoms, at 10–50% of the risk | judgement |
| Before Omicron, unvaccinated, vs Omicron vaccinated | 1.0–2.6× | RIVM Delta vs Omicron 1.7; EPILOC 2.0 (Peter 2026, Sci Rep); Zurich OR 0.42; Scotland found the reverse (Omicron higher). Health-record studies with untested controls (VA: 3×) left out: Nilforoshan 2026 shows that design inflates | data + judgement |
| Omicron unvaccinated vs vaccinated | 1.0–1.8× | Meta-analysis OR 0.77 for any dose (Green 2025, Nat Commun; low-quality evidence) | data |
| Reinfections | model's existing inputs | Each at 30–85% of a first infection's risk (ONS 2023), further ones lower | data + judgement |
| Still ill: share of 6-month cases on a slow course | 40–85% | Controlled excess flat from 6 to 12–18 months in Scotland and RECOVER-Adult; fell 40% from 4–8 to 9–12 months in CHASING COVID (Shen 2026, IJID) | data + judgement |
| Recovery per year, slow course | 5–25% | Of RECOVER's likely long COVID at 12 months, about half crossed below its threshold by 36 months (Reeder 2026; an upper bound, no comparison group); Zurich work ability flat to 3 years (Ballouz 2026); Swiss health workers, 59% of those followed still had symptoms at 4 years (Saurer 2026) | judgement |
| Recovery per year, fast course | 50–180% | | judgement |
| Limited a lot / a little / not limited | 15% / 47% / 37% (medians) | The cohorts count anyone with one symptom above the uninfected, so many cases are mild. Swiss health workers: 38% of those with such symptoms said they had long COVID, 71% of those with no or minor limits; Zurich: of the not recovered at 12 months, 14% moderate and 9% severe impairment; RECOVER-Adult: persistently high symptoms in 37% of the excess still above its threshold at 15 months | judgement |

Share still ill, relative to 6 months (medians): 81% at 1 year, 69% at 1.5 years, 48% at 3 years, 36% at 5 years.

**Results, worldwide, 2026 (medians, 90% ranges).**

| | Route 1 (UK survey) | Route 2 (controlled cohorts) | Both (geometric mean) |
|---|---|---|---|
| People with long COVID | 87.8M (56.3–137M) | 210M (98.6–430M) | 136M (86.4–210M) |
| Limited a lot | 27.2M (17.3–42.6M) | 32.5M (11.9–86.1M) | 29.7M (17.0–51.4M) |
| Limited a little | 47.8M (27.5–82.6M) | 93.1M (34.9–210M) | 66.3M (37.6–110M) |
| Not limited | 11.6M (6.2–21.7M) | 77.8M (33.1–176M) | 30.0M (17.5–50.8M) |
| DALYs | 18.3M (11.5–29.7M) | 30.8M (13.6–67.2M) | 23.7M (14.4–39.0M) |

- Route 2 is 2.4 times route 1 (per draw: 1.0–5.4). The routes are close for people limited a lot; most of the gap is
  people with milder or no limits, who would not all call themselves long COVID patients. For comparison, the two
  post-COVID ME routes differ 2.4-fold too.
- Check against the UK in early 2024 (all ages): route 2 gives 3.6% (2.0–6.7%) caused by infection, route 1 1.2%
  (0.8–1.7%), and the ONS survey itself 2.5% (1.9–3.3%) before removing what infection did not cause. Limited a lot:
  route 2 0.56% (0.23–1.4%), route 1 0.36%, ONS 0.48%. Route 2 is above what people report, which fits the controlled
  cohorts: in Scotland 6.6–10% of infected adults had symptoms caused by infection, against 2.7% self-reported in the UK,
  and among Swiss health workers only 38% of those with such symptoms said they had long COVID.
- Check against the US, adults, 2024: route 2 3.9% (2.1–7.2%); the National Health Interview Survey (self-report, no
  comparison group) about 3.3% (13.7% of the 60.4% who knew they had been infected, of whom 59.7% had recovered;
  Shah 2026, JAMA Netw Open).
- What drives the spread of route 2 (share of the uncertainty, Spearman r²): the risk at 6 months 29%, the share
  still ill now 56% (slow course share 17%, its recovery rate 17%, reinfections 8%, before-Omicron risk 5%), who
  answers 8%, unconfirmed infections 4%, rich to world 2%.
- Nilforoshan 2026 (PNAS; insurance claims, test-negative controls) cannot serve as a route: it reports how many
  diagnosis codes rise on average across all infected people, not how many people have long COVID. Route 2 implies
  that 3–5% of infected people still have symptoms caused by infection one to two years later. Spread over everyone
  infected, that raises fatigue claims by a few percent, below the paper's 1.1 cut-off, so the two do not conflict.
  Its finding that untested controls inflate effects is why route 2 does not take its risk ratios from the VA
  health-record studies.

**Caveats.**
- Beyond 18 months there is no controlled study of how many recover. The share still ill after 3–5 years, which
  decides most of the 2026 figure, is judgement guided by uncontrolled cohorts.
- The risk at 6 months uses loose definitions (one or more symptoms raised above the uninfected, at moderate
  severity). The severity split carries much of the burden and rests on few studies.
- Controls without a positive test include some undetected infections, which pulls the risk down; survey response
  pushes it up. Neither is measured well.
- No step comes from a low- or middle-income country. Hospitalised infections (more common before Omicron and where
  care was scarce) carry more risk; route 2 does not add for them.
- Route 2 shares some inputs with route 1 (age pattern, rich-to-world step, disability weights, early death share) and
  with the post-COVID ME route 1 (infection history, reinfections).
- Not yet on the page: putting it there changes the headline long COVID numbers, the country pages and the 2040
  projection. Post-COVID ME route 2 would stay on the UK survey, since its ME shares are defined on the survey's
  limitation levels.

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
