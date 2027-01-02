# ME/CFS and long COVID research funding over time: US, Netherlands, EU

Question: how much dedicated public research money went to ME/CFS and long COVID each year, from the US National
Institutes of Health (NIH), the Dutch government (through ZonMw) and the European Union? In money (each funder on its
own scale) and as a share of each funder's grants budget for health research, 2018–2030, including money already
committed for later years.

The share is the fairer comparison between countries. About 60% of Dutch government money for medical research goes
to universities as block funding (NABS123, €1.19bn PPS of €1.98bn in 2024; `../funding/biomedical_rnd_2024.csv`), not
through grants, while the US has no such stream. Comparing with the grants budget compares like with like.

## Files

- `fetch_eu.py` → `eu_projects_2026-12-31.csv`: the EU projects counted, from CORDIS (Horizon Europe, Horizon 2020,
  FP7), with dates, EU contribution and the share given to ME/CFS and to long COVID. CORDIS's project tables
  (about 125 MB) are kept in `cache/`, which git ignores. The zips lag the website by weeks, so it also searches the
  Horizon Europe projects that CORDIS's search API lists but the zip does not yet hold (saved by
  `../horizon_europe/fetch.py --since`; run that first).
- `nl_pais_budget.csv`: the Dutch PAIS budget per year, in € million, as compiled by the user (based on
  https://x.com/riendebock/status/1982185734053274033, with footnotes in Dutch). Input only.
- `analyse.py` → `funding_by_year_2018-2030.csv` and the charts. One row per year, funder (`us`, `nl`, `eu`) and
  disease (`mecfs`, `long_covid`): amount in its own currency (US$ or € million), € million, € per resident,
  `grants_budget_m` (the funder's grants budget for health research, same currency), `pct_of_grants`,
  `committed_only` (1 = a later year, only money already committed) and `basis`. Reads Eurostat's GBARD table
  (cached in `cache/`).
- Charts, in the style of the framing charts (`../framing/plot_stack.py`): `amounts_us.png`, `amounts_nl.png`,
  `amounts_eu.png` and a Dutch copy `amounts_nl_dutch.png` (ME/CFS with long COVID stacked on top, € million per year, one image per funder, chosen with a
  switch on the page) and `grants_share_both.png`, `_mecfs.png`, `_long_covid.png` (lines, % of the grants budget,
  2018–2025). Copies on solid green in `solid/`, landscape copies in `wide/` (and `wide/solid/`), and square copies on
  solid green for downloads in `square/solid/` (2400 × 2400 px).
- `chart_years.json` (also from `analyse.py`): where each year sits in each tall and wide chart image, and what the
  page's pop-up shows when a reader taps that year (amounts, or shares with amounts). Same numbers as the table.

Run from the repo root: `python3 -I funding_over_time/fetch_eu.py`, then `python3 -I funding_over_time/analyse.py`,
then `python3 -I tools/build_catalog.py`.

## Method

- **US (NIH).** NIH's RCDC categories (`../nih_funding/nih_rcdc_2026-11-30.csv`): "Chronic Fatigue Syndrome (ME/CFS)"
  and "Post-Acute Sequelae of SARS-CoV-2 infection (PASC) including Long COVID" (from FY2022). Fiscal year N
  (October to September) is shown as year N. NIH's long COVID category leaves out RECOVER, its main long COVID
  programme (footnote 11), so RECOVER is added: the $1.15 billion appropriated in December 2020 spread evenly over
  FY2021–FY2024 ($287.5M a year), and the $662 million announced in December 2024 for FY2025–FY2029 spread evenly
  ($132.4M a year). See `../nih_funding/README.md` for the sources. RePORTER shows RECOVER's two main awards were
  obligated unevenly ($558M in FY2021, $35M in FY2022, $98M in FY2023, $142M in FY2024); spreading the money over
  the years it paid for is closer to how the Dutch and EU money is shown.
- **Netherlands.** The budget per calendar year of the government's PAIS money handled by ZonMw, without ZonMw's 8%
  overhead (NIH and EU figures don't include the funder's own running costs either). The yearly amounts in the sheet are
  each programme's headline amount less about 8%. Long COVID: the initial ad hoc
  money (€16.8M), the long COVID programme including PCNN (€29.5M), other (€5.7M), the PCNN extension (€2.3M), one
  extra round (€2.8M) and the Bikker amendment (€1M for post-COVID research in 2027, €0.92M without the overhead; amendment 37020-XVI-138 by Bikker
  and Bushoff to the 2027 health budget, adopted by the Tweede Kamer). ME/CFS: the ME/CFS programme (€28.9M) and the Drost amendment (€4.4M). This money began in 2021.
  Before that the Dutch government had no dedicated research money for ME/CFS or long COVID, so 2018–2020 show 0
  (`basis` "no dedicated money before 2021"). Small projects inside general research rounds are not counted, in any
  year.
- **EU.** Every project in CORDIS whose title, keywords or summary mentions long COVID, post-COVID, ME/CFS, chronic
  fatigue syndrome, post-viral or post-infectious conditions, plus COVID-19 projects over €0.5M whose summary
  mentions long-term effects, read by hand. Rule:
  1. Main subject long COVID or ME/CFS: counted in full.
  2. A stated list of separate diseases (or pilots), ME/CFS or long COVID among them: an equal share per disease.
  3. A project whose summary lists its aims (or the outcomes it studies), one of them about long COVID (or the
     long-term effects of COVID-19) or ME/CFS: an equal share per listed aim, halved if that aim also covers
     something else.

  Rule 3 changed on 2026-12-04, after the totals were known: before, these projects were left out, which gave long
  COVID €23.0M and ME/CFS €8.9M (SilentFlame now adds €0.63M). The user asked for the more accurate figure in these charts. An equal share per aim is a rough guess
  of how the money was split: summaries don't give budgets per aim. (The Horizon Europe funding-vs-burden chart,
  `../horizon_europe/`, uses its own rule for all diseases alike and is not changed.)

  The EU contribution (not the partners' own money) is spread evenly over each project's days, per calendar year.
  Counted, €61.0M in all (ME/CFS €9.5M, long COVID €51.5M):

  | Project | Programme | Dates | EU contribution | Counted as |
  |---|---|---|---|---|
  | Help4ME (probiotic for ME/CFS, feasibility) | Horizon 2020, SME | 2019 | €0.05M | ME/CFS |
  | ORCHESTRA (European COVID-19 cohorts; 4 aims, one long-term consequences) | Horizon 2020 | 2020–2024 | €27.89M | 1/4 long COVID (€6.97M) |
  | EuCARE (COVID-19 cohorts; 3 aims, one hospital course and long-term follow-up) | Horizon Europe | 2021–2026 | €10.00M | 1/6 long COVID (€1.67M) |
  | END-VOC (variants; 4 aims, one long-term sequelae) | Horizon Europe | 2022–2025 | €10.50M | 1/4 long COVID (€2.62M) |
  | UNDINE (genetics of 4 outcomes: critical COVID-19, MIS-C/A, long COVID, vaccine failure) | Horizon Europe | 2022–2026 | €6.72M | 1/4 long COVID (€1.68M) |
  | HERVCOV (severe COVID-19 and its long-term complications) | Horizon Europe | 2022–2027 | €6.85M | 1/2 long COVID (€3.42M) |
  | Long Covid (prediction and management) | Horizon Europe | 2022–2026 | €6.55M | long COVID |
  | NEUROCOV (brain and cognition after COVID) | Horizon Europe | 2022–2027 | €8.38M | long COVID |
  | longCOVID-UVBtherapy (treatment trial) | ERC Proof of Concept | 2023–2026 | €0.15M | long COVID |
  | POINT (organ disease after the post-acute phase of COVID-19) | Horizon Europe | 2024–2027 | €6.69M | long COVID |
  | ID-DarkMatter-NCD (infections and 6 immune diseases) | Horizon Europe | 2024–2028 | €7.19M | 1/6 ME/CFS, 1/6 long COVID |
  | CONTESTED BIOS (autobiographies of long COVID and ME/CFS) | MSCA fellowship | 2024–2026 | €0.14M | 1/2 each |
  | DISCOVER-ME (biomarkers and classification) | Horizon Europe | 2026–2030 | €7.59M | ME/CFS |
  | SilentFlame (gut-bacteria flagellins; 2 aims, one antibodies in a panel of conditions incl. ME) | ERC Advanced Grant | 2025–2029 | €2.50M | 1/4 ME/CFS (€0.63M) |
  | NutriWell (AI nutrition; 3 pilots, one long COVID recovery) | Horizon Europe, EIC | 2026–2028 | €0.50M | 1/3 long COVID |
  | REALIGN (long COVID, with comparator post-infection conditions; added 2026-12-13) | Horizon Europe | 2027–2030 | €7.92M | long COVID |
  | RESTART (care for post-COVID and post-sepsis syndromes; added 2026-12-31) | Horizon Europe | 2027–2032 | €7.99M | 1/2 long COVID (€4.00M) |

  Left out because the disease is only a setting, an example or a test case: CoVICIS (€10.0M, variant surveillance;
  long COVID only as the setting of one reinfection question), MAHOD (€0.18M, data methods tested
  on long COVID data), AI4Deliberation (€3.0M, long COVID one topic of a deliberation pilot). Left out as networking,
  not research: BRAINN (€1.09M, a twinning network on COVID-19 and the brain) and the COST Action EUROMENE
  (2016–2020). The 2026 Horizon Europe topic on post-infection long-term conditions (HORIZON-HLTH-2026-01-DISEASE-03)
  funded five projects of about €8M each (signed November and December 2026): REALIGN and half of RESTART count above; LINGER (recurrent urinary tract
  infections), SAFEBONE (prosthetic joint infections) and REVIVE-CAP (heart disease after pneumonia) are not about
  either disease, and none of the five mentions ME/CFS. Money that EU member states spend
  themselves is not EU money and is not included, except the Dutch line.
- **Euros.** US dollars converted at the ECB's annual average rate for each year (2025's rate, 1.130, for later
  years). Not adjusted for inflation.
- **Grants budget for health research.** Eurostat's GBARD (government budget allocations for R&D, table
  `GBA_NABSFIN07`), objective "Health" (NABS07), in national currency, read 2026-12-03. This is the directed or
  project money for health research, the column `nabs07_directed_mio_pps` in `../funding/biomedical_rnd_2024.csv`;
  it leaves out medical research paid from general university funds (NABS123). Netherlands: €287M (2018), €535M
  (2021), €683M (2023), €737M (2024), €804M (2025, provisional), €612M (2026, provisional). US: $40.7bn (2018),
  $44.9bn (2021), $50.5bn (2023), $49.0bn (2024), $48.5bn (2025, provisional). Later years keep the last value.
  EU: about €2.5bn a year in 2021–2027 for health research (Horizon Europe health cluster, IHI, EDCTP3 and the health
  share of ERC and MSCA; the EU row of `../funding/biomedical_rnd_2024.csv`), kept for 2028–2030. Before 2021
  (Horizon 2020), about €2.0bn a year, an estimate from the programme totals for 2014–2020 divided by 7: the health
  challenge €7.47bn, the EU share of IMI2 €1.64bn, of EDCTP2 €0.68bn (over 10 years), and 22.6% of ERC (€13.1bn) and
  MSCA (€6.16bn). EU money for ME/CFS and long COVID was only €0.05M in 2019 and €0.15M in 2020, so the EU line sits
  at about 0 before 2021 whatever this figure is.
