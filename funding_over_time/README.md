# ME/CFS and long COVID research funding over time: US, Netherlands, EU

Question: how much dedicated public research money went to ME/CFS and long COVID each year, from the US National
Institutes of Health (NIH), the Dutch government (through ZonMw) and the European Union? Per resident and in total,
2018–2030, including money already committed for later years.

## Files

- `fetch_eu.py` → `eu_projects_2026-12-03.csv`: the EU projects counted, from CORDIS (Horizon Europe, Horizon 2020,
  FP7), with dates, EU contribution and the share given to ME/CFS and to long COVID. CORDIS's project tables
  (about 125 MB) are kept in `cache/`, which git ignores.
- `nl_pais_budget.csv`: the Dutch PAIS budget per year, in € million, as compiled by the user (based on
  https://x.com/riendebock/status/1982185734053274033, with footnotes in Dutch). Input only.
- `analyse.py` → `funding_by_year_2018-2030.csv` and the charts. One row per year, funder (`us`, `nl`, `eu`) and
  disease (`mecfs`, `long_covid`): amount in its own currency (US$ or € million), € million, € per resident,
  `committed_only` (1 = a later year, only money already committed) and `basis`.
- Charts: `per_resident_*.png` and `total_*.png`, each for `both`, `mecfs` and `long_covid`; copies on solid green
  in `solid/`, landscape copies in `wide/` (and `wide/solid/`).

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
  overhead (NIH and EU figures don't include the funder's own running costs either). Long COVID: the initial ad hoc
  money (€16.8M), the long COVID programme including PCNN (€29.5M), other (€5.7M), the PCNN extension (€2.3M) and one
  extra round (€2.8M). ME/CFS: the ME/CFS programme (€28.9M) and the Drost amendment (€4.4M). The data start in 2021,
  when this money began; earlier Dutch funding is not included.
- **EU.** Every project in CORDIS whose title, keywords or summary mentions long COVID, post-COVID, ME/CFS, chronic
  fatigue syndrome, post-viral or post-infectious conditions, read by hand. Rule, fixed before adding up amounts:
  1. Main subject long COVID or ME/CFS: counted in full.
  2. A stated list of separate diseases, ME/CFS or long COVID among them: an equal share per disease.
  3. COVID-19 projects with long-term effects as one aim among others: left out.

  The EU contribution (not the partners' own money) is spread evenly over each project's days, per calendar year.
  Counted, €25.3M in all (ME/CFS €8.9M, long COVID €16.4M):

  | Project | Programme | Dates | EU contribution | Counted as |
  |---|---|---|---|---|
  | Help4ME (probiotic for ME/CFS, feasibility) | Horizon 2020, SME | 2019 | €0.05M | ME/CFS |
  | Long Covid (prediction and management) | Horizon Europe | 2022–2026 | €6.55M | long COVID |
  | NEUROCOV (brain and cognition after COVID) | Horizon Europe | 2022–2027 | €8.38M | long COVID |
  | longCOVID-UVBtherapy (treatment trial) | ERC Proof of Concept | 2023–2026 | €0.15M | long COVID |
  | ID-DarkMatter-NCD (infections and 6 immune diseases) | Horizon Europe | 2024–2028 | €7.19M | 1/6 ME/CFS, 1/6 long COVID |
  | CONTESTED BIOS (autobiographies of long COVID and ME/CFS) | MSCA fellowship | 2024–2026 | €0.14M | 1/2 each |
  | DISCOVER-ME (biomarkers and classification) | Horizon Europe | 2026–2030 | €7.59M | ME/CFS |

  Left out under rule 3, or because the disease is only an example or a test case: HERVCOV (€6.85M, severe COVID-19
  and its complications), UNDINE (€6.72M, genetics of COVID-19 outcomes), END-VOC (€10.5M, variants), EuCARE (€10.0M,
  cohorts), CoVICIS (€10.0M, variant surveillance), BRAINN (€1.09M, a twinning network on COVID-19 and the brain),
  SilentFlame (€2.5M, ERC; gut bacteria in a panel of inflammatory and autoimmune conditions, with Crohn's and ME
  named as examples), MAHOD (€0.18M, data methods tested on long COVID data). Also not counted: the COST Action
  EUROMENE (2016–2020), which paid for networking, not research; and the 2026 Horizon Europe topic on post-infection
  long-term conditions (HORIZON-HLTH-2026-01-DISEASE-03), which has no awards yet. Money that EU member states spend
  themselves is not EU money and is not included, except the Dutch line.
- **Euros.** US dollars converted at the ECB's annual average rate for each year (2025's rate, 1.130, for later
  years). Not adjusted for inflation.
- **Per resident.** One population per funder, for 2024: US 340.1 million (Census, 1 July 2024), Netherlands 17.94
  million (CBS, 1 January 2024), EU27 449.2 million (Eurostat, 1 January 2024). Populations changed by less than 4%
  over the period. Dutch residents are also EU residents, so they also benefit from the EU line.
- **Later years.** Solid lines: money for years that have passed or are under way (NIH up to FY2025, the latest RCDC
  year; Netherlands and EU up to 2026). Dashed lines: only what is already committed. NIH sets its budget each year,
  so for 2026 on only RECOVER's plan is known; NIH's regular ME/CFS and long COVID funding will come on top. The Dutch
  budget for later years is as planned; the EU's is from signed grants.

## Results

- Both diseases, per resident: NIH rose from about €0.04 a year before 2021 to €1.18 in 2023, then fell to €0.63 in
  2025, mostly through RECOVER. The Netherlands went from €0.43 (2021) to €0.81 (2023) and €0.69 (2026). The EU stayed
  under 1 cent a year (at most €3.9M a year in total).
- ME/CFS alone, per resident: the Netherlands €0.15–0.18 a year since 2021, 3–6 times NIH's €0.03–0.04. The EU paid
  nothing for ME/CFS research until 2024; DISCOVER-ME brings about €1.9M a year from mid-2026.
- Totals: NIH €258–400M a year in 2021–2024 and €215M in 2025; the Netherlands €8–15M a year; the EU €0–4M.
- Committed for later years: Dutch long COVID money ends in 2028, leaving the ME/CFS programme's €3.2M a year
  (€0.18 per resident) in 2029–2030. For NIH only RECOVER's $132M a year to FY2029 is known.

## Caveats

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
  rule 3 leaves out COVID-19 projects that spend some of their money on long-term effects.
- Only NIH for the US: other US funders (CDC, AHRQ, Department of Defense research programmes, which have funded
  ME/CFS) are not included.
