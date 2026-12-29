# Does FDA disease guidance bring in more company trials?

## Results (first run 2026-12-25)
**No sign that guidance brings more company trials.** In the 60 diseases that could be analysed, company-led phase 2 and 3
trials changed as much after the guidance as in similar diseases without guidance. A fall of up to about a fifth or a rise of up to
about a quarter cannot be ruled out. Whether naming an endpoint matters could not be settled.

A ratio of 1 means the same change as in the comparison diseases. "Chance" is the average of the placebo runs, where
diseases without guidance of about the same size got the guidance dates; a result only counts as an effect if it differs from that.

| Question | Planned method: ratio (95% range) | Chance | p | Corrected weights: ratio (95% range) | Chance | p |
|---|---|---|---|---|---|---|
| 1. Company trials after guidance (main test, 60 diseases) | 1.11 (0.95–1.29) | 1.04 | 0.36 | 0.97 (0.77–1.19) | 0.97 | 1.00 |
| 2. Endpoint named (44) against not named (12) | 1.05 (0.72–1.71) | 1 | 0.81 | 1.37 (0.76–3.07) | 1 | 0.25 |
| 3. Early or lab endpoint accepted (16) against not (40) | 1.23 (0.91–1.63) | 1 | 0.26 | 1.43 (1.01–2.08) | 1 | 0.15 |

With the plan's other placebo test (stand-ins of any size) p is 0.87 for question 1. For questions 2 and 3, p comes from reshuffling the labels. Without
infections, question 2 gives 0.95 (0.65–1.62), p = 0.83 (planned method).

**Corrected weights.** The planned method gives diseases with more trials after the guidance more weight, so diseases that
happened to grow count more. Even the placebo runs came out above 1. The second set of columns (`checks.py`) uses only what was
known before the guidance. This was changed after the first results were seen, so both are shown.

**How large an effect would have been seen.** With a 30% rise planted in the stand-in diseases, the corrected method found it in
92 of 100 runs. Question 2 is far weaker: only 12 diseases have guidance that names no endpoint, so even a doubling fits its range.

**Secondary results.** About 20 were looked at, so one with p below 0.05 is expected by chance. Planned method, chance and p from same-size stand-ins:

| | Ratio (95% range) | Chance | p |
|---|---|---|---|
| Phase 2 trials | 1.05 (0.90–1.21) | 1.06 | 0.96 |
| Phase 3 trials | 1.23 (0.98–1.54) | 1.03 | 0.04 |
| Companies' first trial in the disease | 1.04 (0.93–1.17) | 1.07 | 0.60 |
| Number of different companies | 1.05 (0.95–1.16) | not run | |
| Non-company trials | 1.17 (1.07–1.29) | 1.02 | 0.02 |
| Company relative to non-company trials | 0.91 (0.78–1.08) | 1.04 | 0.08 |
| Infections (18) against other diseases (42) | 1.13 (0.81–1.58) | 1 | 0.51 |
| First-ever guidance (44) against new guidance after 8+ years (16) | 1.47 (1.01–2.14) | 1 | 0.04 |

- First-ever guidance: the difference shrinks to 1.31 (0.87–1.97), p = 0.20, with the corrected weights. First-ever guidance on its own is
  then 1.04 (0.77–1.35) against 0.99 by chance.
- Non-company trials did rise more than in the comparison diseases, also with the corrected weights (1.10 against 0.95 by chance,
  p = 0.01). This was a check, not a question of the study. One reading is that interest in the field was growing anyway and companies
  did not follow; it needs a test of its own.
- Before the guidance the guided diseases did not run ahead of the others (`around_guidance.png`).

**Robustness (question 1, planned method).** 5 nearest comparisons 1.12, 20 nearest 1.16, no 12-month gap 1.08, guidance up to 2021 1.09,
without infections 1.08, Poisson model 1.02; all ranges include 1. Leaving out one disease at a time gives 1.08 to 1.14. Two versions are above 1: all
comparison diseases without matching, 1.31 (1.14–1.53), and first-ever guidance only, 1.24 (1.06–1.45); neither has its own placebo
test, and both carry the upward pull of the planned weights. Counting only trials with a US site (55 diseases, corrected weights): 0.91
(0.71–1.13) against 0.97 by chance, p = 0.52. A separate recomputation in other code matched all 60 diseases.

