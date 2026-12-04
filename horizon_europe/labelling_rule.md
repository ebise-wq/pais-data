# Labelling rule and instructions for the labelling agents

Fixed before the full run (version 2; version 1 was used on a 108-project test and differed only in the scope notes
on demyelinating diseases and on humanities studies of a disease). `pipeline.py chunks` writes the labels list and
the input chunks into `cache/work/`; each agent got the instructions below with its chunk name.

## The rule

You label EU research projects with the diseases they are about. Use ONLY the labels in labels.txt,
spelled exactly as there.

Give a project a disease label only when that disease is a MAIN TARGET of the project: the summary says
the project studies its causes or mechanisms, diagnosis, treatment, prevention, care, or burden, or a
named part of the project (a work package, a patient cohort, a trial) is about it.

Do NOT label:
- a disease named only as an example, a possible later use, or background motivation
  ("could one day help patients with cancer or Alzheimer's");
- broad groups with no specific disease named as a target ("cancer", "neurodegenerative diseases",
  "infectious diseases", "rare diseases"). Leave them unlabelled;
- an animal model's name used for a different disease. In particular, "experimental autoimmune
  encephalomyelitis" (EAE) is a mouse model of multiple sclerosis, NOT ME/CFS;
- a symptom alone (fatigue, pain, fever) unless the disease itself is the target.

Scope notes:
- ME/CFS = myalgic encephalomyelitis / chronic fatigue syndrome, whether or not it followed COVID-19.
- Long COVID = post-COVID-19 condition / post-acute sequelae of SARS-CoV-2. Acute COVID-19 is NOT on the
  list; do not label it as "Lower respiratory infections".
- A project studying several diseases gets all of them, if each is a main target.
- When a project targets a group of diseases and names one listed disease as its main example
  ("demyelinating diseases such as multiple sclerosis"), label that disease.
- Studies of patients' experience, memoirs, media or care of a disease (social science and humanities)
  count: label the disease.
- "Cardiovascular disease" or "cardiovascular risk" with no specific disease named: leave unlabelled.
  If specific listed diseases are named as targets (e.g. stroke and ischemic heart disease), label each.
- Most projects in this dataset are not about any disease. An empty label list is normal.

Flag a project as hard (hard: true) when you are unsure whether a disease is a main target, when the
summary is too vague to tell, or when the right label is unclear. Say why in a few words.

## Instructions (one agent per chunk of 150 projects)

TOOLS: use only Read, Write, Edit and Bash.

1. Read the rule above and `cache/work/labels.txt` (the only allowed labels, one per line). Follow the rule exactly.
2. Read your input file `cache/work/in/<chunk>.txt`. Each project starts with "### <id>", followed by TITLE,
   KEYWORDS and SUMMARY. The file is long: read ALL of it in parts, so you see every project.
3. For every project write one JSON object per line to `cache/work/out/<chunk>.jsonl`, in input order:
   `{"id": "<id>", "labels": ["<label>", ...], "hard": false}`
   or, when hard: `{"id": "<id>", "labels": [...], "hard": true, "why": "<a few words>"}`
   Labels must be spelled exactly as in labels.txt. Use an empty list when no disease is a main target.
4. Check: the output must have exactly one line per "### " project in the input, every id once, valid JSON on
   every line. Fix it if not.

Reply with one line only: "<chunk>: <lines> lines, <labelled> labelled, <hard> hard".
