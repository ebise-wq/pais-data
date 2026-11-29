# Biomedical or psychosomatic? Frames in ME/CFS and long COVID papers

A stratified random sample of PubMed papers, each labelled with a study type and the frame it works in.
Labels are by Claude Haiku (all papers), checked by Claude Opus on a random part labelled blind.

## Sample

Same title searches as the rest of the site (`../pubmed/queries_2026-11-08.csv`), by date added to PubMed
(`[edat]`). 100 random papers per stratum (seed 6418, from a random number generator):

- ME/CFS: 5-year periods, 1986–1990 to 2021–2025 (8 strata, 800 papers).
- Long COVID: one year at a time, 2021 to 2025, with the 56 papers from 2020 joined to 2021 (5 strata, 500 papers).

`sample.py` draws the sample. Abstracts stay in `cache/` (git-ignored); the table keeps PubMed IDs and titles.

## Codebook

Label each paper from its title, abstract and PubMed publication types only. Two labels per paper.

### Study type (what kind of paper it is)

- `epidemiological`: a defined population or cohort, with rates or associations at population level:
  prevalence, incidence, risk factors, natural history or prognosis in a cohort, health-service use, costs,
  burden, sick leave. Large surveys of patients that estimate how common something is count here.
- `biological`: measures the body: lab tests, biomarkers, immunology, virology, genetics, imaging,
  physiology (exercise tests, autonomic tests, sleep studies), animal or cell models.
- `treatment`: tests or evaluates an intervention of any kind: drugs, supplements, rehabilitation, exercise,
  pacing, CBT, other therapies. Trials, pilot studies, treatment case series, and treatment protocols.
- `clinical`: describes patients in a clinic or study sample without a population frame: symptoms,
  diagnosis, case definitions and criteria, questionnaires and scales, cognitive testing, case reports,
  comparisons with other patient groups.
- `psychological`: measures psychological traits, beliefs, personality, coping, attention, stress or mental
  health as the main subject (not as part of an intervention trial).
- `qualitative`: interviews, focus groups, patient or carer experience, stigma, access to care, education
  or attitudes of doctors.
- `review_opinion`: reviews, editorials, commentaries, letters, guidelines, news, history, conference reports.
- `other`: anything else (e.g. bibliometrics, policy).

If two fit, pick the main one. A review of treatments is `review_opinion`; a trial is `treatment`.

### Frame (what kind of illness the paper treats it as)

Label the frame the paper works in or argues for, not just the result. A study that tests whether illness
beliefs predict outcome works in a psychosomatic frame, whatever it finds, unless it concludes against it.

- `biomedical`: treats it as a physical disease. Studies or proposes biological causes or mechanisms (immune,
  viral, metabolic, mitochondrial, autonomic, vascular, neurological, endocrine), biological tests or
  treatments, or post-exertional malaise as a physiological problem. Also papers that argue against
  psychological causation.
- `psychosomatic`: treats it as wholly or mainly caused or kept going by psychological, behavioural or social
  factors. Signs: illness beliefs or perceptions, symptom focusing, catastrophising, fear-avoidance,
  deconditioning from avoiding activity, perfectionism or personality as a cause, stress as the main cause,
  somatisation, "functional somatic syndrome", "medically unexplained symptoms", "bodily distress",
  "persistent physical symptoms", "functional" disorder, nocebo or expectation effects as the explanation,
  mass hysteria, classing it as a psychiatric disorder (e.g. a form of depression). CBT or graded exercise
  meant to reverse the illness by changing beliefs, behaviour or deconditioning counts.
- `mixed`: gives real weight to both biological and psychological causes (e.g. an explicit
  biopsychosocial model with both parts doing something), or weighs the two models against each other
  without choosing.
- `neutral`: no causal frame visible: counting cases, describing symptoms, case definitions, quality of life,
  health services, costs, patient experience, without leaning either way.
- `unclear`: not enough information to tell (often title only), or the text could go either way.

Edge rules:

- Depression or anxiety studied as a comorbidity or consequence is not psychosomatic by itself. It is
  psychosomatic only if psychological factors are put forward as the cause or what keeps the illness going.
