# Trials in all registries (WHO ICTRP) vs ClinicalTrials.gov

ClinicalTrials.gov misses trials registered only in other registries (Pan African, India, China,
Iran, Australia/NZ, EU and others). WHO's ICTRP search portal combines them.

- Searches: the five ICTRP condition searches below (registration date 2019–2026, all statuses).
  Search N is saved as `raw/exportN.xml.gz`.
- `raw/export<N>.xml.gz`: the XML exports, downloaded by hand from trialsearch.who.int (the export
  button did not work for automated access). Data: WHO International Clinical Trials Registry
  Platform (ICTRP), exported 2026-11-19. ICTRP terms: attribute WHO ICTRP, show the processing date,
  no commercial use.
- `analyse_ictrp.py` → `ictrp_vs_ctgov_2021-2025.csv` (31 diseases). It also prints the adjusted
  ME/CFS shortfall table under Results. The column `ctgov_site_weighted_per_year` is the ClinicalTrials.gov
  figure used on the site (weighted trials, pulled 2026-12-17; empty for measles), for reference only.

### ICTRP searches

1. `chronic fatigue syndrome OR myalgic encephalomyelitis OR lymphatic filariasis OR cysticercosis OR neurocysticercosis OR measles OR clonorchiasis OR opisthorchiasis OR fascioliasis OR paragonimiasis OR neonatal sepsis OR ascariasis OR rheumatic heart disease OR rheumatic fever OR typhoid fever OR paratyphoid fever OR enteric fever OR hypoxic ischemic encephalopathy OR neonatal encephalopathy OR birth asphyxia OR meningitis OR cystic echinococcosis OR hydatid cyst OR pertussis OR scabies OR leprosy OR chagas disease OR dengue OR schistosomiasis OR malaria`
2. `tuberculosis OR hepatitis C OR sickle cell disease OR gout OR polycystic ovary syndrome`
3. `multiple sclerosis OR crohn disease OR amyotrophic lateral sclerosis`
4. `rheumatoid arthritis OR bipolar disorder`
5. `endometriosis OR glaucoma`

Method: interventional trials only; start year 2021–2025 (registration year if no usable start
date); a listed condition must match the same regex as the ClinicalTrials.gov counts; records that
cite an NCT number, or repeat a title already counted, are dropped as duplicates.

`ratio_all_to_ctgov` compares all registries with the ClinicalTrials.gov records *within the same
ICTRP export*, so both sides use the same search and dates. The ICTRP copy of ClinicalTrials.gov
gives somewhat fewer trials than the ClinicalTrials.gov API (different search and date fields),
so use the ratio rather than mixing the two sources.

## Results

How many more trials all registries hold than ClinicalTrials.gov (interventional, started 2021–2025):

| Disease | All registries ÷ ClinicalTrials.gov | Without ChiCTR and ITMCTR |
|---|---|---|
| Crohn's disease | 1.2× | 1.2× |
| Sickle cell disease | 1.3× | 1.3× |
| Hepatitis C | 1.4× | 1.3× |
| MS | 1.6× | 1.6× |
| ALS | 1.6× | 1.4× |
| Malaria | 1.8× | 1.8× |
| Glaucoma | 1.9× | 1.7× |
| Bipolar disorder | 2.2× | 2.0× |
| Tuberculosis | 2.4× | 1.9× |
| **ME/CFS** | **2.5×** | **1.8×** |
| Endometriosis | 2.6× | 2.3× |
| Polycystic ovary syndrome | 2.8× | 1.9× |
| Rheumatoid arthritis | 3.0× | 2.6× |
| Gout | 3.2× | 2.6× |
| Leprosy | 5.4× | 5.4× |

Median of the 18 diseases with at least 20 ClinicalTrials.gov trials: 1.9× (1.8× without the two
Chinese registries).

Common worldwide and low-income diseases gain about equally: median 2.1× for the 10 common worldwide diseases
covered, 2.0× for the 20 mainly in low-income regions (1.8× for the 8 of those with at least 20 ClinicalTrials.gov
trials). So the extra registries would move both groups up by about the same factor, and the trend lines would
shift rather than tilt. This rests on 30 of the 173 diseases; the 56 diseases added on 2026-12-17 were not
searched in ICTRP (no new exports were made).

Effect on ME/CFS (updated 2026-12-18, after the match check added research found under related terms): the trial
shortfall of all ME/CFS on the 173-disease chart (7.9× below the trend of the common worldwide diseases, 90% range
4.8–12.6; weighted trials) is scaled by (comparator ratio ÷ ME/CFS ratio), assuming the 173 diseases gain like these 30. The range is scaled the same way.

