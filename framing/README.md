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