- Mental health, quality of life, employment or social impact of patients: `neutral` unless a cause is claimed.
- Pacing and energy management: `neutral`, or `biomedical` if framed around the physiology of post-exertional malaise.
- Exercise or rehabilitation without a causal claim: `neutral`. Framed around deconditioning, fear of activity or
  "graded" return to reverse it: `psychosomatic`. Warns about post-exertional malaise or harms of exercise: `biomedical`.
  (Changed after labelling, 2026-11-29, at the user's request: see "Activity as treatment" below. It replaces
  these exercise rules.)
- Graded exercise therapy (GET), or education or advice to increase activity step by step as the route to
  recovery: `psychosomatic`, even when the paper also mentions physiology (e.g. "disrupted physiological
  regulation" or deconditioning as the explanation given to patients). Exercise used only as a test to
  measure the body (e.g. immune markers after exercise) is not GET.
- CBT offered only to help people cope with a physical illness: `neutral` (or `mixed`). CBT whose aim is to
  reduce fatigue or disability, or to change illness beliefs, self-efficacy, activity patterns or symptom
  focus as the route to recovery: `psychosomatic`. Papers that study these "perpetuating factors" to design
  or tailor such CBT are `psychosomatic` too.
- When a paper shows a psychosomatic cue from the list as a cause or as the target of treatment, do not call
  it `biomedical` just because it also mentions physiology: use `psychosomatic` or `mixed`.
- Brain imaging or cognitive tests: `biomedical` if looking for brain dysfunction; `psychosomatic` if
  framed as attention to symptoms, expectation or emotional processing as the cause.
- Risk factor studies: by the risk factors in focus. Mainly psychological factors (personality, stress,
  prior mental illness, worry, belief in infection): `psychosomatic`. Mainly biological (viral load,
  vaccination, inflammation, comorbid physical disease): `biomedical`. A broad mix with no emphasis: `neutral`.
- Supplements, diet, drugs, immune or antiviral treatment: `biomedical`.
- Old outbreak reports: infectious or neurological explanation `biomedical`; hysteria or psychological
  explanation `psychosomatic`.
- Do not guess from the year, country or the name of the illness alone ("chronic fatigue syndrome" vs
  "myalgic encephalomyelitis" is not a frame by itself).

Also give `confidence` (`high`, `medium`, `low`) and a short `reason` (at most 15 words, naming the cue used).

### Activity as treatment (rule added 2026-11-29)

Every paper or trial whose treatment is physical activity or exercise is `psychosomatic`. This puts all
"activity as treatment" research in one group, including studies that do not follow the CBT/GET model or that
warn about post-exertional malaise; a caveat says so. Decide `activity_treatment` = `yes` or `no`:

- `yes`: the treatment tested (for a trial or protocol) or discussed (for a review or comment) is physical
  activity or exercise meant to improve the illness: graded exercise or graded activity, exercise training of
  any kind (aerobic, resistance, endurance, interval, home-based, tele-exercise), physical or pulmonary
  rehabilitation built mainly on exercise, physiotherapy programmes of exercise, activity coaching, step goals or
  walking programmes, yoga, tai chi, qigong or pilates as a treatment, and CBT or self-help that includes graded
  activity. Also a multidisciplinary programme in which exercise or physical training is a core part.
- `no`: exercise used only as a test or challenge to measure the body (e.g. exercise tests for post-exertional
  malaise); pacing or energy management (limiting activity); breathing exercises or inspiratory muscle training
  alone; cognitive training or rehabilitation, smell training, psychotherapy or education without an activity
  part; trials where exercise is only background or comparator while a drug, supplement, device, heat, oxygen or
  other biological treatment is tested; papers that only mention activity levels as an outcome or a risk factor.

### Design (treatment papers only)

- `rct`: randomised controlled trial with results (including pilot RCTs and secondary analyses of an RCT).
- `controlled`: compares with a control group that was not randomised.
- `uncontrolled`: one group only, before and after; case series; case report of a treatment.
- `protocol`: a trial protocol or analysis plan, without results.
- `other`: anything else (e.g. evaluation of a clinical service, survey of treatment use or harms).

### Registered trials

Label the frame of a registered trial from its title, summary, interventions, arms and outcomes, using the
same frame values and edge rules as for papers. The question is what kind of illness the trial treats it as,
judged by the intervention and its stated rationale. Drugs, supplements, immune or antiviral treatment,
apheresis, hyperbaric oxygen, nerve blocks and neuromodulation devices: `biomedical`. CBT, graded exercise or
graded activity, psychotherapy, or "mind-body" programmes aimed at recovery by changing thoughts, behaviour or
deconditioning: `psychosomatic`. Rehabilitation, breathing exercises, smell or cognitive training,
self-management or symptom relief with no causal claim: `neutral`. Exercise trials that adapt to
post-exertional malaise or test exercise intolerance as a physical problem: `biomedical` (replaced after
labelling by the "Activity as treatment" rule: any exercise or activity treatment is `psychosomatic`).

## Labelling and checks

- Claude Haiku labelled all 1,300 papers, 50 per batch, following the codebook above (run through Claude
  Code subagents, not the API). A first pilot batch missed graded exercise and CBT papers, so the rules on
  those were made sharper before the full run.
- Blind check: Claude Opus labelled 4 random batches (200 papers) without seeing Haiku's labels.
  Frame: 84% agreement, Cohen's kappa 0.77. Study type: 91%, kappa 0.88. On psychosomatic, Opus found 13,
  Haiku 12, both 8.
- Targeted check: Opus also relabelled, blind, the other 98 papers Haiku called psychosomatic or mixed. Of
  Haiku's 76 psychosomatic, Opus kept 59 (8 neutral, 5 mixed, 3 unclear, 1 biomedical). Of Haiku's 22 mixed,
  Opus kept 14 (5 biomedical, 3 psychosomatic).
- Final labels (`study_type`, `frame`) are Opus's where Opus labelled the paper (298 papers), Haiku's otherwise.
  `merge_labels.py` merges them and prints the checks; `plot_frames.py` draws the charts and prints the shares.
- Registered trials: Haiku labelled the frame of all 772 trials from title, summary, interventions, arms and
  outcomes. Opus labelled 4 random batches (200 trials) blind: 94% agreement, kappa 0.89. Opus also relabelled
  the 58 other trials Haiku called psychosomatic or mixed: of 48 psychosomatic it kept 28 (18 neutral, 1 mixed,
  1 unclear), so Haiku over-calls psychosomatic for trials, unlike for papers. Final labels are Opus's where it
  labelled the trial (258 trials). `merge_trial_labels.py` merges them; `plot_trials.py` draws the chart (trials only, by start year: ME/CFS in 5-year bins with 1995–2004 merged, long COVID by year with 2020 joined to 2021).
- Design of treatment papers: Haiku labelled all 133; Opus labelled one random batch (50) blind: 92%, kappa 0.89.
- Left out: NCT07320833 and NCT07713147, which matched the long COVID search only because "PASC" is also the
  name of a nerve block and a surgical checklist. The site's trials chart still counts them (2 of 591).

## Results

Frame, % of 100 papers per period (final labels):

| Period | Psychosomatic | Mixed | Neutral | Unclear | Biomedical |
|---|---|---|---|---|---|
| ME/CFS 1986–1990 | 4 | 1 | 5 | 41 | 49 |
| ME/CFS 1991–1995 | 9 | 2 | 13 | 30 | 46 |
| ME/CFS 1996–2000 | 5 | 2 | 21 | 24 | 48 |
| ME/CFS 2001–2005 | 14 | 6 | 19 | 16 | 45 |
| ME/CFS 2006–2010 | 10 | 2 | 24 | 11 | 53 |
| ME/CFS 2011–2015 | 13 | 7 | 21 | 15 | 44 |
| ME/CFS 2016–2020 | 10 | 2 | 26 | 9 | 53 |
| ME/CFS 2021–2025 | 6 | 1 | 34 | 5 | 54 |
| Long COVID 2020–2021 | 0 | 1 | 42 | 24 | 33 |
| Long COVID 2022 | 2 | 0 | 43 | 8 | 47 |
| Long COVID 2023 | 1 | 1 | 38 | 6 | 54 |
| Long COVID 2024 | 1 | 2 | 40 | 5 | 52 |
| Long COVID 2025 | 0 | 1 | 40 | 7 | 52 |

Weighted by the number of papers in each period: ME/CFS 9% psychosomatic, 3% mixed, 50% biomedical;
long COVID 1% psychosomatic, 1% mixed, 50% biomedical. With 100 papers, a share of 10% has a 95% range of
about 6–17%, so differences of a few points between periods are noise. The rise to 13–14% in 2001–2015 and
the fall to 6% in 2021–2025 are about at the edge of what the sample can show.

Study type, weighted: ME/CFS 7% epidemiological, 27% biological, 12% treatment, 11% clinical, 3% psychological,
35% review or opinion; long COVID 22% epidemiological, 19% biological, 10% treatment, 7% clinical, 0.3%
psychological, 37% review or opinion. Epidemiological long COVID papers rose from 16–17% in 2020–2022 to 27% in 2025.

### Weighted by citations

Each paper counted by its citations (NIH iCite, pulled 2026-11-29; `citations` column) instead of once. This
asks how much of the attention went to each frame. Psychosomatic share of citations, ME/CFS: 6% (1986–1990),
14%, 8%, 20% (2001–2005), 11%, 26% (2011–2015), 4%, 12% (2021–2025); 14% weighted over all periods (9% by paper
count). Long COVID: 0–1% in every year. A few papers dominate: the 2011 PACE trial (640 citations) is 18% of
all citations in 2011–2015, and the 1988 working case definition (1,289) is 31% of 1986–1990. 95% bootstrap
ranges for the psychosomatic share are wide, e.g. 6–50% for 2011–2015 and 1–7% for 2016–2020. Older papers
have had longer to collect citations, so compare periods with care; within a period the comparison is fair.

### Treatment research

Treatment papers in the sample (study type `treatment`, 133 papers) also have a `design` label (rct,
controlled, uncontrolled, protocol, other). Psychosomatic share, weighted by stratum size:

| Group | Papers | Psychosomatic | Biomedical |
|---|---|---|---|
| ME/CFS 1986–2005 | 28 | 34% | 57% |
| ME/CFS 2006–2015 | 31 | 37% | 37% |
| ME/CFS 2016–2025 | 29 | 20% | 52% |
| Long COVID 2020–2025 | 45 | 0% | 50% |

Randomised trials only: ME/CFS 20% (13 papers), 54% (15) and 29% (13) in the three eras; long COVID 0% (9).
These groups are small: with 15 papers, 54% has a 95% range of roughly 30–76%.

Registered trials (`trials_sample.py`; design from each registry):
- ClinicalTrials.gov: every interventional ME/CFS or long COVID trial that started in 2020–2026 (the set behind
  the trials chart, `../clinicaltrials/sponsor_all_types_2026-11-26.csv`), plus the ME/CFS trials that started
  before 2020 (74, from 1998 on), found with the same condition rule.
- ISRCTN (pulled 2026-11-29 through its API): ME/CFS trials of any year (32) and long COVID trials started in
  2020–2026 (30), interventional, matched with the same condition patterns, and not listed on
  ClinicalTrials.gov. Many UK trials are only here, including PACE, FINE, GETSET, MAGENTA, SMILE (Lightning
  Process) and FITNET-NHS: 16 of these 32 ME/CFS trials are psychosomatic, against 7 of the 74 ME/CFS trials
  on ClinicalTrials.gov that started before 2020.
- In all: 796 rows (177 ME/CFS, 619 long COVID; 772 trials, 24 counted under both), after leaving out 2
  off-topic trials.

| Group | Trials | Psychosomatic | Neutral | Biomedical |
|---|---|---|---|---|
| ME/CFS 1990–2009 | 35 | 37% | 6% | 49% |
| ME/CFS 2010–2019 | 67 | 15% | 18% | 66% |
| ME/CFS 2020–2026 | 75 | 12% | 17% | 71% |
| Long COVID 2020–2022 | 259 | 3% | 45% | 52% |
| Long COVID 2023–2024 | 246 | 4% | 39% | 56% |
| Long COVID 2025–2026 | 114 | 2% | 23% | 74% |

By the chart's bins (start year), ME/CFS psychosomatic: 38% (1995–2004, 13 trials), 36% (2005–09, 22), 14%
(2010–14, 37), 17% (2015–19, 30), 15% (2020–24, 52), 4% (2025–26, 23). Long COVID: 0–5% in every year.

Randomised trials only: ME/CFS 42% (31 trials), 18% (44) and 12% (56) in the three periods; long COVID 2–4%.
The psychosomatic ME/CFS trials are mostly CBT (face to face, family-focused, in groups or online), graded
exercise, the Lightning Process, a 3-day course for CFS/ME, mind-body programmes and rehabilitation for
"persistent physical symptoms"; the long COVID ones include amygdala and insula retraining, a mind-body
programme, psychotherapy groups, activity coaching with weekly step increases, and a Lightning Process trial.

"Biomedical" means the trial treats the illness as a physical one, not that it tests a drug. Of the biomedical
trials started 2020–2026 on ClinicalTrials.gov, drug or biologic trials are 18 of 50 for ME/CFS and 162 of 341
for long COVID; the rest are devices (mostly vagus nerve or brain stimulation, low-level laser), supplements and
probiotics, diets, oxygen, faecal transplants, acupuncture or herbal medicine, and exercise used as a test.

## Hand check (2026-11-29)

Siebe Rozendal coded 20 abstracts blind on a private claude.ai page, using the short codebook. The 20 were drawn
from papers Opus had labelled, 6 per Opus label psychosomatic and biomedical, 5 neutral and 3 mixed (seed
762956279), so the numbers describe this set, not the whole sample. 16 are about ME/CFS.

- Agreement with Opus: 55% (11 of 20), Cohen's kappa 0.43. With Haiku: 55%, kappa 0.42. Opus and Haiku agree
  with each other on 85% of these 20 (kappa 0.80). With 20 papers the kappa is rough: about ±0.25.
- Biomedical: full agreement (all 6). Psychosomatic: 6 by hand and 6 by Opus, 4 the same. Counted together
  as one group, neutral and unclear give 65% agreement, kappa 0.52.
- All 9 disagreements are between neighbouring labels: neutral vs unclear (2), mixed vs unclear (2),
  psychosomatic vs mixed (3), psychosomatic vs neutral (1), mixed vs neutral (1). None is biomedical vs
  psychosomatic.
- Looking back at the labels and reasons afterwards, the coder agreed with the model on most disagreements.
  That is a judgement made after seeing the answer, so it can be biased toward the model.

| PMID | Paper | By hand | Opus | Haiku |
|---|---|---|---|---|
| 12628637 | Does graded activity increase activity? A case study (CFS) | mixed | psychosomatic | psychosomatic |
| 23850395 | Allostatic overload in ME/CFS | unclear | mixed | mixed |
| 34794992 | Educational adaptations and social life at school (ME/CFS) | unclear | neutral | neutral |
| 35468586 | Long COVID Optimal Health Program (LC-OHP) | mixed | neutral | psychosomatic |
| 15036250 | The HPA axis and the genesis of CFS | unclear | mixed | mixed |
| 20611051 | Illness trajectories in CFS: a longitudinal study | psychosomatic | neutral | psychosomatic |
| 7490698 | Does high 'action-proneness' make people more vulnerable to CFS? | mixed | psychosomatic | psychosomatic |
| 20159507 | Adolescent offspring of mothers with CFS | unclear | neutral | neutral |
| 33908718 | Neuropsychological long COVID: neurologic or psychiatric origin? | psychosomatic | mixed | mixed |

The other 11 (1951377, 12782744, 15691524, 23759150, 23972413, 2830563, 34765889, 36655156, 37049432, 38527781,
39874450) got the same label by hand and from Opus.

What this means: paper-level labels are moderately reliable between a person and the models, and the line
between neighbouring labels (especially neutral, unclear and mixed) is where readers differ. The shares in the
charts hold up better than single labels, because the errors run both ways: the hand count of psychosomatic
papers matched Opus's (6 and 6). Biomedical vs psychosomatic, the contrast the charts are about, was never
confused.

## Caveats

- Psychosomatic papers are probably undercounted a little. Opus re-checked every paper Haiku called
  psychosomatic or mixed, but not the ones Haiku called something else. In the random check, 3 of 114 such
  ME/CFS papers were psychosomatic to Opus (and 4 mixed); for long COVID 0 of 68 (1 mixed). So the ME/CFS
  share may be about 2–3 points higher; long COVID is unlikely to change much.
- The frame is read from the title and abstract only. Many papers from before 2000 have no abstract (67%
  in 1986–1990), so many of those are `unclear`.
- The labels are model judgements under one codebook. A person in the field might draw the line elsewhere,
  especially between `psychosomatic`, `mixed` and `neutral`. No human checked these labels yet.
- Gaps the Opus checkers found in the codebook: papers that explain a biological finding away (deconditioning,
  disrupted sleep) have no mirror rule; studying illness beliefs without a causal claim; risk-factor papers with
  mostly physical factors plus one mental one; errata. These were left unchanged so every label uses the same rules.
- Systematic reviews of prevalence are `review_opinion`, not `epidemiological`, so the epidemiological share
  counts primary studies only.
- The searches find papers that name the illness in the title. Psychosomatic papers that use only words like
  "functional somatic syndrome" or "persistent physical symptoms" in the title are not in the sample.
- Trial frames come from registry text, which is often short. Activity coaching, self-management and
  "multimodal rehabilitation" can sit on either side of the line between `neutral` and `psychosomatic`, and the
  label then depends on wording. Physical treatments without a stated mechanism (acupuncture, light, heat,
  breathing training) were labelled inconsistently between `neutral` and `biomedical`.
- Some trials in the ME/CFS set are about fatigue more broadly (e.g. lymphoma survivors, severe functional
  somatic disorder) but list CFS among their conditions; they were kept, as in the trials chart.
- Check of the low long COVID share (2026-11-29): of the 500 sampled long COVID papers, 77 mention a
  psychosomatic cue word (anxiety, depression, psychiatric, somatisation, illness perception, deconditioning,
  ...). Reading their labels, almost all study anxiety or depression as a comorbidity or consequence (`neutral`
  under the codebook) or argue against a psychosomatic view (e.g. "Long COVID Is Not a Functional Neurologic
  Disorder", `biomedical`). In all 6,800 long COVID title papers from 2020–2025, 116 (1.7%) use a psychosomatic
  term in the title or abstract (psychosomatic, functional somatic, bodily distress, somatisation, somatic symptom
  disorder, illness perception or belief, nocebo, functional neurological or cognitive, persistent physical or
  somatic symptoms, medically unexplained, fear avoidance, catastrophising, deconditioning), including papers
  that argue against it; for ME/CFS 238 of 5,396 (4.4%). Psychosomatic COVID papers that the long COVID title
  search misses (no long COVID term in the title, e.g. "persistent somatic symptoms after COVID-19"): 158 have a
  psychosomatic term in the title, but most are about the pandemic in general; perhaps 20–40 are about long
  COVID, which would add well under 1 point to the share.
- Registries: ClinicalTrials.gov and ISRCTN only. Trials registered only in the Dutch, Australian or other
  national registries (e.g. some Nijmegen CBT trials) are missing, and few trials of any kind were registered
  before 2005, when journals began to require it. The 1990–2009 ME/CFS group is therefore small (35) and leans
  on UK trials. ISRCTN records are often short; the FINE trial, for example, was labelled `neutral` (low
  confidence) because its record does not describe the rationale. Older ME/CFS trials that list CFS among
  many conditions (e.g. a vulvar pain study) were kept, as in the trials chart.
