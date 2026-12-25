# Does FDA disease guidance bring in more company trials?

**Question.** When the FDA publishes guidance on how to develop drugs for a disease, do companies start more trials in
that disease afterwards? Is the change larger when the guidance names a primary endpoint a company could copy?

## Plan (written on 2026-12-25, before any trial data were fetched; commit history shows the order)

**Guidance (`guidance.csv`).** Found through FDA's guidance search file and all 7,191 FDA Federal Register notices since
1994 that mention guidance, so documents that were later withdrawn or replaced count too. The event date is the Federal
Register date of the first public version. Included: guidance on showing that a drug works for one disease or indication,
first published 2009-01-01 to 2023-09-30 (trial registration is poor before 2006; every event needs 3 years before and 3
after). An earlier guidance on the same disease within 8 years rules an event out; an older one is noted in `prior`.
One event per disease (the first). Left out: documents about several diseases at once (neglected tropical diseases, pain,
minimal residual disease in blood cancers), about a subgroup of a disease that already has an event (male and premenopausal
breast cancer, hormone injections in prostate cancer), children only (reflux, Gaucher, partial seizures), animal-rule
diseases (anthrax, smallpox, radiation), biomarker qualification not used as an endpoint (kidney volume in ADPKD),
combinations of approved drugs (hypertension), COVID-19 (no years before), vaccines, and devices.

**Coding.** `specific` and `early` were coded by one reader (Claude) from the guidance texts before any trial counts were
seen; the rules are in the data dictionary below. There was no second reader.

**Trials.** ClinicalTrials.gov: interventional, phase 1/2, 2, 2/3 or 3, with a drug, biological or genetic intervention,
start date 2006-01 to 2026-09. Outcome: number started per month with a company as lead sponsor.

**Comparison diseases.** Every MeSH condition term that ClinicalTrials.gov gives to trials, except terms where 25% or more
of the company trials also belong to a disease that ever had FDA guidance (any year), and general terms that aren't a
disease (list in the script, made from the names only).

**Main analysis.** For each guided disease: company trial starts in months 12-71 after the date against the 60 months
before (at least 36; at least 5 trials), divided by the same ratio for its 10 nearest comparison diseases. "Nearest" is by
the level and the trend of company trials in the years before, because the FDA may write guidance for fields that are
already growing. The first 12 months are left out as a transition: trials starting then were planned earlier. Results are
pooled on the log scale with a random-effects model, one vote per disease weighted by precision. The 95% range is a
bootstrap over diseases. The p-value comes from placebo runs: the same number of comparison diseases, given the real dates
at random, go through the whole pipeline 1,000 times (seed 680415024, drawn at random).

**Questions, in order.**
1. Do company trials change after guidance? (main)
2. Is the change larger with a named endpoint (`specific` 1 vs 0)?
3. Is it larger where an early or lab endpoint is accepted (`early` 1 vs 0)?

**Secondary.** Year-by-year pattern from 5 years before to 5 after; phase 2 and phase 3 apart; number of different
companies; companies new to the disease; non-company trials as a check (FDA guidance should matter less for them) and
company relative to non-company trials; first-ever guidance vs a new one after 8+ years; and whether trials start using the
named endpoint.

**Robustness.** 5 and 20 nearest; all comparison diseases without matching; no transition gap; guidance up to 2021 only;
without infections; leaving out one disease at a time; a Poisson model, which counts large diseases more.

**What would count as an answer.** Only question 1 is the main test. Everything else is a clue, whatever its p-value.
All results are reported, including null ones, with the smallest effect the study could have detected.

## Changes after the plan, before any result was seen
- Four disease filters were corrected after reading sample trial titles, without dates ("lyme" matched "polymerase"; "non
  muscle" with a space was missed; rabies was mostly vaccine trials).
- Vaccine trials are left out everywhere (title contains "vaccin" or "immunogenic"), as the guidance list has no vaccines.
- "General terms" also covers every MeSH term with 8 or more narrower terms under it in these trials.
- A second placebo test picks stand-in diseases of the same size as the guided ones; the plan had only the random pick.
