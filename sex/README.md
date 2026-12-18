# Research volume vs which sex a disease mostly affects

Question: once burden (DALYs) is taken into account, do diseases that mostly affect women get fewer
papers or trials than diseases that mostly affect men? Uses the 173 diseases of the site's papers and
trials charts (`../expanded/`, since 2026-12-17; until then the first 120): papers and ClinicalTrials.gov
trials per year, 2021–2025 (trials weighted by how much a trial is about the disease); GBD 2023 DALYs.

## Files

- `sex_labels.csv`: female share of cases for each disease, a confidence rating, and a one-line basis.
  **Coded by hand from standard epidemiology, not taken from a dataset.** The 56 diseases added on
  2026-12-17 were coded the same way, as best guesses. See caveats.
- `analyse_sex.py` → `sex_results_2021-2025.csv`, `sex_by_disease_2021-2025.csv` and `sex_interactive.json`.
  `sex_results` holds every model, robustness check and sex-class average in one table. Its `table`
  column says which: `model`, `robustness` or `sex class`. `multiplier` is the effect per +10 pp
  female (or, for `sex class`, the geometric mean of actual ÷ trend with a 95% t interval), with `ci_low`–`ci_high`.
  `sex_by_disease` has, per disease, papers and trials ÷ the trend, against the site's default trend (as on
  the 173-disease page: common worldwide diseases against the trend of the common worldwide diseases, the
  diseases mainly in low-income regions against the trend of all 173). Inputs come from
  `../expanded/burden_interactive_2021-2025.json`, so the numbers match that page.
