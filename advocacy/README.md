# Advocacy: lessons from campaigns

Write-ups and short reports by organisers of campaigns for ME/CFS, long COVID and other PAIS (post-acute infection
syndromes), with a summary, key numbers, goals and outcomes, and the lessons. A page pulls the lessons of all campaigns
together. Served at https://advocacy.howtosolveadisease.org/ (also at https://data.howtosolveadisease.org/advocacy/).

Build: `python3 -I tools/build_advocacy.py` (also run by `tools/build_catalog.py`). Output: `docs/advocacy/`.

## Files

- `site.json`: the site address, the Tally form id (`tally_form`, empty until the form exists), outcome labels, the
  themes and timeline phases that lessons are tagged with, the cross-campaign summary (`synthesis`, each point with the
  campaigns it comes from) and the "write-ups we'd like to add" list.
- `entries/<slug>.json`: one campaign or reflection. Fields: `title`, `short` (for tags), `date` (for sorting), `date_label`, `place`,
  `type`, `by`, `draft`, `summary`, `facts` ([label, value, detail]), `goals` (goal, `status`, organisers' `view`, what is
  `known`), `happened` (and `happened_title`), `lessons` (`theme`, `text`, `top` for the main ones), `timeline` (`phase`, `text`), `text`
  (languages of the full text, original first), `text_default`, `translation_note`, `text_licence`, `text_note` (where the full text is, when it isn't hosted), `milestones` ([date, title, detail], shown as a timeline on the entry page) with `milestones_title`, `links`, `missing`. A reflection on a whole movement can leave `goals` empty.
- `entries/<slug>.<lang>.md`: the full write-up. Markdown subset: `##` / `###` headings, numbered and `-` lists nested
  by indentation (nested numbered lists show as a, b, c), `**bold**`, `*italic*`, `[text](url)`.

## Choices

- No single "success" or "failure" verdict. Each goal gets an outcome (achieved, partly, not achieved, too early to
  tell, unknown, or still to be added by the organisers), with the organisers' own view next to what can be checked.
  One action rarely causes a decision, and organisers judge their own campaigns kindly.
- The cross-campaign summary says how many campaigns each point rests on. With few entries it is experience, not
  evidence, and the page says so.
- Full texts are hosted as HTML (readable on phones, findable, translatable), in the original language and in English.
  Machine translations are marked until the authors check them.
- Outside material without the organisers' permission gets a summary and links only (e.g. the Berlin body bags).

## Entries waiting for permission

Entries whose organisers haven't agreed yet go in `advocacy/pending/` (same files as `entries/`). It is git-ignored,
because the repo is public: nothing there is published. `python3 -I tools/build_advocacy.py --pending <folder>`
builds a local preview with them (marked "Not published"). Once permission comes, move the files to `entries/`.

## Moderation

Published: a summary, key numbers, lessons, and the full text if the authors agree. Left out: contact details, contact
lists (journalists, organisations), photos of patients without consent, negative remarks about private people. Entries
can be anonymous to readers; a private contact is asked for but optional. Organisers see their page before it goes
online and can ask for changes or removal at any time. Published texts are CC BY 4.0.

## The submission form (Tally)

To set it up: make a free form at https://tally.so with the questions below, then put its id (the part after
`tally.so/r/`) in `site.json` as `tally_form` and rebuild. Until then the submit page shows the questions and asks
people to send a message on X or LinkedIn.

1. Which campaign? Its name, when and where.
2. What did you aim for?
3. What happened? Turnout, media, meetings, decisions.
4. What went differently from the plan, and why?
5. What would you do again, and what differently?
6. Anything you already wrote? Link or file upload.
7. How should we credit you? By name / as an organisation / anonymously.
8. How can we reach you? Optional, never published.
9. Consent: may we publish your summary and lessons (and your full text, if you send one) under CC BY 4.0? Yes / Summary only.

Keep every question optional except 1 and 9, so people with little energy can send a link and stop.

## Entries

| Campaign | Source | Status |
|---|---|---|
| PAIS Protestwake, Malieveld, 25 Oct 2026 | The organisers' lessons-learned document (Dutch; public version with contact details and the example photo template left out) | Draft |
| 100 body bags at the research ministry, Berlin, Oct 2025 | Berliner Kurier (13 Oct 2025), Berliner Zeitung (12 Oct 2025), a Reddit post | Summary and links only |
| Long COVID Moonshot, United States, 2023–2024 | Lisa Kava's reflection in The Sick Times (19 May 2026) | Summary, lessons and links. The Sick Times lets outlets republish its articles free with credit, so the full text could be hosted |
| Why activism in Germany has been relatively successful, Jan 2026 | Timo Strotmann's blog, parts 1 and 2 (the S4ME forum spells him "Strottman") | Summary, lessons and links. The blog is "all rights reserved": no full text without his permission |
| 'Recognise ME' citizens' initiative, Netherlands, 2011–2013 | A 2026 conversation between Siebe Rozendal and organisers Mieke Steinberg and Michelle Ouendag; Tweede Kamer documents; Siebe's own timeline | Summary, timeline, lessons and links |
| ME and long COVID protest, Norway, 28 Oct 2026 | Email from Stine Aasheim (ME-foreldrene) | In `pending/` (git-ignored) until she agrees; not published |

## Caveats

- The Berlin entry rests on two newspaper previews written before the protest. Turnout, the ministry's reaction and
  any outcome are not known.
- The Protestwake write-up is unfinished; its outcomes are still to be added by the organisers.
