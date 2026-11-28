# ME/CFS papers by country

Every ME/CFS paper in PubMed from 1996 to 2026, labelled by the country of its first and last author.
Traditional Chinese medicine papers and rat or mouse studies are kept in the table but left off the chart.

## Files

- `fetch.py`: fetches the papers (with abstracts) and both authors' affiliations from PubMed and OpenAlex (cached in `cache/`,
  not committed). No API key needed; set `OPENALEX_API_KEY` to use your own OpenAlex budget.
- `places.py`: finds the country in a free-text affiliation ("..., Gold Coast, QLD, Australia." → AU).
- `assign.py`: labels each paper, flags the papers left off the chart, and writes `papers_countries_<pull date>.csv`.
- `papers_countries_2026-11-28.csv`: one row per paper (4,885).
- `countries_interactive.html`: the stacked area chart on the site.

Run from the repo root: `python3 -I mecfs_countries/fetch.py`, then `python3 -I mecfs_countries/assign.py`.

## Columns

- `pmid`, `year`: PubMed ID and the year the record was added to PubMed (`[edat]`), as in `../pubmed/`.
- `label`: a two-letter country code (ISO 3166), `INT` or `UNK` (see below).
- `first`, `last`: country of the first and last author. `last` is blank for single-author papers.
- `first_source`, `last_source`: `pubmed` (read from the PubMed affiliation text), `openalex`, or blank (none found).
- `n_authors`: number of authors in PubMed.
- `type`: one simple type from PubMed's publication types (article, review, trial, comment, letter, editorial,
  case report, erratum). All types are counted on the chart, as in the other paper counts.
- `left_out`: `tcm` or `animal` for papers left off the chart (see below), otherwise blank.

## Method

1. **Papers.** The same title search as the ME/CFS paper counts in `../pubmed/` ("chronic fatigue syndrome",
   "myalgic encephalomyelitis", "ME/CFS" and so on in the title), one search per year by `[edat]`. The yearly totals
   match `pubmed/pubs_per_year_long_2026-11-08.csv` up to papers added since that pull.
2. **Affiliations.** PubMed XML for each paper's first and last author. Before about 2014, PubMed usually kept only
   the first author's affiliation. OpenAlex (looked up by PMID) fills most of that gap: it gives each author's
   affiliation text and institutions linked to the ROR registry, with a country code.
3. **Country of one author.** In order: the author's first PubMed affiliation, read with `places.py`; then
   OpenAlex: the first affiliation text, the first institution's country, the first listed country. An author
   with affiliations in two countries counts under the first one listed. Hong Kong and Macao count as China
   (PubMed writes "Hong Kong, China"); Taiwan is separate.
4. **Label of a paper.** First and last author in the same country: that country. Different countries:
   `INT` (international). Single author, or only one of the two with a known country: that country. Neither: `UNK`.
5. **Left out of the chart**, for every country alike (rules in `assign.py`):
   - `tcm` (154 papers): traditional Chinese, Japanese (Kampo) or Korean medicine, acupuncture, moxibustion,
     acupressure, qigong, tai chi, tuina and similar, or a herbal formula name (Hochu-ekki-to, Xiaoyao San),
     in the title.
   - `animal` (54 papers): rat or mouse studies. These are "CFS models" made by forced swimming, sleep loss,
     food restriction or injections, which are not ME/CFS. An animal word in the title, or in a non-review an
     animal word in an abstract that mentions no humans, three animal words with "model" or "induced", or
     "model rats" / "CFS model mice". Papers about the mouse retrovirus XMRV are not animal studies.

   153 of the 208 are from China (130 TCM, 23 animal), 21 from India (all animal), 10 from Korea and 9 from Japan.

PubMed text comes first because it is what the paper printed. Where both sources give a country, they agree for
98% of authors (5,507 of 5,624). Most disagreements are papers where OpenAlex lists a co-affiliation first
(for example a Thai author also linked to Deakin University in Australia).

## Chart

A stacked area chart of papers per year, 1996–2025 (2026 is a partial year and is left out), without the
papers in `left_out`. The 8 countries with the most papers in 2021–2025 get their own band, stacked from the
bottom by their 2025 count: US, UK, Australia, China, Germany, Spain, Japan, Netherlands. International, Other and
Unknown sit above them. The rest are "Other"; the tooltip names the largest three in it, so Belgium and Norway
still show in the years they were big. Switches:

- **Papers / Share**: counts, or the share of each year's papers.
- **International / Split between countries**: international papers as their own band, or half a paper to
  each of the two countries (fractional counting, as used by CWTS Leiden and the Nature Index).

Tap a country to move it to the bottom of the stack, so its trend is easier to read. The 8 colours were
checked for colour-blind separation against the page green with the dataviz palette validator.

## Results