- **Per resident** (column `eur_per_resident` only; no chart). One population per funder, for 2024: US 340.1 million (Census, 1 July 2024), Netherlands 17.94
  million (CBS, 1 January 2024), EU27 449.2 million (Eurostat, 1 January 2024). Populations changed by less than 4%
  over the period. Dutch residents are also EU residents, so they also benefit from the EU line.
- **Later years.** The amounts charts show money for years that have passed or are under way (Netherlands and EU up
  to 2026), then, lighter and dashed, only what is already committed: the Dutch budget as planned, and the EU's
  signed grants. The US chart stops at FY2025, the latest RCDC year: NIH sets its budget each year, so a later stack
  would hold only RECOVER's plan and look like a cut (the plan is in the table, `committed_only` = 1). The share chart
  stops at 2025, the last year with funding and a grants budget for all three.

## Results

- Share of the grants budget for health research, both diseases, 2025: the Netherlands 1.5% (1.4–2.1% a year since
  2021), NIH 0.50% (0.03–0.04% before 2021, up to 0.86% in 2023, mostly RECOVER), the EU 0.31% (up to 0.37% in
  2024; 0.22% under the old rule 3).
- ME/CFS alone, 2025: the Netherlands 0.40% (0.38–0.49% a year since 2021), NIH 0.025%, the EU 0.016% (about
  0.05–0.09% in 2026–2029 with DISCOVER-ME).
