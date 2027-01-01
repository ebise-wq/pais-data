# Horizon Europe funding vs disease burden

Question: how much does Horizon Europe, the EU's research programme for 2021–2027, put into each disease, compared
with how much harm the disease does worldwide? And where do ME/CFS and long COVID sit? This is the second funder in
the funding chart of the NIH section (`../nih_funding/`): a dropdown picks NIH or Horizon Europe.

Unlike NIH, the EU does not publish funding per disease. So every project was read and labelled here.

The labels cover the first 120 diseases of the papers-vs-burden scatterplot. When it grew to 176 diseases (December 2026),
the 56 new ones were not labelled: reading every project again was too costly (user's decision, 2026-12-18). So the
Horizon Europe view has 120 diseases plus ME/CFS, and its trend is fitted on those. (From 18 to 31 December 2026 the chart
wrongly showed the added diseases as having no project; the trend line and shortfalls were not affected.)

## Files

- `fetch.py`: downloads the CORDIS open data for Horizon Europe
  (https://cordis.europa.eu/data/cordis-HORIZONprojects-csv.zip) and unpacks `project.csv` and `euroSciVoc.csv` into
  `cache/<pull date>/` (git-ignored). The first copy was downloaded on 3 December 2026; its files are dated
  5 November 2026 and list 24,419 projects signed from 7 July 2021 to 29 October 2026. `fetch.py --since <date>` also
  asks CORDIS's search API for every project added to CORDIS since that date, because the zip lags the website by
  weeks. The update of 13 December 2026 used both: the zip of that day (24,628 projects) and the API list of the 493
  projects added since 6 November 2026 (283 of them not yet in the zip). On 31 December 2026 the zip was still the
  same, and the API list went back to 1 November; 233 projects had been added since 13 December. In all, 25,144 projects
  signed from 7 July 2021 to 22 December 2026, the same total as on the CORDIS website that day. `--since` must go back
  to before the zip was last refreshed: a project in neither the zip nor the list is dropped as "no longer in CORDIS".
- `labelling_rule.md`: the rule the labelling followed, fixed before the full run, and the instructions each
  labelling agent got.
- `pipeline.py`: `chunks` writes the list of labels and the input chunks (150 projects each: title, keywords,
  summary) into `cache/work/`; `check` tests the agents' output; `merge` writes `labels_<pull date>.csv`. For an
  update, `newchunks` puts only the projects added since the last pull through the same pre-filter, and
  `check --update` / `merge --update` add their labels to the last labels file, taking each listed project's amount,
  status and signing date from the new download.
- `labels_2026-12-31.csv`: every project that got a disease or was marked unclear (2,566): acronym, signing date,
  status, EU contribution in euros, diseases (`; ` between them), `hard` (yes = unclear) and why. Projects not
  listed have no disease.
- `analyse.py` → `funding_vs_burden_he.csv`: one row per disease (the 120 of the papers-vs-burden scatterplot) and the two ME/CFS
  groups. The two long COVID groups are in the file too, with `on_chart` = 0 and a `note`; the chart leaves them out
  (see "Long COVID" below). Columns: `kind` (c = common worldwide, g = mainly low-income regions, m = ME/CFS, l = long COVID),
  `group`, `eu_funding_meur` (millions of euros, a project counted in full for each of its diseases),
  `eu_funding_split_meur` (a project split equally between its diseases), `projects`, `hard_projects`, global DALYs
  with 95% (GBD) or 90% (model) range, rank (1 = furthest below the trend), shortfall (trend ÷ actual) with its 90%
  range against each trend (`_common`, `_all`, `_own`; blank when there is no project), the three largest projects,
  `on_chart` (1 = plotted) and `note`.

Run from the repo root: `python3 -I horizon_europe/fetch.py`, `python3 -I horizon_europe/pipeline.py chunks`, label
the chunks, `python3 -I horizon_europe/pipeline.py merge`, `python3 -I horizon_europe/analyse.py`, then
`python3 -I tools/build_catalog.py`. Needs numpy.

## Method

- Funding: `ecMaxContribution` in CORDIS, the EU's contribution to a signed project over its whole life (usually 2–5
  years). The total over all projects is €65.5 billion. Signed amounts are used for projects that ended early
  (1,077 are marked terminated). These are commitments over five years, not yearly spending.
- Labels: the 120 diseases of the papers-vs-burden and trials-vs-burden scatterplots, plus ME/CFS and long COVID (122 labels, the names used in
  `../expanded/`). A project gets a disease only when that disease is a main target: the summary says the project
  studies its causes, diagnosis, treatment, prevention, care or burden, or a named part of the project (a work
  package, a cohort, a trial) is about it. Broad groups ("cancer", "rare diseases"), diseases named only as an example
  or later use, and symptoms alone do not count. The full rule is in `labelling_rule.md`.
- Who labelled: Claude Haiku agents, one per chunk of 150 projects, each reading the whole chunk. Before the full
  run, a test on 108 random projects (seed 452104441) was compared with a slower reading by Claude Opus: they agreed
  on 95–97% of projects, Haiku marked the right projects as unclear, and it did not mistake the mouse model
  "experimental autoimmune encephalomyelitis" for ME/CFS. After the test, two scope notes were added to the rule
  (a group of diseases with one named example; humanities studies of a disease). Every chunk was checked by script:
  one line per project, every id once, only labels from the list.
- Which projects were read: CORDIS lists the projects in a fixed order, cut into chunks of 150. 43 chunks
  (6,450 projects) were read in full before the plan's usage limit ran out. For the other 17,969 projects a
  pre-filter came first: a project was read if CORDIS tags it with a medical field ("medical and health sciences"),
  if it came from a health call (HORIZON-HLTH), or if its title, keywords or summary contain a medical word (the
  list is `FILTER` in `pipeline.py`). That kept 8,107; the other 9,862 count as having no disease. Among the 6,450
  projects read in full, the filter would have kept 577 of the 578 that got a disease.
- Review: the summary of every project that mentions ME/CFS or long COVID (33) was read again by Claude Opus; all
  labels follow the rule. The 30 largest labelled projects were checked the same way. The other unclear projects were
  not reviewed; they count as labelled.
- Update of 13 December 2026 (after the results of the 2026 call on post-infection long-term conditions,
  HORIZON-HLTH-2026-01-DISEASE-03, were announced): the 493 projects added to CORDIS since the first pull went through
  the same pre-filter (287 kept, 206 count as having no disease). Claude Opus read them, following the same rule, in
  one pass: titles, keywords and the start of every summary, then the whole summary of every project that might
  target a disease, then a search of all summaries for disease names. 43 got a disease, 16 of them marked unclear.
  Of the call's four projects listed by then, only REALIGN (€7.9M) gets a label, long COVID; LINGER (recurrent urinary tract
  infections), SAFEBONE (prosthetic joint infections) and REVIVE-CAP (heart disease after pneumonia; labelled lower
  respiratory infections, marked unclear) target nothing on the ME/CFS or long COVID side. None mentions ME/CFS.
  Four earlier projects changed status or amount in the new download (one, TinyTrend, rose by €15k).
