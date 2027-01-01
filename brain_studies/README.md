# Post-mortem brain research: ME/CFS and other diseases

How often have the brains of people with ME/CFS been studied after death, compared with neurological diseases and psychiatric conditions? (ME/CFS may or may not be a neurological disease: the WHO classifies it as one, its cause is unknown.)

## Plan (written 2027-01-01, before any paper was read for the counts)

Already seen when this was written: raw PubMed hit counts for the 17 conditions, the donor counts of both brain banks, and the titles of the ME/CFS hits. So the list and rules below were not chosen blind.

**Conditions (17, the same as in the first look):** Alzheimer's, Parkinson's, multiple sclerosis, ALS, Huntington's, epilepsy, multiple system atrophy, progressive supranuclear palsy, narcolepsy, migraine, schizophrenia, bipolar disorder, depression, autism, fibromyalgia, ME/CFS, Long Covid.

**1. Papers.** PubMed: the disease in the title, with post-mortem or autopsy words and a brain word in the title or abstract (strings in `fetch.py`). Many hits are reviews, animal work or scans. So up to 30 random hits per disease are read (seed 249220, from a random number generator); all hits where there are 50 or fewer.
A hit counts when it is original research that examined brain or spinal cord tissue (or dorsal root ganglia) of at least one person who had the disease, after death. Single cases count. Reviews, animal work, scans, spinal fluid, protocols and editorials do not. Cases where the disease is only in the title as a comparison do not count. If the text leaves it open, the label is "unclear" and counts as half.
Estimate = hits × share that counts, with a 95% Wilson range. The same search is used for every disease. ME/CFS also gets a search by hand, shown separately, because a keyword search misses old case reports; the other diseases do not get that help.

**2. Brains.** Donors per diagnosis in two banks that publish them: the NIH NeuroBioBank (public inventory, clinical diagnosis during life, each donor once per disease) and the Netherlands Brain Bank (progress report 2025). Adding up sample sizes from papers would count the same donors many times, so that is not done.

**3. ME/CFS table.** Every report found, with the number of cases, tissue, finding, and whether it was peer reviewed.

## Results (2027-01-01)

All numbers are in `by_disease.csv`; the ME/CFS reports in `mecfs_brains.csv`.

- Papers: 472 hits read. The share of hits that count runs from 18% (epilepsy) to 82% (multiple system atrophy) among the sampled diseases, so raw hit counts would mislead.
- ME/CFS by the common search: 2 studies from 6 hits. Migraine 7.5 from 31, Long Covid 1 from 29, fibromyalgia 0 from 5, narcolepsy 15.5 from 41.
- ME/CFS by hand: 21 people since 1994 if no one is counted twice, 18 if the three in Kasimir 2022 (Cambridge Brain Bank) are among the four of Cader and O'Donovan 2009–10. At most 6 are in journal papers (McGarry 1, Richardson 1, Ferrero 1, Kasimir 3).
- Donors with ME/CFS: 9 of 18,131 in the NIH NeuroBioBank; 10 autopsies in the Netherlands by February 2026, and 60 registered donors at the end of 2025.

## Choices made while working (not in the plan)

- New analyses of existing post-mortem data count. Genetic or survival studies that only use autopsy to confirm the diagnosis are "unclear" (half).
- The Netherlands Brain Bank's 2025 report does not list ME/CFS autopsies (they are in "Other"). The 10 comes from a forum summary of a talk. Its Parkinson's figure includes Lewy body dementia.
- Fibromyalgia and "Post COVID-19 condition" are listed in the NIH inventory as non-brain diagnoses.

- Often fatal / usually not fatal (added 2027-01-01 at the user's request, after the results were known): often fatal = at least 20 deaths from the disease a year per 1,000 patients (GBD deaths 2023 over people living with it 2021; `deaths_per_1000_patients`). ALS 163, Alzheimer's and other dementias 39, Parkinson's 36; multiple sclerosis 10, epilepsy 7. The cut lies in the wide gap between 10 and 36. Huntington's, PSP and MSA are not in GBD; they are in the fatal group on published survival (PSP and MSA: median 5 to 10 years from onset; Huntington's: 15 to 18 years in the usual references, longer in a European registry).

## Caveats

- One AI model labelled the papers, mostly from titles and the sentences with post-mortem words; about 50 doubtful ones from the start of the abstract. No second reader.
- The range covers sampling only, not labelling errors or studies the search misses.
- Four of the nine NIH donors with ME/CFS also had Alzheimer's, vascular dementia, ALS or progressive supranuclear palsy as a diagnosis, and several ME/CFS labels are "Investigator Impression".
- McGarry, Richardson, Chia and the Royal Free cases are described from MEpedia; the originals were not read. The Dutch figures come from summaries of talks. A hand search can miss reports, so the ME/CFS total is a minimum.
- Fatal diseases defined by their pathology will always have more of this research.

## Order to re-run

`fetch.py` (hits, sample) → read and update `label.py` → copy `cache/hits.json` to `hits_<date>.json` → `node fetch_nih_donors.js` → `analyse.py` → `plot.py` → rebuild the site.