- `sex_interactive.html` (the page's charts, data `sex_interactive.json`): a scatter plot of female share
  against research ÷ trend, with the fitted line (a straight fit of log10 ratio on female share, the
  diseases that are not sex-specific, 95% band), and the five sex groups as strips with their averages.
  Tap a dot for its basis. ME/CFS (about 70% women) and long COVID (about 62%) are shown but are in no model.
- `plot_sex.py` made the earlier PNG charts (`sex_scatter.png`, `sex_groups.png`, 120 diseases); they are kept
  as earlier versions. It reads columns the current analysis no longer writes.

Run from the repo root: `python3 -I sex/analyse_sex.py`, then rebuild the page.
Needs pandas, numpy, scipy, statsmodels.

## Classes

Female-specific (≥95% female, n=15, includes breast cancer at 99%), female-dominant (≥60%, n=22),
balanced (n=95), male-dominant (≤40%, n=41), male-specific (n=3: prostate cancer, testicular cancer, BPH).
Pneumoconiosis (8% women) is male-dominant: it is occupational, not sex-specific.

## Methods

- Outcome: log10 papers (or trials) per year. Every main model adjusts for log10 DALYs, because
  research volume tracks burden.
- Main exposure: female share of cases as a continuous variable, in the 158 diseases that are not
  sex-specific (157 for trials: measles has no trials figure). Effects are reported as a multiplier on
  papers or trials per +10 percentage points female. OLS with HC3 (heteroskedasticity-robust) standard errors.
- Second model adds disease group (cancer, other NCD, infectious, NTD, maternal/neonatal, nutritional). Group is
  partly a confounder (NTDs are poor-country diseases) and partly could be on the path, so both are shown.
  A third adds whether a disease is mainly in low-income regions (added 2026-12-17).
- Also: the five classes as categories (all diseases, balanced as reference); female-dominant minus
  male-dominant directly; negative binomial on 5-year counts; permutation tests (10,000 shuffles,
  within group for the group model); Huber robust regression; unweighted trial counts; only the first 120
  or only the 56 added diseases; only common worldwide diseases; dropping each group; dropping the 13
  originally hand-picked comparators; only high-confidence labels; and 2,000 runs with random error added to
  each female share (SD 0.03 / 0.07 / 0.12 for high / medium / low confidence). Same seed as before (88774815).

## Results (173 diseases, 2026-12-18)

Since 2026-12-18 the counts include research found under related terms (all three sampling rounds), and hypertensive heart disease, SIDS
and pressure ulcers are left out (see `expanded/README.md`, "Match check"). So there are 173 diseases, 155
of them neither women-only nor men-only (154 with trials).

| Outcome | Model | Multiplier per +10 pp female | 95% CI | p | Permutation p |
|---|---|---|---|---|---|
| Papers | DALYs | 1.01 | 0.89–1.15 | 0.89 | 0.90 |
| Papers | DALYs + group | 1.13 | 1.00–1.27 | 0.045 | 0.063 |
| Papers | DALYs + low-income | 1.01 | 0.89–1.15 | 0.83 | |
| Trials | DALYs | 1.03 | 0.86–1.22 | 0.78 | 0.80 |
| Trials | DALYs + group | 1.19 | 1.01–1.40 | 0.042 | 0.036 |
| Trials | DALYs + low-income | 1.03 | 0.87–1.22 | 0.73 | |

Female-dominant vs male-dominant (DALYs adjusted): papers 0.96× (0.53–1.74), trials 1.06× (0.49–2.34).

Adjusted only for burden, there is still no link: both estimates are close to 1. Within disease groups,
diseases with more women get somewhat more trials (1.19× per 10 pp, p = 0.04) and papers (1.13×, p = 0.045;
permutation p = 0.063). With four main tests, neither passes a Bonferroni bar (0.0125), so treat them as a hint. The checks pull in opposite directions by disease group: within NCDs, more women goes with more
research (papers 1.19×, 1.02–1.39; trials 1.31×, 1.07–1.61), and without NCDs with less (papers 0.78×,
0.62–0.99; trials 0.71×, 0.55–0.92). Cancers only: papers 1.19× (1.06–1.34). None of the other checks
reaches p < 0.05.

Robustness (papers, DALYs model): first 120 only 1.00 (0.86–1.17), the 56 added only 0.98 (0.81–1.19),
common worldwide only 1.04, high-confidence labels only 1.08, Huber 1.01, NB 1.07, without the original 13
0.97. Trials: between 0.97 and 1.17 in all but the NCD checks above. Label noise: median 1.01 (papers) and
1.02 (trials). All numbers are in `sex_results_2021-2025.csv`.

Group averages, actual ÷ trend (geometric mean, 95% interval; the trend is the site's default, so most
groups sit a little below 1):

| Group | n | Papers | Trials |
|---|---|---|---|
| Women only | 15 | 0.81 (0.44–1.50) | 0.98 (0.54–1.78) |
| Mostly women | 22 | 0.76 (0.45–1.27) | 0.65 (0.35–1.19) |
| Balanced | 93 (92 trials) | 0.80 (0.64–1.00) | 0.73 (0.56–0.96) |
| Mostly men | 40 | 0.81 (0.61–1.07) | 0.62 (0.38–0.99) |
| Men only | 3 | 1.04 (0.09–11.5) | 1.27 (0.08–20) |

Far from the trend in both directions, by group (papers ÷ trend):
- Women only: below, premenstrual syndrome (0.06), maternal sepsis (0.18), obstructed labour (0.26);
  above, breast cancer (4.1), polycystic ovary syndrome (2.6), ovarian cancer (1.7).
- Mostly women: below, iodine deficiency (0.11), tension-type headache (0.13), iron deficiency (0.20),
  urticaria (0.24); above, MS (4.8), infertility (4.6), thyroid cancer (3.2), dementia (2.6), RA (2.4).
- Mostly men: below, conduct disorder (0.14), tetanus (0.21), acute glomerulonephritis (0.22), G6PD deficiency
  (0.22), lymphatic filariasis (0.22); above, leprosy (5.3), liver cancer (3.0), lung cancer (2.4).

ME/CFS and long COVID (not in any model or average; against the same trend as on the 173-disease page):

| | Women (rough) | Papers ÷ trend | Trials ÷ trend |
|---|---|---|---|
| All ME/CFS | about 70% | 0.07 | 0.13 |
| Long COVID, incl. post-COVID ME | about 62% | 0.56 | 1.08 |

## Earlier results (176 diseases, 2026-12-17)

| Outcome | Model | Multiplier per +10 pp female | 95% CI | p | Permutation p |
|---|---|---|---|---|---|
| Papers | DALYs | 1.02 | 0.88–1.18 | 0.83 | 0.84 |
| Papers | DALYs + group | 1.13 | 0.98–1.31 | 0.10 | 0.10 |
| Papers | DALYs + low-income | 1.02 | 0.88–1.19 | 0.79 | |
| Trials | DALYs | 1.07 | 0.90–1.29 | 0.43 | 0.49 |
| Trials | DALYs + group | 1.23 | 1.03–1.47 | 0.023 | 0.022 |
| Trials | DALYs + low-income | 1.08 | 0.90–1.29 | 0.41 | |

Female-dominant vs male-dominant (DALYs adjusted): papers 0.91× (0.45–1.84), trials 1.29× (0.59–2.83).

**No link with burden alone.** Adjusted only for burden, both estimates are close to 1 and the intervals
rule out effects beyond about −12% / +29% per 10 pp. Within disease groups, diseases with more women
get somewhat **more** trials (1.23× per 10 pp, p = 0.02) and perhaps more papers (1.13×, p = 0.10). With four
main tests, the trials result would not pass a Bonferroni bar (0.0125), so treat it as a hint. It is not
just the five substance use disorders added on 2026-12-17 (all male-dominant NCDs far below the trend):
dropping them leaves trials at 1.23× (1.01–1.50) and papers at 1.08× (0.93–1.25) (checked after seeing the
results). In the robustness checks, NCDs only give 1.30× trials (1.05–1.62) and cancers only 1.34× papers
(1.03–1.73); none of the other checks reaches p < 0.05.

Robustness (papers, DALYs model): first 120 only 0.94 (0.79–1.11), the 56 added only 1.10 (0.88–1.37),
common worldwide only 1.06, high-confidence labels only 1.10, Huber 1.02, NB 1.05, without the original 13
0.97. Trials: all between 1.01 and 1.18 except NCDs only (1.30) and without NCDs (0.81), none of the latter
significant. Label noise: median 1.01 (papers) and 1.05 (trials).

Group averages, actual ÷ trend (geometric mean, 95% interval; the trend is the site's default, so most
groups sit a little below 1):

| Group | n | Papers | Trials |
|---|---|---|---|
| Women only | 15 | 0.96 (0.52–1.78) | 1.11 (0.61–2.02) |
| Mostly women | 22 | 0.68 (0.37–1.23) | 0.70 (0.38–1.27) |
| Balanced | 95 (94 trials) | 0.85 (0.67–1.07) | 0.75 (0.56–1.00) |
| Mostly men | 41 | 0.75 (0.52–1.09) | 0.55 (0.34–0.89) |
| Men only | 3 | 1.14 (0.09–15) | 1.44 (0.08–27) |

Far from the trend in both directions, by group (papers ÷ trend):
- Women only: below, premenstrual syndrome (0.08), maternal sepsis (0.20), obstructed labour (0.31);
  above, breast cancer (5.6), polycystic ovary syndrome (3.2), ovarian cancer (2.2).
- Mostly women: below, tension-type headache (0.05), rheumatic heart disease (0.13), iodine deficiency (0.14),
  iron deficiency (0.20), anxiety (0.22); above, MS (6.0), infertility (4.7), thyroid cancer (3.5), dementia (3.2), RA (3.0).
- Mostly men: below, conduct disorder (0.06), SIDS (0.07), acute glomerulonephritis (0.11), cocaine and
  amphetamine use disorders (0.13, 0.14); above, leprosy (5.5), liver cancer (4.0), lung cancer (3.3).

ME/CFS and long COVID (not in any model or average; against the same trend as on the 176-disease page):

| | Women (rough) | Papers ÷ trend | Trials ÷ trend |
|---|---|---|---|
| All ME/CFS | about 70% | 0.10 | 0.11 |
| Long COVID, incl. post-COVID ME | about 62% | 0.56 | 1.23 |

## Earlier results (120 diseases, until 2026-12-17)

| Outcome | Model | Multiplier per +10 pp female | 95% CI | p | Permutation p |
|---|---|---|---|---|---|
| Papers | DALYs | 0.94 | 0.79–1.11 | 0.45 | 0.48 |
| Papers | DALYs + group | 0.98 | 0.84–1.14 | 0.80 | 0.78 |
| Trials | DALYs | 0.99 | 0.81–1.21 | 0.92 | 0.93 |
| Trials | DALYs + group | 1.04 | 0.89–1.22 | 0.65 | 0.64 |

Female-dominant vs male-dominant (DALYs adjusted): papers 0.76× (0.36–1.60), trials 1.09× (0.47–2.53).

**No detectable association.** Point estimates are close to 1 in every model. The intervals rule out
large effects per 10 pp (beyond about −20% / +20%), but the class contrasts are wide: a 2× gap between
female-dominant and male-dominant diseases cannot be ruled out with 15 and 26 diseases.

Robustness (papers, DALYs model): cleaned counts 0.94; without the original 13 comparators 0.87
(0.73–1.05, p=0.14); only high-confidence labels 0.98; Huber 0.93; NB 1.00. Trials: all between 0.91
and 1.15, none significant. The original 13 included well-funded female-leaning diseases (MS, RA,
endometriosis), so dropping them tilts papers slightly toward fewer for female diseases, but not significantly.

Sex-specific female conditions sit *above* the trend on trials (2.9×, p=0.001, all 120, DALYs
only). That disappears when disease group is added (1.3×, p=0.40): it comes from breast, ovarian and
cervical cancer, and cancers in general sit high. Maternal hemorrhage sits low (0.38× on papers).

Female-dominant diseases are split. Far above trend: MS, depression, dementia, RA, thyroid cancer.
Far below: rheumatic heart disease (0.10×), trachoma, genital herpes, anxiety, urticaria, gallstones,
migraine. The low ones are mostly poor-country, non-fatal or "common" conditions, which also describes
many low balanced and male-dominant diseases.

## Caveats

- **Labels are hand-coded approximations.** They reflect typical published sex ratios of cases
  (prevalence or incidence), not GBD sex-specific DALYs. 56 of 173 are rated low confidence, mostly
  infections with roughly equal ratios. Two of the added labels are judgement calls: infertility (GBD's
  female and male infertility together, coded 62% women) and G6PD deficiency (X-linked, coded 30%). The label-noise test says modest errors don't change the result,
  but a systematic bias in the labels would not be caught. A better version would use GBD 2023 DALYs
  by sex (the GBD Results tool, sex = Male and Female, same causes) and define female share of DALYs.
- **Range is narrow.** Outside sex-specific conditions, only 22 diseases are ≥60% female and
  only trichomoniasis is above 75%. Most of the variation is between 40% and 60%, which limits power.
- **DALYs are the yardstick.** If disability weights undervalue conditions common in women (often
  non-fatal, chronic), the adjustment itself hides a bias. This analysis cannot test that.
- ME/CFS and long COVID are not used in any model or group average. The charts show them against the
  same trend as the 173-disease page (burden from [Rozendal, 2026. ME/CFS burden model.](https://data.howtosolveadisease.org/global-burden.html)).
  Their female shares (about 70% and 62%) are approximations.
- Observational; the diseases are the named GBD causes with a workable search (see `../expanded/README.md`). Many other things differ between diseases.
- Same count caveats as `../expanded/README.md` (title searches, ClinicalTrials.gov only).