- Update of 31 December 2026: the 233 projects added since then went through the same steps (150 kept by the
  pre-filter, 83 count as having no disease). Claude Opus read them; 12 got a disease, 4 of them marked unclear, and 7
  more were marked unclear without a disease. The call's fifth project, RESTART (€8.0M, 2027–2032, led by the University Medical Center
  Groningen), was added on 18 December. It is about long COVID and post-sepsis syndrome; its CORDIS summary and keywords don't mention ME/CFS. It
  gets the label long COVID, because post-sepsis is not on the list.
- Counting: a project counts in full for each disease it targets, as NIH's RCDC counts a grant under every category.
  `eu_funding_split_meur` splits it equally instead.
- ME/CFS and long COVID: the four groups of the papers-vs-burden and trials-vs-burden scatterplots. Classic ME/CFS and all ME/CFS both use the
  projects labelled ME/CFS (the label covers ME/CFS whether or not it followed COVID-19); long COVID uses the projects
  labelled long COVID; long COVID + classic ME/CFS uses the projects with either label, each once.
- Burden: global DALYs, as in the 120-disease chart (`../expanded/burden_interactive_2021-2025.json`: GBD 2023, and
  for ME/CFS and long COVID [Rozendal, 2026. ME/CFS burden model.](https://data.howtosolveadisease.org/global-burden.html)) The GBD files in `../gbd/` have no EU total, and Horizon Europe
  funds research meant for patients everywhere (malaria and tuberculosis are among its largest diseases).
- Trends and shortfalls: the code of `../nih_funding/analyse.py` (least squares of log funding on log DALYs over the
  common worldwide diseases, all comparators, or the low-income ones; 90% ranges from 4,000 draws that resample the
  diseases behind the trend and draw each burden from its interval; seed 1401327035). Diseases with no project have
  no shortfall and are left out of the trends, because a log scale has no zero. They rank below every disease with
  funding.

## Results

- 2,146 projects (€5.14 billion of €69.0 billion) target at least one of the 122 diseases; 862 projects were marked
  unclear (442 of them with a disease, 420 without).
- 13 of the 120 diseases have no project: neonatal encephalopathy, scabies, typhoid and paratyphoid, measles, peptic
  ulcer disease, trachoma, urticaria, maternal hemorrhage, gallstones and biliary disease, endocarditis, varicella
  and herpes zoster, alopecia areata and cystic echinococcosis. (Abdominal hernia got its first project in the update of 13 December:
  BioMuscle, a doctoral network on muscle grafts for hernia repair.)
- Trend of the 84 common worldwide diseases with funding: 10× the burden goes with 3.6× the money (slope 0.56;
  R² 0.29). All 107 diseases with funding: slope 0.47, R² 0.25.

  | Group | Projects | EU funding (split) | Global DALYs | Shortfall vs common worldwide (90% range) |
  |---|---|---|---|---|
  | All ME/CFS | 4 | €17.4M (€10.1M) | 17.5M | 2.5× (1.7–3.8) |
  | Classic ME/CFS | 4 | €17.4M (€10.1M) | 7.7M | 1.6× (0.9–2.8) |

  ME/CFS's money did not change in either update.

  Long COVID is not on the chart (see below).

  (The `global_rank` column in the CSV compares the low-income diseases with the trend of all diseases, as the NIH
  table does, which puts ME/CFS 43rd; the page compares every disease with the trend
  picked in the legend.)

- The ME/CFS projects: DISCOVER-ME (€7.6M), the only one about ME/CFS alone; ID-DarkMatter-NCD (€7.2M), which
  profiles 6,000 patients with six immune-related diseases including ME/CFS and long COVID; SilentFlame (€2.5M), on
  antibodies to gut bacteria in Crohn's disease and ME; CONTESTED BIOS (€0.14M), a humanities study of autobiographies
  of long COVID and ME/CFS.
- Long COVID (left off the chart since 2026-12-04, at the user's request; kept in the CSV with `on_chart` = 0). Under this rule, 15 projects
  with €80.8M (€74.5M split) target long COVID. The largest are cohort studies of
  COVID-19 variants with long-term effects as one aim among several (END-VOC €10.5M, EuCARE €10.0M), NEUROCOV
  (€8.4M) on the brain after COVID-19, and the 2026 call's two long COVID projects, RESTART (€8.0M, 2027–2032) and REALIGN (€7.9M, 2027–2030).
  Counting them in full overstates long COVID, so `../funding_over_time/` gives such projects a share, one per listed
  aim. On that rule the Horizon Europe projects give long COVID €44.5M (13 projects; RESTART counts for
  half, since it covers two conditions), the figure we prefer. Using
  that rule for one disease only would make it incomparable with the other 120, so long COVID is left out here.
- Furthest below the common worldwide trend among diseases with funding: otitis media (86×), pancreatitis (42×),
  mesothelioma (19×), opioid use disorders (15×), eating disorders (10×) and alcohol use disorders (9×). Furthest above: Crohn's disease
  (0.04×), multiple sclerosis, brain and CNS cancer, ulcerative colitis, fatty liver disease and melanoma (0.1–0.16×).

## Caveats

- Labels come from a model reading short summaries. A summary can oversell or undersell a disease, and the
  boundary of "main target" is a judgement. The rule was fixed before the full run; unclear cases were kept, not
  dropped.
- 10,151 projects were not read because nothing in them looked medical. A few projects with a disease may be among
  them (about 1 in 578 projects with a disease, judging from the projects read in full).
- The 726 projects added in the two updates were labelled by a different model (Claude Opus, which was the reference in the
  test) than the rest (Claude Haiku). They are 3% of all projects.
- CORDIS adds projects with a delay. Projects signed in late 2026 that CORDIS did not list by 31 December 2026 are
  missing.
- The amounts are what the EU committed, not what was spent, and they cover several years. Horizon Europe is not
  over; projects signed in 2027 are missing.
- Horizon Europe is only part of EU research money: national funders, EU4Health and the Innovative Health
  Initiative's industry share are not included. The EU share of Innovative Health Initiative projects is included,
  because they are Horizon Europe projects.
- The trend explains less of the differences between diseases than with NIH (R² 0.29 against 0.37 for NIH with
  global burden), so single shortfalls are rough.
- ME/CFS rests on 4 projects, two of which give 85% of its money. One new project can change its place a lot.
