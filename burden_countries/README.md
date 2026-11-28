# Research vs disease burden by country

Question: within each country, how many papers does ME/CFS get compared with the other diseases that country
studies, given their burden? This repeats the 120-disease papers-vs-burden chart (`../expanded/`) once per
country, for 25 countries, 2021–2025.

**Whole counting.** A paper counts for every country with at least one author affiliation there. A paper by a
US and a UK team counts once for each. So the countries' counts add up to more than the world total. This is a
different method from `../mecfs_countries/`, which gives each ME/CFS paper one label from its first and last
author. The two are compared below.

## Files

- `countries.py`: the 25 country filters (PubMed affiliation searches) and the 124 title searches (107 causes
  from `../expanded/diseases.py`, 13 comparators and the 4 ME/CFS and long COVID groups from
  `../pubmed/pubs_per_year.py`). Imported by the scripts below.
- `test_terms.py` → `term_test_<date>.csv`: tests each country filter on samples of real papers against
  OpenAlex (see "Affiliation filters").
- `fetch.py` → `papers_by_country_<date>.csv`: PubMed count queries only, no records downloaded. Counts are
  cached in `cache/` (not committed).
- `analyse.py` → `countries_interactive_2021-2025.json`: each country's trend, shortfalls, 90% ranges and
  ranks. Prints the checks used in this README.
- `countries_interactive.html`: the interactive charts on the site (scatter with a country picker, and the
  ME/CFS shortfall per country).

Run from the repo root: `python3 -I burden_countries/test_terms.py`, `python3 -I burden_countries/fetch.py`,
then `python3 -I burden_countries/analyse.py`. Needs numpy.

## Columns of `papers_by_country_<date>.csv`

- `disease`, `group`: as in the 120-disease chart. The 4 ME/CFS and long COVID groups are rows too.
- `country_code` (ISO 3166, or `WORLD` for the title search with no country filter), `country`.
- `papers`: PubMed papers 2021–2025 (by date added, `[edat]`) with the disease in the title and at least one
  author affiliation in the country.
- `papers_no_animal`: the same with PubMed's animal filter (see "Animal filter").

## Queries

Each count is

    (<title search>) AND <country filter> AND 2021:2025[edat]

The title searches are in `../expanded/queries_2026-11-11.csv` (107 causes) and `../pubmed/queries_2026-11-08.csv`
(comparators, ME/CFS, long COVID). Classic ME/CFS is `(ME/CFS search) NOT (long COVID search)`; long COVID +
classic ME/CFS is `(ME/CFS search) OR (long COVID search)`.

Country filters (`[ad]` is PubMed's affiliation field):

COUNTRY_TABLE
