# Disability weights

The disability weights of the Global Burden of Disease study (GBD) for the 173 diseases on the site, with ME/CFS and long
COVID added. A weight runs from 0 (full health) to 1 (as bad as death). Years lived with disability (YLDs) = people × weight.

Page: https://data.howtosolveadisease.org/disability-weights.html

## Files
- `build.py`: downloads the two appendices (about 270 MB, into `cache/`), reads the tables and writes both CSVs.
  `--check` prints which health states were matched to each disease.
- `disability_weights_gbd2021.csv`: one row per disease. `state_ids` points to the rows of the next file.
- `health_states_gbd2021.csv`: one row per health state, with its weight, 95% range and survey description.
- `weights_interactive.html`: the list on the page.

## Source
GBD 2021 Diseases and Injuries Collaborators, Lancet 2024; 403: 2133–61, doi 10.1016/S0140-6736(24)00757-8 (CC BY), from the
open PMC copy (PMC11122111). Appendix 1, Table S6 (2,257 sequelae with health state, description and weight). Appendix 2,
Tables 4 and 26 (people living with each cause and YLDs, world, all ages, both sexes, 2021).

## Method
- **States.** Each disease was matched to its sequelae by name (`SEQ` in `build.py`). States without symptoms (weight 0) are
  flagged, not listed. Combined states (such as a disease state plus anaemia or heart failure) are left out, unless a disease
  has no single state or its main states are combinations (`COMBO`: pre-eclampsia, acute pancreatitis, sickle cell disease,
  iodine deficiency, cleft lip & palate, malnutrition).
- **Average patient** = YLDs ÷ people living with the disease. GBD lowers YLDs for people with several diseases at once, so
  this is slightly below the plain average of the weights: appendicitis has one weight, 0.324, and an average of 0.314.
- **Check.** The averages come from other tables than the weights. None is above the heaviest state of its disease, except
  congenital heart disease (0.066 against 0.061), where the left-out combinations are heavier.
- **Exceptions.** Tuberculosis: active disease only (GBD's total includes latent infection). Ulcerative colitis and Crohn's
  disease share one average (GBD 2021 has one cause). Cysticercosis is counted as epilepsy and gets those weights. Aortic
  aneurysm has no weight.
- **ME/CFS and long COVID are assumed, not measured** (marked so on the page). GBD has no weight for ME/CFS. The four levels and the average (CCC criteria) come from Rozendal,
  2026. ME/CFS burden model (https://data.howtosolveadisease.org/global-burden.html); `build.py` reads the newest model output.
  The long COVID average is from the same model; its states are GBD's.

## Caveats
- The site's burden numbers are GBD 2023; these weights and averages are GBD 2021. IHME's own site refuses automated downloads,
  and we found no public GBD 2023 table by disease.
- WHO's methods paper for its 2023 estimates (Annex Table C) lists "GBD 2023" weights, identical to those it lists for GBD 2021.
  It was not used: some rows differ from IHME's own appendix (blindness 0.338 against 0.187; mastectomy 0.083 against 0.036; the
  weights for HIV with and without treatment are swapped).
- GBD gives epilepsy that follows another disease (such as meningitis) no weight in Table S6, so it is missing from those lists.
- The average includes people without symptoms, so it depends on how widely GBD defines the disease. Fatty liver disease and
  hepatitis B and C are close to 0 for that reason.
- The ME/CFS weights are borrowed from other conditions, not measured, and are not fully comparable with the GBD averages.
