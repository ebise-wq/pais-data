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

- Groups: Long COVID (house/bedbound and other), ME after another trigger, post-vaccination,
  post-Lyme (PTLDS), post-Q fever (QFS), post-Legionella, post-sepsis without ICU. Post-intensive
  care syndrome after sepsis is listed but left out by default.
- Prevalence is the share of the population in the Netherlands (population 18.0 million). These are
  guesses of absolute and relative prevalence based on reading the literature, not hard data,
  except post-Lyme and post-sepsis (below). Starting point for Long COVID and ME: the Dutch PAIS
  Alliance (paisalliantie.nl) figures, divided by 3. Post-Q fever: the Alliance's 1,500.
  Post-Legionella: 300 new cases a year (the Alliance cites 500) × about 5 years average duration
  = 1,500 people, 0.0083% of the population.
- Post-Lyme (2026-12-19): incidence × attributable share × duration. About 27,000 Lyme cases a year
  (RIVM; GP survey 2014: erythema migrans 140 per 100,000, Hofhuis 2016). Attributable share with
  persistent symptoms at 1 year about 5% (4–6%): LymeProspect, 27.2% of patients against 21.2% of
  the population and 23.3% of tick-bite controls (Ursinus 2021). That gives about 1,300 a year;
  RIVM gives 1,000–1,500. HUMTICK (Belgium) found 5.9% PTLDS after erythema migrans; the
  vaccine-maker funded BOLD study (six other European countries, no attributable estimate) 6.2%.
  Mean duration assumed 4 years: the RIVM DALY study (van den Wijngaard 2015) measured 4.6 years so
  far among patients still ill (censored), and Wormser 2015 (US, n = 100) found few with symptoms
  11–20 years later. 1,300 × 4 ≈ 5,200 people, 0.029% (plausible range 2,000–11,000).
- Post-sepsis without ICU (2026-12-19): about 58,700 sepsis cases a year in the Netherlands, 43,500
  of them treated on a ward (Luijks 2024, Crit Care, from GBD 2017). About 3 in 4 assumed to survive
  the first year: 33,000. No study has measured lasting symptoms after ward-treated sepsis against
  controls. Closest: in German claims data, 23% of working-age survivors were not back at work after
  12 months (67% never in the ICU; for them about 17%, my calculation from the ICU subgroup's
  65.3%; Fleischmann-Struzek 2023), without a control group and partly due to other illnesses.
  Assumed 5% (as after Lyme) for 3 years on average (older patients, high mortality): about 5,000
  people, 0.028% (plausible range 1,000–30,000).
- The Alliance's figures for these two (100,000 with chronic Lyme; 25,000 new post-sepsis cases a
  year) give no source and cannot be squared with the numbers above. The Lyme figure probably
  includes people whose symptoms are attributed to Lyme without a confirmed infection; the sepsis
  figure probably includes ICU survivors and milder complaints.
- Each group has a share with ME. People with ME get an ME severity weight: 0.55 if house/bedbound,
  0.22 otherwise, and a mix of the two (weighted by the ME-other-trigger split) where housebound
  status is not known. People without ME get a group weight: 0.40 for housebound Long COVID, 0.07
  for other Long COVID and post-vax, 0.15 after Lyme, Q fever, Legionella and sepsis (since
  2026-12-19; was 0.07), 0.20 for post-ICU. 0.15 lies between mild Long COVID (0.07) and the GBD
  weight for post-acute consequences of infection (0.219). The RIVM DALY study measured 0.36 among
  doctor-enrolled patients with persisting symptoms after Lyme, but without subtracting the
  background level and with ME cases and long, severe cases included.
- Burden = prevalence × severity, in DALYs per person per year (years lived with disability only).
- Second view: dysautonomia (OI/POTS) and MCAS are laid over the Long COVID and ME groups, with
  assumed shares and extra severity, combined the GBD way: 1 − (1−a)(1−b)(1−c).
- The diagrams are area-proportional Euler diagrams. The 4-set view is fitted numerically, so its
  overlaps are approximate.

## Results (default assumptions)

- PAIS: 1.06% of the population. ME: 0.52% of the population, 49% of PAIS patients.
- Burden: 0.22 healthy life-years lost per 100 people each year, of which 0.18 (79%) is ME.
- The 2026-12-19 changes (post-Lyme 0.0445% → 0.029%, post-sepsis 0.0147% → 0.028%, severity
  without ME after Lyme, Q fever, Legionella and sepsis 0.07 → 0.15) moved the ME share of
  patients from 48.8% to 48.7% and of burden from 80.3% to 78.6%. These four groups are about 7% of
  PAIS patients, so their inputs matter little for the headline; Long COVID and ME after other
  triggers decide it.
- On 2026-11-26 all prevalences were cut to a third (post-Lyme to half, post-Q fever unchanged). The
  shares barely moved: before, PAIS was 3.1% of the population, with the same 49% and 80%.

## Caveats

- Severity weights mix GBD disability weights and EQ-5D utility losses. These are not the same scale.
- The ME share after Lyme, Legionella and sepsis has never been measured with ME criteria; those
  shares are guesses. After Q fever, 19–28% of patients met the CDC (Fukuda) criteria for chronic
  fatigue syndrome 5–14 years later, against 0–4% of controls (review: Morroy 2016, PLoS One). That
  is about as many as develop QFS, so most people with QFS probably meet Fukuda; those criteria
  don't require post-exertional malaise, so the 80% with ME stays an assumption.
- Other countries: the post-sepsis share carries over to other high-income countries; post-Lyme
  does not, since Lyme incidence varies widely (the US rate of diagnosed Lyme, about 476,000 a
  year, Kugeler 2021, is close to the Dutch one; many countries have much less).
- MCAS shares are guesses: there are no criteria-based prevalence figures.
- The headline ratio depends mostly on the ME severity weights and the ME share in mild Long COVID.
  The sources and reasoning for each input are listed under the tables on the topic page.
