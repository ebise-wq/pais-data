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

- `burden_interactive.html`: the interactive page (v11.8). Tabs: distribution, by age, countries;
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
  criteria, post-COVID route, age group, year and country, and the inputs of each step.
- `me_model.py`: the Monte Carlo model. Reads the inputs file and writes the output file. Run it from
  the repo root with `python3 -I global_burden/me_model.py` (about 1 minute; needs numpy and scipy).
- `mortality.py`: the early-death estimate below (a separate Monte Carlo, seed 85258070). Reads UN WPP 2024
  death rates and population, and fetches WHO suicide rates into `cache/` (git-ignored). Not yet used by
  `me_model.py`. Run: `python3 -I global_burden/mortality.py path/to/wpp2024`.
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

## Early death (YLL): evidence review (2026-12-08)

A new estimate of years of life lost, from a reading of the mortality studies. `mortality.py` computes it.
The model (v11.8) does not use it yet: it still adds 7% (2–25%) of YLD.

### Result

| | ME/CFS (classic and post-COVID ME) | Long COVID without ME |
|---|---|---|
| Years of life lost per person per year | 0.020 (0.005–0.041) | 0.007 (−0.005 to 0.019) |
| Excess deaths per 100,000 people per year | 51 (−1 to 110) | 23 (−22 to 70) |
| All-cause death rate vs others of the same age and sex | 1.08 (1.00–1.17) | – |
| YLL as a share of YLD | 5.7% (1.3–12%) | 3.9% (−2.8% to 12%) |

Medians with 90% ranges. For ME/CFS: suicide 0.007 years per person per year, deaths from ME/CFS itself 0.008,
other causes 0.004 (−0.008 to 0.017). Most of the uncertainty is in the other-causes part (51%), then deaths
from ME/CFS itself (25%) and suicide (17%).
At the model's 45.1M people (CCC, now) this is about 23,000 excess deaths a year and 0.9M YLL, against 1.1M
(0.28–4.6M) in v11.8. The middle value barely moves; the upper end falls, because a 25% share would mean an
all-cause death rate about 1.35 times normal, which the cohort studies rule out.

### Method

YLL = excess deaths × the GBD standard life expectancy at the age of death (88.9 years at birth, 49 at 40).
Ages follow the model's age profiles (classic and post-COVID weighted 46:54) on the world population, 70% women
(long COVID 62%). Background death rates: UN WPP 2024, world, 2023. Background suicide: WHO Global Health
Estimates 2021, country rates weighted by population. Excess deaths come in three parts, each from its own
evidence, so a bias in one kind of study does not carry into the others.

1. Suicide: relative risk 2.6 (90% range 1.4–5.0). Pooled from the three cohorts with suicides counted:
   Roberts 2016 (5 suicides, 0.73 expected), Smith 2006 (people meeting CFS criteria: SMR 3.6, 0.4–12.9; about
   2 suicides, inferred from the interval) and Carr 2019 (all fatigue syndromes: 7 suicides, HR 1.68,
   0.78–3.63). Observed over expected: 14 / 5.45 = 2.6 (95% CI 1.4–4.3). Widened upwards because
   fibromyalgia, the nearest comparable condition, has a pooled suicide SMR of 3.37 (1.52–7.50; Treister-Goltzman and
   Peleg 2023), and Carr's group includes people with milder fatigue diagnoses. Self-harm is
   clearly raised in ME/CFS (Carr: HR 2.11, 1.67–2.65), which supports a real effect.