| Registries | Comparator ratio from | Comparator ratio | ME/CFS ratio | Shortfall, ClinicalTrials.gov | Shortfall, adjusted (90% range) |
|---|---|---|---|---|---|
| All registries | median of 18 diseases with ≥20 ClinicalTrials.gov trials | 1.89 | 2.49 | 7.9× | **6.0×** (3.6–9.6) |
| All registries | median of the 6 original comparators covered | 1.91 | 2.49 | 7.9× | 6.0× (3.7–9.7) |
| Without ChiCTR and ITMCTR | median of 18 diseases with ≥20 ClinicalTrials.gov trials | 1.76 | 1.77 | 7.9× | **7.8×** (4.8–12.5) |
| Without ChiCTR and ITMCTR | median of the 6 original comparators covered | 1.82 | 1.77 | 7.9× | 8.1× (4.9–13.0) |

ME/CFS gains more than most diseases only because of the two Chinese registries, which hold many
traditional-medicine trials labelled "chronic fatigue syndrome". So the trial shortfall is about
6–8× whichever way it is counted, against 7.9× from ClinicalTrials.gov alone. (On 2026-12-17, before the match
check: 8.8× from ClinicalTrials.gov, 6.7× and 8.8× adjusted. Until 2026-12-17, against the
120-disease trend with unweighted trials: 7.7× from ClinicalTrials.gov, 5.8× and 7.7× adjusted.)

## Caveats

- Some matches are off-target: a trial whose condition list mentions the disease but which is about
  something else (for ME/CFS: a cancer fatigue study, a POTS prevalence study). Not hand-cleaned.
- For ME/CFS, 28 of the 58 extra trials are Chinese traditional-medicine trials (tuina,
  moxibustion, tai chi, herbal formulas) labelled "chronic fatigue syndrome". Diagnostic criteria
  in these trials are often unclear.
- Duplicates filed in two registries with different titles and no cross-reference are still counted twice.

## Diagnostic criteria in ME/CFS trials

`mecfs_trial_criteria.csv`: every interventional "ME/CFS" trial (start 2021–2025) counted above,
classified by the inclusion criteria (automatic tagging, then corrected by hand after reading each
entry). Unique trials (duplicates across registries removed):

| Criteria | ClinicalTrials.gov | Other registries | Chinese registries |
|---|---|---|---|
| PEM required (CCC, ICC, IOM 2015, NICE 2021) | 23 | 10 | 1 |
| Fukuda / CDC (PEM optional) | 3 | 0 | 6 |
| Oxford (fatigue only) | 1 | 0 | 0 |
| Other definition (questionnaire, bodily distress) | 2 | 1 | 0 |
| ME/CFS diagnosis, criteria not named | 9 | 6 | 20 |
| Not public yet | 0 | 1 | 0 |
| Not an ME/CFS population | 13 | 11 | 0 |
| Total | 51 | 29 | 27 |

"Not an ME/CFS population": the condition list names chronic fatigue syndrome, but the trial
enrols someone else (cancer or ICU fatigue, fibromyalgia, long COVID by WHO or NICE definitions,
POTS, tick-attributed illness, soldiers, football players). 8 Chinese-registry trials and 2 on
ClinicalTrials.gov also required a traditional Chinese medicine syndrome diagnosis.

The comparison diseases were not checked this way, so the off-target share elsewhere is unknown.

### Comparison with MS and rheumatoid arthritis

`ms_ra_trial_sample.csv`: a random sample of 60 ClinicalTrials.gov trials each for MS (of 734) and
rheumatoid arthritis (of 393), interventional, start 2021–2025 (random seed 261455), read and
classified by hand. The 51 ME/CFS trials were sorted into the same three groups (the mixed
group includes ME/CFS + fibromyalgia trials and long COVID trials that also take ME/CFS patients).

| | ME/CFS (all 51) | MS (sample of 60) | RA (sample of 60) |
|---|---|---|---|
| Mainly patients with the disease | 36 (71%) | 50 (83%) | 37 (62%) |
| Mixed population, disease one of several | 6 | 9 | 18 |
| Not the disease (healthy volunteers, other fatigue, etc.) | 9 | 1 | 5 |
| Not mainly the disease, % (95% CI) | 29% (19–43) | 17% (9–28) | 38% (27–51) |
| Named diagnostic criteria, among trials mainly in the disease | 27 of 36 (75%)¹ | 18 of 50 (36%) | 27 of 37 (73%) |

¹ 23 used criteria that require PEM; the rest Fukuda or Oxford.

ME/CFS sits between MS and RA. Off-target trials inflate the comparison diseases' counts about as
much as ME/CFS's, so removing them would not change the ME/CFS shortfall much. MS trials name their
diagnostic criteria (McDonald) less often than ME/CFS trials do; many say only "diagnosed by a
neurologist". The Chinese-registry ME/CFS trials (1 of 27 requiring PEM, 20 naming no criteria)
are the outlier, not ME/CFS trials in general.
