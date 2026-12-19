# PAIS disease burden and ME

Question: what share of people with a post-acute infection syndrome (PAIS) have ME, and what share
of the PAIS disease burden does ME account for?

This is an illustrative model, not a measurement. It was first made as a stand-alone page and then
moved into the catalog. Page: https://data.howtosolveadisease.org/pais-burden.html

## Files

- `burden_me.html`: the interactive model. Numbers in the diagrams are hidden by default ("Hide numbers"). All inputs, defaults and sources are in this file (no
  data file). `tools/build_catalog.py` inserts it into the overview and the topic page. On the
  overview the assumption tables are left out and the defaults are used.

## Method

- Groups: Long COVID (with and without ME), ME after another trigger, post-vaccination, post-Lyme
  (PTLDS), post-Q fever (QFS), post-Legionella, post-sepsis without ICU. Post-intensive care syndrome
  after sepsis is listed but left out by default.
- Long COVID and ME (2026-12-19, user's request): the ME/CFS burden model's figures for the
  Netherlands (Rozendal, 2026. ME/CFS burden model., https://data.howtosolveadisease.org/global-burden.html;
  CCC, both routes averaged, medians). The fragment carries `__PROFILE(NL)__`, which the build fills with
  the Netherlands row of `country/country_profiles.csv` (`profile_row()` in `tools/build_catalog.py`),
  so the diagram follows the model whenever it is re-run. Long COVID = `lc_cases`, with
  `me_post_covid` / `lc_cases` having ME. "ME, other trigger" = `me_classic` minus the ME counted
  after Lyme, Q fever, Legionella and sepsis, because the model's classic (not after COVID) ME
  includes those. Medians of parts don't add up to the median total (100,590 vs 104,600 for ME).
- Severity: DALYs per person from the same model: ME (`me_classic_daly` + `me_post_covid_daly`) /
  (`me_classic` + `me_post_covid`) = 0.39, Long COVID without ME `lc_without_me_daly` /
  `lc_without_me` = 0.17. These include a small part from deaths (YLL); the other groups have none.
  ME after every trigger gets the same weight. Without ME: post-vax as Long COVID; 0.15 after Lyme,
  Q fever, Legionella and sepsis; 0.20 for post-ICU. 0.15 lies between mild Long COVID in GBD
  (0.07) and the GBD weight for post-acute consequences of infection (0.219). The RIVM DALY study
  measured 0.36 among doctor-enrolled patients with persisting symptoms after Lyme, but without
  subtracting the background level and with ME cases and long, severe cases included.
- Other groups are counts of people, divided by the model's population (18.5 million in 2026):
  post-vax 670 (assumption), post-Q fever 1,500 (Dutch PAIS Alliance), post-Legionella 1,500 (300 new
  cases a year; the Alliance cites 500; × about 5 years), post-ICU 3,370.
- Post-Lyme (2026-12-19): incidence × attributable share × duration. About 27,000 Lyme cases a year
  (RIVM; GP survey 2014: erythema migrans 140 per 100,000, Hofhuis 2016). Attributable share with
  persistent symptoms at 1 year about 5% (4–6%): LymeProspect, 27.2% of patients against 21.2% of
  the population and 23.3% of tick-bite controls (Ursinus 2021). That gives about 1,300 a year;
  RIVM gives 1,000–1,500. HUMTICK (Belgium) found 5.9% PTLDS after erythema migrans; the
  vaccine-maker funded BOLD study (six other European countries, no attributable estimate) 6.2%.
  Mean duration assumed 4 years: the RIVM DALY study (van den Wijngaard 2015) measured 4.6 years so
  far among patients still ill (censored), and Wormser 2015 (US, n = 100) found few with symptoms
  11–20 years later. 1,300 × 4 ≈ 5,200 people (plausible range 2,000–11,000).
- Post-sepsis without ICU (2026-12-19): about 58,700 sepsis cases a year in the Netherlands, 43,500
  of them treated on a ward (Luijks 2024, Crit Care, from GBD 2017). About 3 in 4 assumed to survive
  the first year: 33,000. No study has measured lasting symptoms after ward-treated sepsis against
  controls. Closest: in German claims data, 23% of working-age survivors were not back at work after
  12 months (67% never in the ICU; for them about 17%, my calculation from the ICU subgroup's
  65.3%; Fleischmann-Struzek 2023), without a control group and partly due to other illnesses.
  Assumed 5% (as after Lyme) for 3 years on average (older patients, high mortality): about 5,000
  people (plausible range 1,000–30,000).
- The Alliance's figures for these two (100,000 with chronic Lyme; 25,000 new post-sepsis cases a
  year) give no source and cannot be squared with the numbers above. The Lyme figure probably
  includes people whose symptoms are attributed to Lyme without a confirmed infection; the sepsis
  figure probably includes ICU survivors and milder complaints.
- Burden = prevalence × severity, in DALYs per person per year.
- Second view: dysautonomia (OI/POTS) and MCAS are laid over the Long COVID and ME groups, with
  assumed shares and extra severity, combined the GBD way: 1 − (1−a)(1−b)(1−c).
- The diagrams are area-proportional Euler diagrams. The 4-set view is fitted numerically, so its
  overlaps are approximate. Labels that don't fit in their zone sit above the circles and are pushed
  apart sideways.

## Results (default assumptions)

- PAIS: 1.4% of the population. ME: 0.54% of the population, about 40% of PAIS patients.
- Burden: 0.35 DALYs per 100 people each year, of which 0.21 (about 60%) is ME.
- History: until 2026-12-19 Long COVID and ME were the Dutch PAIS Alliance's figures divided by 3,
  with house/bedbound splits and severity weights 0.55 / 0.22 for ME and 0.40 / 0.07 for Long COVID
  without ME. That gave ME as 49% of 1.06% and 80% of the burden. The burden model has more Long
  COVID without ME (139,540 people), a lower ME share within Long COVID (27%) and a higher weight for
  Long COVID without ME (0.17), which together lower both shares. Changing post-Lyme, post-sepsis and
  the severity without ME after those triggers (earlier the same day) moved them by under 2 points.

## Caveats

- Severity: the burden model's DALYs per person for Long COVID and ME; 0.15 and 0.20 for the other
  groups without ME are judgement calls.
- The ME share after Lyme, Legionella and sepsis has never been measured with ME criteria; those
  shares are guesses. After Q fever, 19–28% of patients met the CDC (Fukuda) criteria for chronic
  fatigue syndrome 5–14 years later, against 0–4% of controls (review: Morroy 2016, PLoS One). That
  is about as many as develop QFS, so most people with QFS probably meet Fukuda; those criteria
  don't require post-exertional malaise, so the 80% with ME stays an assumption.
- Other countries: the post-sepsis share carries over to other high-income countries; post-Lyme
  does not, since Lyme incidence varies widely (the US rate of diagnosed Lyme, about 476,000 a
  year, Kugeler 2021, is close to the Dutch one; many countries have much less).
- MCAS shares are guesses: there are no criteria-based prevalence figures.
- The headline ratio depends mostly on the burden model's Long COVID and ME figures and their
  severity. Another session is improving the model's Long COVID estimate; this page follows it after
  the next model run and rebuild. The sources and reasoning for each input are listed under the
  tables on the topic page.
