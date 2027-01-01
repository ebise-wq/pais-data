# PAIS disease burden and ME

Question: what share of people with a post-acute infection syndrome (PAIS) have ME, and what share
of the PAIS disease burden does ME account for?

This is an illustrative model, not a measurement. It was first made as a stand-alone page and then
moved into the catalog. Page: https://data.howtosolveadisease.org/pais-burden.html

## Files

- `burden_me.html`: the interactive model. Numbers in the diagrams are hidden by default ("Hide numbers").
  `tools/build_catalog.py` inserts it into the topic page (the overview shows a picture card).
- `../global_burden/pais_draws_<date>.json`: Long Covid and ME from the ME/CFS burden model, written
  by `global_burden/me_model.py` with the same date as its `model_output_<date>.json` (2026-12-20; uses no
  random numbers, so the model's own output stayed byte-identical when rerun). `catalog.json` names it
  `global_burden/pais_draws_*.json` and the build reads the newest (by the date in the name), so a model
  rerun followed by a rebuild updates every Long Covid and ME number on the page, the ranges included.
  The finding text in `catalog.json` and the Results below are typed in: check them after a rerun. For the Netherlands and summed over the model's 24 high-income countries:
  population, medians (`med`) and 2,000 linked draws (`d`, every 150th of 300,000; CCC, 2026, both
  routes): classic ME `A`, post-COVID ME `B`, Long Covid without ME `Lno`, and their DALYs `Ad`, `Bd`,
  `Lnod`. The draws reach the topic page only (`page_only_keys`).

## Page layout (v129, 2026-12-20, user's requests)

- Order: Euler diagrams, "How sure are these numbers?", notes on the method, then "Try your own
  assumptions" folded at the bottom. The author's own method comes first; the editable table is for readers
  who want to test it. While the fold is open, a strip pinned to the top of the screen shows the two ME
  shares and small copies of both diagrams, so a change shows without scrolling back up. "Reset to
  defaults" restores the medians.
- 24 high-income countries is the default; the Netherlands is the second button.
- Colours: Long Covid mint, ME peach (house colours), post-vax blue, post-Lyme yellow, post-Q fever violet,
  post-Legionella cyan, post-sepsis rose.
- "ME, other trigger (incl. non-infectious)": the burden model's ME not after COVID includes ME that began
  without an infection.
- The post-COVID ME label sits inside the overlap: one line, two lines or three, scaled down until it
  fits (`fitLens()`); the Long Covid label likewise in its crescent, else above the circles.
- Ranges panel: a People / Per 100,000 switch (per 100,000 of the population, two significant figures;
  the population steps are hidden then); white median dots; faint vertical gridlines (one per decade)
  instead of row rules; an "of which post-COVID ME" row under Long Covid; "All PAIS" as a total row
  below a rule.
- v130 (user's requests): the switch is People / Per 100,000 / Burden (healthy life-years lost a year, per group:
  ME at the model's ME weight, the rest at their own); the list runs from largest to smallest in the chosen measure,
  and the Euler diagrams place the other triggers from largest (top) to smallest. The top of the panel shows the share
  of patients and of the burden for both ME and Long Covid, since they overlap: post-COVID ME is in both. In the
  24 countries: ME 43% of patients and 65% of the burden, Long Covid 74% and 65%, post-COVID ME 20% and 31%
  (medians of 2,000 simulations). The line under the list about the simulations was removed.
- v131 (user's choice): under the burden diagram, "Long Covid also carries ~65%: the two overlap in post-COVID
  ME." (Long Covid's share of the diagram's burden, rounded to 5%, so it follows the region and the assumptions.)
- v132 (user's choices): the 24-country view leaves out post-Q fever, post-sepsis and post-intensive care
  syndrome, because their numbers are Dutch; ME after Q fever or sepsis stays in "ME, other trigger" there, and PAIS
  in these countries is undercounted by whatever those groups would add (in the Netherlands they are about 3% of
  PAIS patients). The 24-country view shows per 100,000 by default, and its Burden view is per 100,000 too, since a
  total for 24 countries together means little; the Netherlands shows people and total DALYs. Shares in the
  24 countries: ME 44% of patients (28–66%) and 66% of the burden (44–86%); Long Covid 76% and 66%.
- v133 (user's request): the diagrams' percentages are whole percentages, no longer rounded to 5 ("~65%"), and
  Long Covid's share of the burden sits in the burden diagram's heading: "65% of the PAIS disease burden is ME, 65% is
  Long Covid", then "They overlap in post-COVID ME." v134 (user's request): until a reader changes an
  input, every percentage (title, headings, labels in the diagrams, the strip) is the median of the 2,000
  simulations, so it matches the ranges panel (24 countries: 44% and 66%; Long Covid 66%). Circle sizes still use
  each group's median. After a change in "Try your own assumptions" the diagrams use the direct sum of the inputs;
  "Reset to defaults" goes back. Medians of the zone shares need not add up to exactly 100%. The finding in `catalog.json`
  quotes them: check it after a model rerun.
- v136 (user's reports): v134 printed each diagram label as its own median, and medians of parts don't add up (ME's
  parts came to 58% against 63%). Now each part starts at its median and the parts are raked (scaled in a few rounds)
  until ME and Long Covid equal their medians and all parts add up to 100% (`rakeT()`), for patients and for burden;
  the title, headings, labels and the ranges panel then agree. The other triggers' circles are spaced by their size so
  neighbours don't overlap (Lyme and sepsis did). "Long Covid" is spelled so on this page (user's spelling). The ranges
  panel has a "By trigger" heading with space above it, names the unit under it, and the list uses compact numbers
  (2.7M, 52k) in a fixed-width column, so switching People / Per 100,000 / Burden doesn't change any row's height.
- The dysautonomia and MCAS view (a second tab with a 4-set Euler diagram) was removed for now; it is in
  git history before v129.

## Region switch and ranges (2026-12-20, user's request)

- A switch between the Netherlands and 24 high-income countries: the countries the burden model has
  national figures for (US, Japan, Germany, UK, France, Italy, South Korea, Spain, Canada, Poland,
  Australia, the Netherlands, Belgium, Sweden, Greece, Portugal, Israel, Austria, Switzerland, Denmark,
  Norway, Finland, Ireland, New Zealand; 1.07 billion people). Chosen over "OECD" or "Western
  countries" because the model covers exactly these; OECD adds countries the model has no figure for.
- "How sure are these numbers?" (topic page): medians and 90% ranges from 2,000 simulations. Each
  simulation takes one linked draw of the burden model and draws every other input from its range
  (lognormal; shares logit-normal; ranges are 90% ranges). Per group, the steps that build the number,
  each marked data / judgement / data + judgement / burden model, with its range and source, as on the
  burden model's page. The simulations use the default inputs, not edits in the table.
- Inputs per region are in `REGS` in the fragment. 24 countries: Lyme diagnoses about 950,000 a year
  (700,000–1,300,000: US 476,000, Kugeler 2021; Germany over 300,000 by insurance claims; France
  35,000–47,000, Santé publique France; the Netherlands 27,000); sepsis 200–580 per 100,000 a year (the
  Netherlands about 340 from GBD; pooled hospital-treated 189, Fleischmann-Struzek 2020; US over 500),
  58–80% on a ward; Q fever fatigue syndrome 1,000–6,000 people (a guess); post-Legionella, post-vax and
  post-ICU are the Dutch figures per person. Attributable shares, years ill, ME shares and severity
  without ME are the same as for the Netherlands.

## Method

- Groups: Long Covid (with and without ME), ME after another trigger, post-vaccination, post-Lyme
  (PTLDS), post-Q fever (QFS), post-Legionella, post-sepsis without ICU. Post-intensive care syndrome
  after sepsis is listed but left out by default.
- Long Covid and ME (2026-12-19, user's request): the ME/CFS burden model's figures for the
  Netherlands (Rozendal, 2026. ME/CFS burden model., https://data.howtosolveadisease.org/global-burden.html;
  CCC, both routes averaged, medians). The fragment carries `__PROFILE(NL)__`, which the build fills with
  the Netherlands row of `country/country_profiles.csv` (`profile_row()` in `tools/build_catalog.py`),
  so the diagram follows the model whenever it is re-run. Long Covid = `lc_cases`, with
  `me_post_covid` / `lc_cases` having ME. "ME, other trigger" = `me_classic` minus the ME counted
  after Lyme, Q fever, Legionella and sepsis, because the model's classic (not after COVID) ME
  includes those. Medians of parts don't add up to the median total (100,590 vs 104,600 for ME).
- Severity: DALYs per person from the same model: ME (`me_classic_daly` + `me_post_covid_daly`) /
  (`me_classic` + `me_post_covid`) = 0.39, Long Covid without ME `lc_without_me_daly` /
  `lc_without_me` = 0.17. These include a small part from deaths (YLL); the other groups have none.
  ME after every trigger gets the same weight. Without ME: post-vax as Long Covid; 0.15 after Lyme,
  Q fever, Legionella and sepsis; 0.20 for post-ICU. 0.15 lies between mild Long Covid in GBD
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
- The diagrams are area-proportional Euler diagrams. Labels that don't fit in their zone sit above the
  circles and are pushed apart sideways.

## Results (default assumptions)

- Diagrams (group medians), the Netherlands: PAIS 1.3% of the population; ME 0.54%, about 40% of PAIS
  patients. Burden 0.34 DALYs per 100 people a year, of which 0.21 (about 65%) is ME. 24 high-income
  countries: PAIS 1.2%, ME 0.51% (about 45%); burden 0.31, of which 0.20 (about 65%).
- Ranges (2026-12-20, 2,000 simulations), the Netherlands: ME 41% of PAIS patients (90% range 26–61%),
  63% of the burden (42–83%), 260,000 people with PAIS (180,000–370,000). 24 high-income countries: 43%
  (27–64%), 65% (44–85%), 14 million (9.4–19 million).
- Since the switch to draws (2026-12-20), Long Covid without ME and its DALYs are medians of the per-draw
  values (137,300 people, 21,710 DALYs in the Netherlands) instead of differences of medians (139,540 and
  23,060 on the country page). That moved the burden share from about 60% to about 65%.
- History: until 2026-12-19 Long Covid and ME were the Dutch PAIS Alliance's figures divided by 3,
  with house/bedbound splits and severity weights 0.55 / 0.22 for ME and 0.40 / 0.07 for Long Covid
  without ME. That gave ME as 49% of 1.06% and 80% of the burden. The burden model has more Long
  COVID without ME (139,540 people), a lower ME share within Long Covid (27%) and a higher weight for
  Long Covid without ME (0.16–0.17), which together lower both shares. Changing post-Lyme, post-sepsis and
  the severity without ME after those triggers (earlier the same day) moved them by under 2 points.

## Caveats

- Severity: the burden model's DALYs per person for Long Covid and ME; 0.15 and 0.20 for the other
  groups without ME are judgement calls.
- The ME share after Lyme, Legionella and sepsis has never been measured with ME criteria; those
  shares are guesses. After Q fever, 19–28% of patients met the CDC (Fukuda) criteria for chronic
  fatigue syndrome 5–14 years later, against 0–4% of controls (review: Morroy 2016, PLoS One). That
  is about as many as develop QFS, so most people with QFS probably meet Fukuda; those criteria
  don't require post-exertional malaise, so the 80% with ME stays an assumption.
- Other countries: the post-sepsis share carries over to other high-income countries; post-Lyme
  does not, since Lyme incidence varies widely (the US rate of diagnosed Lyme, about 476,000 a
  year, Kugeler 2021, is close to the Dutch one; many countries have much less).
- The headline ratio depends mostly on the burden model's Long Covid and ME figures and their
  severity. Another session is improving the model's Long Covid estimate; this page follows it after
  the next model run and rebuild. The sources and reasoning for each input are in the steps of the
  ranges panel and the notes on the topic page.
