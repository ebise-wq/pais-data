# UK government research funding vs disease burden (in progress)

Question: how much do the UK government's research funders put into each disease, compared with how much harm it does?
Planned as a third funder in the chart of `../nih_funding/`, next to NIH and Horizon Europe.
Status on 2026-12-29: data downloaded and checked. No project is labelled yet, so there is no result and no chart.

## Sources

| Source | What it gives | Used |
|---|---|---|
| UKRI, Gateway to Research bulk file (built 3 December 2026) | All 193,874 awards since 2006, with abstract and amount | yes |
| NIHR Open Data, "Research and Training Awards" (29 October 2026) | 11,385 awards, with abstract and amount | yes |
| NIHR Open Data, HRCS health categories | NIHR's own broad health category per award | as a check |
| Government grants register 2024 to 2025 | Repeats the UKRI grants, without abstracts | no |

Both used sources are open without a key. Nothing has to be downloaded by hand.

## Files

- `fetch.py`: downloads both sources into `cache/<pull date>/` (git-ignored).
- `projects.py`: one list of all awards, with the money that falls in 2021-2025, a medical word filter and a check for
  the same title in both databases.
- `name_screen.py`: counts the projects that name one of the diseases (a test of step 3).

## What the data look like (money falling in 2021-2025)

| | Awards | Amount |
|---|---|---|
| UKRI, all subjects | 55,442 | £26.8bn |
| UKRI, with a medical word | 25,970 | £15.0bn |
| NIHR | 6,314 | £2.8bn |
| Both, naming one of the diseases | 15,670 | £7.2bn |

The medical filter is broad (it keeps "diagnos" and "therap" in engineering projects), so £15.0bn is not health research spending.

## Plan (choices proposed before any project is labelled)

1. Money: spread each award evenly over its duration and count the part in 2021-2025, the years of the papers chart.
   Counting awards by start date would drop everything that began in 2020 or earlier, however long it runs. Horizon
   Europe counts whole projects by signing date, so amounts can't be compared directly between the two.
2. Double counting: a jointly funded project can be in both databases. 19 UKRI awards have the same title as an NIHR
   award (UKRI side £9M), many of them on COVID-19 or long COVID. For several, the NIHR amount is about twice the
   UKRI amount, so it looks like the full budget. Count each project once, after checking each pair by hand. Joint
   projects with different titles would be missed; check the large ones and all ME/CFS and long COVID projects.
   Transferred grants (/1 and /2) have separate amounts and follow each other in the 10 pairs looked at; check the rest.
3. Screen: read only projects that name a disease on the site. Test it on a random sample of projects it drops.
4. Labels: the rule in `../horizon_europe/labelling_rule.md`, unchanged, but with all 173 diseases plus ME/CFS and
   long COVID. Compare a sample with a second reading before the full run.
5. Checks: compare the labels with NIHR's own health categories; reread every ME/CFS and long COVID project and the
   30 largest labelled projects.
6. Burden: UK DALYs by default and a switch to global DALYs. Both are in the repo. 20 diseases have almost no burden
   in the UK (under 20 DALYs, e.g. malaria, dengue, measles), so they can show only in the global view.
7. Chart: `analyse.py` with the trend code of `../nih_funding/analyse.py`, then an entry in `FUNDERS`.

## Not covered

- NIHR's infrastructure (such as Biomedical Research Centres) and its research delivery network: not in the awards data.
- Research England's block grants to universities: not in Gateway to Research, and not tied to diseases.
- Money spent directly by the governments of Scotland, Wales and Northern Ireland, and by other departments.
- Studentships have no amount of their own; the training grants that pay for them don't name a disease.
- Charities (Wellcome, Cancer Research UK, British Heart Foundation) are not government. They pay for much UK disease
  research, so this will not show all UK funding. Cancer and heart disease may look less funded than they are.