**Do trials use the endpoint the guidance names?** Among company trials the share with the named endpoint went from 41% to 49% (average over 40
analysed diseases with at least 3 trials on each side; odds ratio 1.48, 1.05–2.11, and 1.46, 1.03–2.01, with three smaller diseases added). Without
hepatitis C it is 1.25 (0.98–1.61). Hepatitis C should be left out: cure at 12 weeks came in with a later version of its guidance than the 2010
draft used here. Non-company trials barely changed (1.04, 0.88–1.30), but where both can be compared (33 diseases) companies did not
change more (0.97, 0.68–1.38). So uptake is possible, not shown.

**The smallest diseases.** 12 diseases had fewer than 5 company trials in the five years before, too few for the main test. The 11 with at least
one went from 24 to 40 company trials; diseases without guidance that started equally small would have given 26 (95% of draws 9–49), p = 0.15. They vary: HIV
prevention 1 → 10, Helicobacter pylori 3 → 7, haemorrhoids 2 → 5, ME/CFS 3 → 0, nonallergic rhinitis 1 → 0.

**A known case.** Hwang et al. 2017 found 31% fewer diabetes drugs entering phase 2 after the FDA's 2008 heart-safety guidance. This method gives 0.82 (0.60–1.13)
for phase 2 trials: the same direction, too uncertain to confirm it. A single disease is hard to judge this way.

**Three groups (on the page, `endpoints_interactive.html`).** Each disease in one group, corrected weights: early or lab endpoint accepted 1.26 (1.02–1.56, 16
diseases), another endpoint named 0.96 (0.74–1.25, 29), no endpoint named 0.71 (0.29–1.25, 11). Four diseases without an available text are left out.
The first range just excludes 1, but the test that matters here is the difference from the other diseases, p = 0.15 (table above). Duchenne muscular dystrophy
counts as early: its guidance names no single endpoint but allows a lab measure.

### What this cannot show
- This is not an experiment. The FDA picks diseases for reasons that can also move trials. Matching and placebo runs help, but do not remove that.
- Companies often know the FDA's view before the guidance, from meetings and workshops. An effect that came earlier would be missed.
- The comparison diseases are free of FDA guidance, not of all guidance. Some, such as schizophrenia and Parkinson's disease, have guidelines from
  the European Medicines Agency. If those attract companies too, the effect of FDA guidance would look smaller than it is.
- It counts trials, not money, success or speed. Guidance could make trials better or approval faster without more trials.
- Endpoints were coded by one reader (an AI), without a second check, from the versions online in December 2026. Earlier drafts could not be opened.
- Guidance can cover one part of a disease (breast cancer before surgery) while all trials of the disease are counted, which waters down an effect.
- Guided diseases are found by words in the title and conditions, comparison diseases by ClinicalTrials.gov's MeSH terms.
- Trials before about 2008 were registered less completely, and recent windows are shorter than five years.

### Departures from the plan
- Influenza (2009) and acne vulgaris (2018) meet the listing rules but were left out by mistake. This was noticed before the first run and not
  repaired in time. With both added (62 diseases) the main result is 1.09 (0.90–1.27), or 0.96 (0.76–1.18) against 0.97 by chance with the corrected weights, p = 0.89.
  On its own influenza is 3.28 and acne 0.18; the 2009 pandemic explains part of the first. Mpox (2023) was also missed; it has 0 company trials before, too few for the main test.
- `checks.py` and `more_checks.py` were written after the first results were seen.

### Files
`fetch.py` (trials, into `cache/`, not committed) → `analyse.py` (`results.json`, `per_disease.csv`) → `checks.py`, `more_checks.py` → `plot.py`; `endpoints_interactive.html` draws the dots on
https://data.howtosolveadisease.org/fda-guidance.html.

`guidance.csv`: `date` = Federal Register date of the first public version; `prior` = year of older guidance, if any; `specific` = 1 if for at least one covered use the text names a
primary endpoint a sponsor could copy (a measure plus a cut-off, definition or timing), 0 if it leaves the measure open, blank if the text was not available; `early` = 1 if a lab,
imaging, tissue or tumour-response measure can by itself support approval, including accelerated approval; `match`, `exclude` = search terms for conditions and title; `endpoint` = search
terms for the primary outcome. Early Alzheimer's is coded on its 2013 draft (Yu et al. 2022).

`per_disease.csv`: `company_pre`, `company_post` = company trials in the windows; `ratio`, `lo`, `hi` = change relative to the comparison diseases (planned
method) with its 95% range; `noncompany_ratio` = the same for other sponsors; `endpoint_pre`, `endpoint_post` = company trials with the named endpoint / trials with a stated primary outcome; `comparisons` = the 10 matched diseases.

Below this line is the plan, committed on 2026-12-25 before any trial data were fetched. Its last section was added before the first run.

---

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