2. Deaths from ME/CFS itself (malnutrition and other complications of very severe illness): 16 per 100,000
   people per year (6–45). ONS counted 62 death certificates mentioning ME/CFS (G93.3) in England and Wales in
   2017–2021, 12.4 a year. Divided by the model's classic ME (CCC) figure for England and Wales (UK × 0.88:
   90,000–330,000) and multiplied by 1.0–5.0 for certificates that leave ME/CFS out (doctors rarely see it as a
   cause of death, though coroners have ruled that severe ME caused deaths, e.g. Maeve Boothby O'Neill in 2021),
   net of certificates that mention it in passing. Ages as for all people with ME/CFS.
3. All other deaths: relative risk 1.02 (0.95–1.10). The cohorts find no excess: Carr 2019, UK primary care
   (10,477 people with a fatigue syndrome, 464 deaths): HR 0.99 (0.91–1.09); its subgroup with a definite
   CFS/ME diagnosis (4,486): 0.76 (0.60–0.97); Roberts 2016: SMR 1.14 (0.65–1.85), unchanged without suicides;
   Smith 2006: "no higher than expected". A lower death rate cannot be a real effect of the illness: it shows
   how these cohorts are biased. CFS is diagnosed only after other illnesses are ruled out, so people with
   serious illness are less likely to get the label, and people seen in clinics are less often severe. The
   range is therefore centred a little above the cohort results, while staying inside their upper limits.
   Against a real excess: no smoking or drinking for many; for it: inactivity, poverty caused by the illness.

Long COVID without ME: suicide 1.0–2.5 (no study counts suicide deaths; ideation and self-harm are raised);
other deaths 0.96–1.09: in US veterans not admitted to hospital, the death rate was raised in the first year
after infection (rate ratio 1.58) but not in the second (0.97, 0.94–1.00) or third (1.01, 0.97–1.04) (Cai
2024; Bowe 2023: no longer significant after 6 months). Those are all infected people, of whom only a minority have long COVID, so a moderate excess in long
COVID would not show; the range allows for it. Deaths after COVID-19 hospital care (rate ratio 1.29 in year 3)
count as COVID-19 deaths, as in GBD. No part for deaths from long COVID itself.

### What was left out, and why

- Memorial lists (Jason 2006, McManimen 2016, Sirotiak and Amro 2025: 505 entries, mean age at death 52.5,
  suicide 25%): they count deaths that someone chose to report, with no count of the living, so they give no
  death rate. Their young mean age at death also follows from who is on the list: people who fell ill young
  and are followed for a few decades can only die young.
- Death certificates as a count of all deaths: they miss most deaths in people with ME/CFS from other causes.
- Studies of tiredness in the general population (e.g. EPIC-Norfolk), which measure something else.

### Choices for the model

- GBD counts a death under its underlying cause only: suicides go to self-harm, which is why depression has no
  YLL in GBD. By that rule only part 2 counts: 2.2% of YLD (0.8–6.5%). This estimate counts all deaths that
  ME/CFS causes, which matches the question the model asks; the reference diseases' GBD figures follow GBD's
  rule, so ME/CFS is counted a little more fully than they are.
- Without part 3 (only the causes with specific evidence): 4.5% (2.0–9.5%).
- Long COVID: in 17% of draws its YLL is below zero (no study supports a real gain); floor it at zero in the
  model.
- To use it: either give `yllr` a range matching 5.7% (1.3–12%) and add a separate share for long COVID
  without ME, or build the three parts into `me_model.py` as steps, so the sensitivity analysis shows each.

### Caveats

- The whole evidence base is three cohorts (17 deaths in Roberts, 464 in Carr; Smith's
  count is not in the abstract) and about 14 suicides. All three are from the UK or the US, among people with a diagnosis, before COVID.
- No study follows severe or very severe patients. Part 2 rests on one country's death certificates.
- The ages of those who die from ME/CFS itself and from suicide are taken to be those of everyone with it.
  Deaths at younger ages would raise YLL.
- The world background death rate is used for every country, so YLL per person is higher than in rich
  countries alone; the model's national figures use the same share of YLD.
- The GBD standard life table was entered from the GBD 2019/2021 methods (rounded to 0.01 year), not
  downloaded; it changes the result by far less than the ranges.

Sources: Roberts E et al. Lancet 2016;387:1638–43. Smith WR, Noonan C, Buchwald D. Psychol Med 2006;36:1301–6.
Carr MJ et al. Psychol Med 2020;50:1156–63. Treister-Goltzman Y, Peleg R. RMD Open 2023 (fibromyalgia and
mortality). ONS deaths mentioning postviral fatigue syndrome, 2001–2021 (ME Association request, 2023).
Coroner's Prevention of Future Deaths report, Maeve Boothby O'Neill, 2024-0530. Cai M, Xie Y, Topol EJ,
Al-Aly Z. Nat Med 2024;30:1564–73. Bowe B, Xie Y, Al-Aly Z. Nat Med 2023;29:2347–57. Sirotiak and Amro,
Fatigue 2025 (memorial records). UN WPP 2024. WHO Global Health Estimates 2021.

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
