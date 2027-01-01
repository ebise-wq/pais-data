# Post-mortem brain research: ME/CFS and other diseases

How often have the brains of people with ME/CFS been studied after death, compared with other brain diseases and psychiatric conditions?

## Plan (written 2027-01-01, before any paper was read for the counts)

Already seen when this was written: raw PubMed hit counts for the 17 conditions, the donor counts of both brain banks, and the titles of the ME/CFS hits. So the list and rules below were not chosen blind.

**Conditions (17, the same as in the first look):** Alzheimer's, Parkinson's, multiple sclerosis, ALS, Huntington's, epilepsy, multiple system atrophy, progressive supranuclear palsy, narcolepsy, migraine, schizophrenia, bipolar disorder, depression, autism, fibromyalgia, ME/CFS, Long Covid.

**1. Papers.** PubMed: the disease in the title, with post-mortem or autopsy words and a brain word in the title or abstract (strings in `fetch.py`). Many hits are reviews, animal work or scans. So up to 30 random hits per disease are read (seed 249220, from a random number generator); all hits where there are 50 or fewer.
A hit counts when it is original research that examined brain or spinal cord tissue (or dorsal root ganglia) of at least one person who had the disease, after death. Single cases count. Reviews, animal work, scans, spinal fluid, protocols and editorials do not. Cases where the disease is only in the title as a comparison do not count. If the text leaves it open, the label is "unclear" and counts as half.
Estimate = hits × share that counts, with a 95% Wilson range. The same search is used for every disease. ME/CFS also gets a search by hand, shown separately, because a keyword search misses old case reports; the other diseases do not get that help.

**2. Brains.** Donors per diagnosis in two banks that publish them: the NIH NeuroBioBank (public inventory, clinical diagnosis during life, each donor once per disease) and the Netherlands Brain Bank (progress report 2025). Adding up sample sizes from papers would count the same donors many times, so that is not done.

**3. ME/CFS table.** Every report found, with the number of cases, tissue, finding, and whether it was peer reviewed.