| Share of papers | 1996–2005 | 2006–2015 | 2016–2025 | 2021–2025 |
|---|---|---|---|---|
Without the papers in `left_out`.

| Share of papers | 1996–2005 | 2006–2015 | 2016–2025 | 2021–2025 |
|---|---|---|---|---|
| Papers | 1,245 | 1,379 | 1,865 | 1,024 |
| US | 31% | 21% | 21% | 22% |
| UK | 22% | 22% | 18% | 13% |
| Australia | 4% | 5% | 8% | 7% |
| Germany | 2% | 1% | 5% | 7% |
| Spain | 0% | 3% | 4% | 5% |
| Japan | 3% | 5% | 3% | 4% |
| Netherlands | 6% | 7% | 5% | 3% |
| China | 0% | 1% | 2% | 3% |
| Belgium | 4% | 8% | 2% | 1% |
| Norway | 0% | 3% | 5% | 3% |
| International | 3% | 6% | 7% | 8% |
| Unknown | 12% | 7% | 4% | 3% |

- The US and the UK wrote 53% of the papers in 1996–2005 and 38% in 2016–2025.
- The UK fell most, to 13% in 2021–2025. Germany, Spain and Australia grew.
- Belgium and the Netherlands peaked in 2006–2015 (8% and 7%) and fell to 1% and 3% in 2021–2025.
- With TCM and animal studies in, China had 8% of papers in 2021–2025; without them, 3%.

## Case definitions by country

Do papers say which ME/CFS definition they used, or mention post-exertional malaise (PEM)? A text search of the
title and abstract of articles, trials and reviews, without the papers in `left_out`:

| 2016–2025 | Papers with abstract | Modern criteria | Fukuda / CDC 1994 / Oxford | PEM | Modern criteria or PEM |
|---|---|---|---|---|---|
| US | 335 | 7% | 6% | 30% | 33% |
| Germany | 75 | 13% | 1% | 28% | 32% |
| Australia | 147 | 18% | 10% | 16% | 29% |
| Norway | 73 | 14% | 10% | 15% | 23% |
| Japan | 49 | 4% | 2% | 20% | 20% |
| UK | 259 | 3% | 4% | 11% | 12% |
| Belgium | 36 | 0% | 11% | 6% | 6% |
| China | 35 | 0% | 9% | 6% | 6% |
| All others | 543 | 8% | 6% | 15% | 21% |

Modern criteria: Canadian Consensus Criteria, International Consensus Criteria, IOM / National Academies 2015 (SEID)
or NICE 2021. Most abstracts name no definition at all, so these are floors, not the share of studies that used
one. Of the 45 remaining Chinese research papers with an abstract from 1996–2025, none names modern criteria, 6
name the 1994 CDC (Fukuda) criteria and 2 mention PEM (one of them a review). The numbers are small: 35 Chinese
papers in 2016–2025. The UK and Belgium are also low, which fits their long use of the Oxford and Fukuda criteria.

## Checks

- A random sample of 60 papers (seed 818919) was read by hand against the affiliation text. All 58 with a
  label were right; the other 2 had no affiliation at all.
- The `left_out` rules were checked by reading every title they caught outside China and India, and the
  borderline hits inside them. Earlier, looser versions caught XMRV news items, reviews that mention acupuncture
  in passing and phrases like "mild-to-moderate"; those were fixed. A few papers remain wrongly in: for example
  two Chinese polysaccharide studies in mice whose abstracts do not match the rules.
- 325 papers (7%) are Unknown. 301 of those have no affiliation in either source: mostly letters, comments and
  errata, and papers from the 1990s.

## Caveats

- **International grows partly because the data got better.** In 1996–2005 both the first and last author's
  country are known for 63% of papers with a label; in 2016–2025 for 88%. A paper with only one known country can
  never be international, so older years undercount it. Among papers with a known label, international went from
  3.5% to 7.4%. International co-authorship has also grown in every field since the 1990s.
- **Unknown shrinks over time** (12% to 3%), for the same reason. It sits at the top of the stack so it does not
  shift the country bands.
- Affiliation is where the work was done, not who paid for it or where the authors are from.
- First and last author is a common shortcut for "who led it". It misses middle authors, and in some fields
  (and some countries) the last author is not the senior author.
- OpenAlex's older records (from Microsoft Academic Graph) sometimes give every author the first author's
  affiliation. For pre-2014 papers whose last-author country comes from OpenAlex (1,479 papers), some
  international papers may be labelled as one country. This could not be checked against PubMed, which has no
  last-author affiliation for those years.
- Leaving out TCM and animal studies is a rough filter for "probably not ME/CFS". Other papers also study
  people with chronic fatigue in general, for example under the Oxford criteria, and those stay in.
- The title search has the limits described in `../pubmed/README.md` (for example, papers that say only "CFS").
- Recent years still grow a little after the pull date.