- Amounts: NIH €258–400M a year in 2021–2024 and €215M in 2025 (ME/CFS €11–14M of it); the Netherlands €8–15M a year;
  the EU up to €9.4M a year (2024).
- Committed for later years: Dutch long COVID money ends in 2028, leaving the ME/CFS programme's €3.2M a year in
  2029–2030. The EU's signed long COVID grants mostly end in 2027; REALIGN and RESTART then keep about €2.8M a year for long
  COVID in 2028–2030 (RESTART runs to January 2032, so €0.9M of its half falls after the chart), and DISCOVER-ME brings about €1.9M a year for ME/CFS from mid-2026 to mid-2030. For NIH only RECOVER's $132M a year to FY2029 is known.

## Caveats

- The grants budget is not the same thing everywhere. The US figure covers all federal health R&D, not only NIH, so
  the US share is a bit lower than a share of NIH's own budget would be. NABS07 also holds the budgets of government
  research institutes, not only competitive grants. The Dutch 2026 figure is provisional and 24% below 2025; much of
  the rise in the Dutch share in 2026 comes from this lower budget, not from more PAIS money.
- A looser EU rule would give a much larger long COVID figure. A search for projects over €0.5M that mention
  COVID-19 twice and long-term effects or long COVID anywhere in their summary finds 29, with €217M of EU money since
  2020: the counted ones, COVID-19 cohort, variant and vaccine projects (ORCHESTRA €27.9M, VACCELERATE €26.5M,
  BY-COVID €12.0M, END-VOC, EuCARE, CoVICIS), and a few unrelated hits. Only the ones that name long COVID or
  long-term effects as an aim count, with a share (rule 3); how much of their money really went to long COVID is not
  known. Counting them in full would give about €85M for long COVID; leaving them out, €23.0M.
- The EU list is hand-read. Another analysis is labelling every Horizon Europe project to compare EU funding with
  disease burden; once it exists, the EU line can use its labels.

- Different kinds of figures. NIH's RCDC figures come from text mining of grants, and one grant can count in several
  categories; they are obligations per fiscal year. The Dutch figures are a budget per year, and how the money is
  spread over the years is partly arbitrary (the last Dutch long COVID round was in January 2026, and part of the
  2030 ME/CFS budget was moved earlier). The EU figures are grants spread over their dates.
- RECOVER's spending per year is not public, so both RECOVER periods are spread evenly. A different spread changes
  the shape of the US line in 2021–2029, not its total.
- Not all of this money is biomedical research. The Dutch initial ad hoc money (€16.8M) is counted generously; the
  ministry itself now uses lower figures, and little of it went to biomedical research. CONTESTED BIOS is humanities
  research; NIH's RECOVER includes large observational cohorts.
- The EU rule depends on reading project summaries. A project with long COVID as a minor part may be missed, and
  rule 3's equal shares are a guess: ORCHESTRA's share (€7.0M) alone is as large as some projects counted in full.
- Only NIH for the US: other US funders (CDC, AHRQ, Department of Defense research programmes, which have funded
  ME/CFS) are not included.
