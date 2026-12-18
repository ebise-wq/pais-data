# Research vs disease burden by country

Question: within each country, how many papers does ME/CFS get compared with the other diseases that country
studies, given their burden? This repeats the papers-vs-burden chart (120 diseases until 2026-12-17, 176 on 2026-12-17, 173 since 2026-12-18) (`../expanded/`) once per
country, for 25 countries and the European Union (see below), 2021–2025.

**Whole counting.** A paper counts for every country with at least one author affiliation there. A paper by a
US and a UK team counts once for each. So the countries' counts add up to more than the world total. This is a
different method from `../mecfs_countries/`, which gives each ME/CFS paper one label from its first and last
author. The two are compared below.

## Files

- `countries.py`: the 25 country filters (PubMed affiliation searches) and the title searches (180 since 2026-12-17; before that 124: 107 causes
  from `../expanded/diseases.py`, 13 comparators and the 4 ME/CFS and long COVID groups from
  `../pubmed/pubs_per_year.py`; now also the 56 of `../expanded/diseases_more.py`). Imported by the scripts below.
- `test_terms.py` → `term_test_<date>.csv`: tests each country filter on samples of real papers against
  OpenAlex (see "Affiliation filters").
- `fetch.py` → `papers_by_country_<date>.csv`: PubMed count queries only, no records downloaded. Counts are
  cached in `cache/` (not committed).
- `analyse.py` → `countries_interactive_2021-2025.json`: each country's trend, shortfalls, 90% ranges and
  ranks. Prints the checks used in this README.
- The charts are part of the 120-disease interactive (`../expanded/burden_interactive.html`): the papers-vs-burden scatterplot has
  a country picker (all countries: global burden; picking a country switches to its national burden, with the
  diseases mainly in low-income regions hidden at first, and a switch sets it back to global burden), and a chart
  below it ranks the ME/CFS shortfall per country, following the same switch.

Run from the repo root: `python3 -I burden_countries/test_terms.py`, `python3 -I burden_countries/fetch.py`,
then `python3 -I burden_countries/analyse.py`. Needs numpy.

## Columns of `papers_by_country_<date>.csv`

- `disease`, `group`: as in the 120-disease chart. The 4 ME/CFS and long COVID groups are rows too.
- `country_code` (ISO 3166, `WORLD` for the title search with no country filter, or `EU` for the 14 EU members as one;
  see "European Union"), `country`.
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

| Country | Filter |
|---|---|
| United States | `(USA[ad] OR "United States"[ad] OR "U.S.A"[ad] OR <49 state names>[ad] OR "District of Columbia"[ad])` |
| United Kingdom | `((UK[ad] OR "U.K"[ad] OR "United Kingdom"[ad] OR GBR[ad] OR Scotland[ad] OR "Northern Ireland"[ad]) OR (England[ad] NOT "New England"[ad]) OR (Wales[ad] NOT "New South Wales"[ad]))` |
| Germany | `(Germany[ad] OR Deutschland[ad])` |
| China | `((China OR "Hong Kong" OR Macau OR Macao)[ad] NOT Taiwan[ad]) OR (Taiwan[ad] AND <mainland, Hong Kong or Macao word>[ad])` |
| Japan | `((Japan OR JPN)[ad] NOT ("China-Japan" OR "Sino-Japanese")[ad]) OR (... AND <26 Japanese cities and regions>[ad])` |
| France | `(France[ad])` |
| Italy | `(Italy[ad] OR Italia[ad])` |
| Canada | `(Canada[ad])` |
| Australia | `(Australia[ad])` |
| Spain | `(Spain[ad] OR España[ad] OR Espana[ad])` |
| Netherlands | `(Netherlands[ad])` |
| South Korea | `(Korea[ad])` |
| India | `(India[ad] OR IND[ad])` |
| Brazil | `(Brazil[ad] OR Brasil[ad])` |
| Sweden | `(Sweden[ad])` |
| Switzerland | `(Switzerland[ad] OR Suisse[ad] OR Schweiz[ad])` |
| Belgium | `(Belgium[ad] OR Belgique[ad])` |
| Norway | `(Norway[ad])` |
| Denmark | `((Denmark[ad] NOT "Denmark Hill"[ad]) OR (Denmark[ad] AND (Copenhagen[ad] OR Aarhus[ad] OR Odense[ad] OR Aalborg[ad] OR Lyngby[ad] OR Roskilde[ad] OR Herlev[ad] OR Glostrup[ad] OR Hvidovre[ad] OR Gentofte[ad] OR Esbjerg[ad] OR Vejle[ad])))` |
| Poland | `(Poland[ad] OR Polska[ad])` |
| Israel | `((Israel[ad] NOT "Beth Israel"[ad]) OR (Israel[ad] AND ("Tel Aviv"[ad] OR Jerusalem[ad] OR Haifa[ad] OR Rehovot[ad] OR "Beer Sheva"[ad] OR "Beer-Sheva"[ad] OR "Ramat Gan"[ad] OR "Petah Tikva"[ad] OR Holon[ad] OR Ariel[ad] OR Safed[ad] OR "Tel-Aviv"[ad])))` |
| Ireland | `((Ireland[ad] NOT "Northern Ireland"[ad]) OR ("Northern Ireland"[ad] AND (Dublin[ad] OR Cork[ad] OR Galway[ad] OR Limerick[ad] OR Maynooth[ad] OR "Republic of Ireland"[ad] OR Sligo[ad] OR Waterford[ad])))` |
| New Zealand | `(("New Zealand"[ad] NOT ("Australian and New Zealand"[ad] OR "Australia and New Zealand"[ad])) OR ("New Zealand"[ad] AND (Auckland[ad] OR Wellington[ad] OR Christchurch[ad] OR Dunedin[ad] OR Otago[ad] OR Hamilton[ad] OR "Palmerston North"[ad] OR Waikato[ad] OR Canterbury[ad] OR Massey[ad] OR Aotearoa[ad] OR Tauranga[ad] OR Nelson[ad] OR Whangarei[ad])))` |
| Finland | `(Finland[ad])` |
| Austria | `(Austria[ad] OR Österreich[ad])` |

The full strings are in `countries.py`. The 124 title searches with each filter make 3,100 queries, run twice
(with and without the animal filter), plus the world counts.

Why the extra parts:
- **US state names.** 345,000 papers 2021–2025 name a state but not "USA" ("Boston, Massachusetts."). In 40
  sampled, 39 were US; the other was the University of South Africa's campus in Florida, Johannesburg. Georgia is
  left out (a country too).
- **"Wales" and "England"** also match "New South Wales" and "New England".
- **"Ireland"** also matches "Northern Ireland" (UK). **"Israel"** matches Beth Israel hospitals (Boston, New York).
  **"Denmark"** matches Denmark Hill (King's College Hospital, London). **"New Zealand"** matches trial groups
  named "Australian and New Zealand ..." with an Australian address. **"Japan"** matches the China-Japan Friendship
  Hospital (Beijing, a national centre for lung disease; about 7,700 papers, 2% of Japan's). In each case the
  paper still counts if it also names a city of the right country.
- **China** includes Hong Kong and Macao, as GBD's China does. "China" also appears in Taiwanese addresses
  ("Taiwan, Republic of China", "China Medical University, Taichung"), so a paper naming Taiwan needs a mainland,
  Hong Kong or Macao word too.
- **Three-letter codes.** Cureus writes "Sapporo, JPN". JPN, IND and GBR were added after 25 sampled extra hits
  each were all genuine (they add 2.0%, 5.2% and 1.2%; for UK pancreatitis papers 14%). The others were not
  added: `[ad]` also searches email addresses, so AUT hits aut.ac.ir and aut.ac.nz, DEU hits deu.edu.tr, CHE hits
  che.utexas.edu; IRL hits CNRS "IRL" unit numbers and BRA the town of Bra. CAN and NOR are PubMed stopwords.

## Affiliation filters: test

`test_terms.py` drew 4,000 papers at random from the 124 title searches, 2021–2025 (each paper equally likely),
plus 60 papers per country that its filter matches (5,487 in all). PubMed was asked which sampled papers each
filter matches (the real search, not a copy). OpenAlex, which links authors to institutions with a country code,
was the comparison; 5,313 papers had an OpenAlex country.

- **Recall**: of the general-sample papers OpenAlex places in the country, the share the filter finds.
- **Precision**: of the papers the filter matches, the share OpenAlex places in the country. OpenAlex often
  misses real addresses (for Austria, most "false hits" were Vienna addresses), so the last column also counts a
  paper as right when one of its PubMed addresses ends with the country name.

| Country | Recall | Precision (general sample) | Precision (60 matched papers, checked) |
|---|---|---|---|
| United States | 94% (n=979) | 98% | 97% (OpenAlex alone 97%) |
| United Kingdom | 97% (n=291) | 97% | 98% (OpenAlex alone 98%) |
| Germany | 97% (n=183) | 99% | 98% (OpenAlex alone 98%) |
| China | 99% (n=1072) | 100% | 100% (OpenAlex alone 100%) |
| Japan | 94% (n=224) | 99% | 100% (OpenAlex alone 98%) |
| France | 96% (n=118) | 97% | 100% (OpenAlex alone 97%) |
| Italy | 98% (n=201) | 99% | 100% (OpenAlex alone 100%) |
| Canada | 95% (n=152) | 97% | 100% (OpenAlex alone 93%) |
| Australia | 96% (n=153) | 97% | 100% (OpenAlex alone 98%) |
| Spain | 97% (n=122) | 99% | 98% (OpenAlex alone 97%) |
| Netherlands | 99% (n=89) | 99% | 100% (OpenAlex alone 98%) |
| South Korea | 97% (n=104) | 100% | 100% (OpenAlex alone 100%) |
| India | 99% (n=153) | 98% | 100% (OpenAlex alone 100%) |
| Brazil | 97% (n=91) | 98% | 100% (OpenAlex alone 97%) |
| Sweden | 97% (n=58) | 98% | 100% (OpenAlex alone 100%) |
| Switzerland | 93% (n=81) | 96% | 100% (OpenAlex alone 95%) |
| Belgium | 93% (n=45) | 100% | 98% (OpenAlex alone 98%) |
| Norway | 90% (n=31) | 100% | 98% (OpenAlex alone 97%) |
| Denmark | 100% (n=40) | 100% | 100% (OpenAlex alone 96%) |
| Poland | 95% (n=39) | 100% | 100% (OpenAlex alone 95%) |
| Israel | 100% (n=24) | 100% | 98% (OpenAlex alone 97%) |
| Ireland | 94% (n=34) | 94% | 100% (OpenAlex alone 97%) |
| New Zealand | 100% (n=13) | 100% | 98% (OpenAlex alone 96%) |
| Finland | 88% (n=17) | 100% | 100% (OpenAlex alone 97%) |
| Austria | 100% (n=26) | 93% | 97% (OpenAlex alone 83%) |

What the filters miss: papers with no affiliation in PubMed, papers where PubMed lists only some authors'
affiliations, and addresses without a country ("The University of Tokyo.", "New Haven, CT."). The last is common
in some journal families (JAMA's, for example), so misses are not spread evenly over diseases.

Known false hits left in (each under 1%): German university hospitals use email domains like `uk-essen.de`, which
`UK[ad]` matches (about 4,000 papers, 0.7% of the UK's; a fix would drop as many genuine UK papers in small towns);
"Baja California" (Mexico) and Florida (South Africa) for the US; "Port of Spain" (Trinidad) for Spain.

## Animal filter

PubMed's standard animal filter is `NOT (animals[mh] NOT humans[mh])`: drop papers indexed as animal studies and
not also as human studies. Share of papers kept, 2021–2025:

- All 120 diseases: 96% worldwide (93–99% by country). Largest drops: food-borne trematodes 63% kept, rabies 77%,
  leishmaniasis and schistosomiasis 78%, Chagas 81%, peptic ulcer 81% (H. pylori), ulcerative colitis 86% (mouse
  colitis models).
- All ME/CFS: 99% worldwide; 100% in most countries. China 88% (104 → 92) and South Korea 89% (19 → 17): rodent
  "CFS models", as in `../mecfs_countries/`.
- Effect on the ME/CFS shortfall: 2–6% smaller in most countries (world 13.5× → 13.2×, US 11.0× → 10.7×,
  UK 5.5× → 5.4×), larger in China (31.0× → 32.5×) and South Korea (19.6× → 20.9×).

**The limit**: the filter only works on papers with MeSH terms. MeSH is added only to MEDLINE journals, and with a
delay. Of all PubMed records, 68% added in 2021 are MEDLINE-indexed against 57% of those added in 2025, and the
share with neither `animals[mh]` nor `humans[mh]` rose from 40% to 49%. Papers without MeSH are always kept, so
the filter removes fewer animal papers in recent years and in non-MEDLINE journals. The main counts do not use it
(user's decision, 2026-11-28),
like the 120-disease chart.

## Check: ME/CFS against `../mecfs_countries/`

ME/CFS papers 2021–2025 by whole counting here, against papers whose first or last author is in the country there
(including the TCM and rodent papers that chart leaves out). Whole counting should give at least as many, since it
also counts middle authors and second affiliations. It does in every country: ratio 1.0 (Finland, 3 papers)
to 2.7 (Denmark, 16 against 6); US 303 against 251, UK 176 against 145, Germany 97 against 80, Norway 50 against
39, Australia 93 against 81, China 104 against 95. The world total, 1,084, matches the 120-disease chart.

## Trend and shortfall

Per country, the method of the 120-disease chart (`../expanded/shortfalls.py`): least squares of log10(papers a
year) on log10(DALYs); shortfall = trend ÷ actual. ME/CFS, long COVID and the 90 common worldwide diseases are
measured against the trend of the common worldwide diseases; the 30 mainly low-income diseases against the trend
of all 120. These are the numbers in this README. On the page, every disease is measured against the trend the
reader selects (common worldwide, all 120, or the low-income diseases alone), so the data file also holds each
group's shortfall, range and rank against all three (`refs`). Two changes for small countries:

- Papers a year = (5-year count + 0.5) / 5, so a disease with no papers from that country still has a log. Up to 6
  of 120 diseases have none (Finland, New Zealand), all small tropical diseases. Above 50 papers the + 0.5 changes
  the count by under 1%.
- The 90% range adds counting noise (the ME/CFS count drawn from Gamma(count + 0.5)) to the burden uncertainty and
  the bootstrap of the trend (4,000 draws, seed 3208154413). Finland has 3 ME/CFS papers, so its range is wide.

The world row here gives 13.5× (10.0–18.6); the chart's "All countries" row uses the
120-disease table instead (pulled 2026-11-11, no + 0.5): 13.6× (9.9–18.3), 1st of 121.

## Results with 173 diseases and related research (2026-12-18)

Since 2026-12-18 the chart counts research filed under related terms (the match check, `../expanded/README.md`) and
leaves out hypertensive heart disease, sudden infant death syndrome and pressure ulcers. For the countries:
- `fetch.py --fields` counts every sampled related topic for each country and the EU, without the titles the disease's
  own search finds (`field_papers_by_country_2026-12-18.csv`, 3,321 rows; same PubMed method as the own searches; round 3 of the match
  check added the topics first left unread).
- Each topic adds its country count × the share on topic from the world sample. Titles that two topics share are
  counted for the world only; for a country they are scaled by its share of the first topic.
- These extras are point estimates: the ranges below (the world row too) include the noise of the counts but not the
  uncertainty of the labelled samples. The papers-vs-burden scatterplot's own world figure includes both: 13.6×
  (9.5–19.2), against 13.5× (9.5–19.4) here.
- Effect: most countries' trends rose, as the world trend did (other diseases gained papers; all ME/CFS gained few:
  its related topic, "chronic fatigue" and "post-exertional malaise" without ME/CFS in the title, is mostly about
  fatigue in other diseases and adds about 9 papers a year worldwide). So the ME/CFS shortfall rose in every country by
  about the same factor as in the world (10.4× → 13.6×), and the order of the countries barely changed.

All ME/CFS papers 2021–2025 (whole counting, with its related topic), its shortfall against the country's own
common-worldwide trend with global burden (90% range), its rank among the 173 diseases + itself, and the shortfall with national burden:

| Country | ME/CFS papers | Shortfall (global burden) | Rank | Shortfall (national burden) |
|---|---|---|---|---|
| India | 11 | 49.2× (28.7–94.4) | 1 | – |
| China | 108 | 30.0× (19.2–47.9) | 3 | – |
| Brazil | 10 | 26.1× (14.9–52.0) | 2 | – |
| Italy | 29 | 24.1× (15.5–39.6) | 5 | 25.4× (16.7–40.8) |
| South Korea | 21 | 18.8× (11.1–33.8) | 4 | 20.4× (12.3–35.5) |
| Japan | 43 | 17.4× (11.1–29.0) | 6 | 16.0× (10.6–24.9) |
| Finland | 4 | 17.3× (8.5–51.4) | 7 | 15.7× (7.6–44.1) |
| Switzerland | 14 | 16.4× (9.9–30.4) | 4 | 17.8× (10.8–33.0) |
| France | 26 | 15.8× (9.9–26.3) | 6 | 16.0× (10.1–26.1) |
| World (all papers) | 1,128 | 13.5× (9.5–19.4) | 4 | – |
| United States | 310 | 11.2× (7.8–16.1) | 6 | 10.5× (7.7–14.3) |
| Denmark | 17 | 11.1× (6.5–20.9) | 12 | 10.3× (6.3–18.2) |
| Canada | 56 | 9.4× (6.2–14.9) | 7 | 8.7× (5.9–13.4) |
| Ireland | 9 | 9.3× (5.3–19.0) | 8 | 9.4× (5.3–19.8) |
| European Union | 349 | 9.1× (6.4–13.2) | 8 | 8.7× (6.4–12.3) |
| Belgium | 20 | 8.0× (4.9–13.9) | 12 | 7.9× (5.0–13.7) |
| Sweden | 29 | 8.0× (5.0–13.6) | 16 | 8.0× (5.1–12.9) |
| Israel | 14 | 7.5× (4.6–13.9) | 16 | 8.7× (5.3–15.8) |
| Spain | 70 | 6.9× (4.6–10.5) | 17 | 6.9× (4.8–10.3) |
| Germany | 102 | 6.7× (4.4–10.4) | 21 | 6.2× (4.2–9.1) |
| United Kingdom | 180 | 5.4× (3.8–8.1) | 18 | 4.9× (3.5–6.9) |
| Netherlands | 67 | 5.3× (3.4–8.3) | 28 | 5.5× (3.7–8.4) |
| Poland | 38 | 5.1× (3.4–8.2) | 33 | 4.7× (3.2–7.2) |
| Australia | 95 | 4.8× (3.2–7.2) | 20 | 4.5× (3.1–6.7) |
| Austria | 28 | 4.2× (2.6–7.1) | 38 | 4.5× (2.9–7.3) |
| New Zealand | 21 | 2.5× (1.5–4.2) | 44 | 2.3× (1.5–3.8) |
| Norway | 55 | 1.8× (1.1–3.0) | 66 | 1.8× (1.2–2.9) |

## Results with 176 diseases (pulled 2026-12-17)

Since 2026-12-17 the chart uses every named GBD disease (176; see `../expanded/README.md`). All 180 title searches were
counted again for every country and the EU on 2026-12-17 (`papers_by_country_2026-12-17.csv`; the cache is now one
file per pull date, so a new pull counts everything afresh). National burden: all 176 diseases have national GBD
figures for the 24 countries that had them before (Brazil still has none). Method unchanged. Below: All ME/CFS
papers 2021–2025 (whole counting), its shortfall against the country's own common-worldwide trend with global burden
(90% range), its rank among the 176 diseases + itself, and the shortfall with national burden. The sections after this
one describe the 120-disease pull of 2026-11-28. (Before the match check of 2026-12-18.)

| Country | ME/CFS papers | Shortfall (global burden) | Rank | Shortfall (national burden) |
|---|---|---|---|---|
| India | 11 | 34.2× (20.0–67.8) | 4 | – |
| China | 104 | 24.0× (15.4–38.0) | 9 | – |
| Brazil | 9 | 20.9× (11.5–42.7) | 4 | – |
| Italy | 27 | 18.6× (11.7–30.8) | 8 | 19.7× (12.6–32.2) |
| Finland | 3 | 16.6× (7.5–52.7) | 9 | 15.3× (7.1–53.5) |
| South Korea | 19 | 15.1× (8.7–28.3) | 10 | 16.9× (10.2–30.8) |
| Japan | 43 | 12.5× (7.9–20.8) | 15 | 12.0× (7.9–18.9) |
| France | 24 | 12.1× (7.5–20.6) | 12 | 12.6× (8.0–20.7) |
| Switzerland | 14 | 11.5× (6.8–21.5) | 8 | 12.8× (7.8–23.2) |
| World (all papers) | 1,084 | 10.4× (7.4–15.2) | 8 | – |
| Denmark | 16 | 8.4× (4.9–15.8) | 19 | 8.2× (4.9–15.0) |
| United States | 303 | 8.1× (5.6–11.7) | 14 | 7.5× (5.4–10.4) |
| Canada | 53 | 7.2× (4.7–11.4) | 18 | 6.9× (4.6–10.5) |
| European Union | 330 | 7.0× (4.8–10.4) | 20 | 6.7× (4.8–9.5) |
| Ireland | 9 | 6.6× (3.7–13.9) | 20 | 6.9× (3.9–14.2) |
| Sweden | 28 | 6.2× (3.8–10.5) | 26 | 6.4× (4.1–10.6) |
| Belgium | 19 | 5.9× (3.6–10.3) | 27 | 6.0× (3.8–10.1) |
| Israel | 14 | 5.3× (3.2–9.7) | 30 | 6.2× (3.8–11.3) |
| Spain | 69 | 5.0× (3.3–7.9) | 33 | 5.2× (3.5–7.6) |
| Germany | 97 | 5.0× (3.3–7.7) | 37 | 4.7× (3.2–6.9) |
| United Kingdom | 176 | 4.1× (2.8–6.1) | 28 | 3.7× (2.6–5.2) |
| Netherlands | 63 | 4.0× (2.6–6.4) | 37 | 4.4× (2.9–6.9) |
| Poland | 36 | 3.9× (2.5–6.1) | 47 | 3.5× (2.4–5.4) |
| Australia | 93 | 3.6× (2.4–5.4) | 31 | 3.5× (2.4–5.1) |
| Austria | 27 | 3.0× (1.9–5.1) | 50 | 3.3× (2.0–5.5) |
| New Zealand | 21 | 1.8× (1.1–3.1) | 62 | 1.7× (1.1–2.9) |
| Norway | 50 | 1.4× (0.9–2.4) | 78 | 1.5× (1.0–2.4) |

## Results (global burden, pulled 2026-11-28, 120 diseases)

All ME/CFS against each country's own trend, 90% range, and its rank among the 120 diseases + itself
(1 = furthest below):

| Country | ME/CFS papers 2021–2025 | Shortfall | Rank |
|---|---|---|---|
| India | 11 | 44× (26–82) | 1 |
| China | 104 | 31× (21–48) | 4 |
| Brazil | 9 | 27× (15–54) | 1 |
| Italy | 27 | 25× (17–40) | 2 |
| Finland | 3 | 22× (9.9–75) | 4 |
| South Korea | 19 | 20× (12–34) | 7 |
| France | 24 | 17× (11–27) | 3 |
| Japan | 43 | 16× (11–26) | 7 |
| Switzerland | 14 | 15× (9.5–27) | 2 |
| **All countries** (120-disease table) | 1,084 | 14× (9.9–18) | 1 |
| Denmark | 16 | 11× (6.9–21) | 9 |
| United States | 303 | 11× (8.1–15) | 5 |
| Canada | 53 | 9.7× (6.7–15) | 9 |
| Ireland | 9 | 8.9× (5.1–17) | 4 |
| Sweden | 28 | 8.3× (5.4–14) | 13 |
| Belgium | 19 | 8.1× (5.2–14) | 9 |
| Israel | 14 | 7.1× (4.4–13) | 14 |
| Germany | 97 | 6.5× (4.6–9.5) | 16 |
| Spain | 69 | 6.4× (4.5–9.5) | 18 |
| Netherlands | 63 | 5.6× (3.7–8.6) | 16 |
| United Kingdom | 176 | 5.5× (4.0–7.7) | 9 |
| Poland | 36 | 5.1× (3.4–7.8) | 23 |
| Australia | 93 | 4.8× (3.4–6.9) | 11 |
| Austria | 27 | 4.2× (2.7–6.8) | 26 |
| New Zealand | 21 | 2.4× (1.5–4.0) | 34 |
| Norway | 50 | 1.9× (1.2–3.0) | 47 |

- Every country falls short. Norway is closest: its 50 papers are 1.9× below its trend (1.2–3.0).
  New Zealand (2.4×), Austria (4.2×) and Australia (4.8×) follow.
- India (44×), China (31×) and Brazil (27×) are furthest below. Italy (25×), Finland (22×), France (17×),
  Japan (16×) and Switzerland (15×) are the high-income countries furthest below.
- All countries together (13.6×) are further below than most single high-income countries, since many countries
  publish almost nothing on ME/CFS. The UK (5.5×) and Germany (6.5×) are below the US (11×).
- Against the common worldwide diseases the trend slope is 0.36–0.54 and R² 0.24–0.40; a single trend per country is rough.
- Before 2026-11-28 the trend was fitted over all 120 diseases; shortfalls were about 15–30% smaller (world 10.3×, UK 4.4×,
  US 8.4×, Norway 1.4×) and the order much the same.

## National burden (view 2)

Each country's papers against its own DALYs (GBD 2023). `analyse.py` reads every IHME file in `gbd/` other than the
two global ones and checks them against the global files: Global rows must be identical (same GBD release), one
year (2023), all ages, both sexes, every needed cause for every country, and national sums no larger than the global
value. A country gets a national view only when it has all 122 causes.

Two national downloads (2026-11-28), both GBD 2023, DALYs and deaths, Number, Percent and Rate:

- `gbd/IHME-GBD_2023_DATA-21801e9a-1.csv`: 24 countries (no Brazil) and 23 other places, the 176 causes of the
  first global download. Its 948 Global rows equal the global file exactly.
- `gbd/IHME-GBD_2023_DATA-7db2ce7b-1.csv`: all 25 countries (and 7 other places), the 173 causes of the second
  global download, which hold the other 37 causes used here.

Together they cover all 122 causes for 24 countries. **Brazil** still lacks the 85 causes of the first download, so
it has no national view yet: one more download with Brazil only and the cause list of the first national download
fills it. Brazil is not in the ME/CFS model either, so it would get no ME/CFS point in that view.

Diseases with no burden in a country (0 DALYs; mostly tropical diseases: lymphatic filariasis, onchocerciasis,
hookworm, trachoma, yellow fever, African trypanosomiasis and others) cannot go on a log scale and are left out of
that country's fit: 6 (China, India) to 15 (Finland) of the 120.

### Results (national burden)

All ME/CFS against each country's own trend, for the 22 countries the ME/CFS model covers:

| Country | National burden: shortfall | Rank | Comparators | Global burden: shortfall |
|---|---|---|---|---|
| Italy | 27× (18–43) | 1 | 108 | 25× |
| South Korea | 23× (14–41) | 2 | 112 | 20× |
| Finland | 21× (9.6–70) | 2 | 105 | 22× |
| France | 17× (11–28) | 2 | 109 | 17× |
| Switzerland | 17× (10–29) | 2 | 107 | 15× |
| Japan | 16× (11–24) | 5 | 110 | 16× |
| Denmark | 11× (6.7–20) | 4 | 106 | 11× |
| United States | 11× (8.2–15) | 2 | 110 | 11× |
| Canada | 9.6× (6.5–14) | 4 | 107 | 9.7× |
| Ireland | 9.4× (5.5–19) | 2 | 106 | 8.9× |
| Israel | 8.8× (5.4–16) | 5 | 109 | 7.1× |
| Belgium | 8.5× (5.4–14) | 7 | 106 | 8.1× |
| Sweden | 8.5× (5.5–14) | 6 | 106 | 8.3× |
| Spain | 6.7× (4.7–10.0) | 9 | 111 | 6.4× |
| Germany | 6.3× (4.4–9.0) | 8 | 107 | 6.5× |
| Netherlands | 5.9× (4.0–9.0) | 7 | 107 | 5.6× |
| United Kingdom | 5.2× (3.9–7.2) | 5 | 107 | 5.5× |
| Poland | 5.2× (3.5–7.6) | 12 | 107 | 5.1× |
| Australia | 4.8× (3.4–6.8) | 7 | 109 | 4.8× |
| Austria | 4.5× (2.9–7.3) | 16 | 109 | 4.2× |
| New Zealand | 2.3× (1.5–3.9) | 25 | 108 | 2.4× |
| Norway | 2.0× (1.3–3.1) | 30 | 107 | 1.9× |

- National and global burden give almost the same result: Norway 2.0× (global 1.9×), UK 5.2× (5.5×), US 11× (11×),
  Italy 27× (25×). Slopes 0.33–0.56, R² 0.32–0.52 against the common worldwide diseases.
- With one trend over all 120 diseases, national slopes were flatter (0.26–0.39): tropical diseases with a tiny
  national burden (imported cases: 0.1 DALYs of leishmaniasis in the US), on which rich countries still publish,
  sat far left and pulled the line. Measuring ME/CFS against the common worldwide diseases removes that pull.

ME/CFS and long COVID have no GBD estimate. In the national view, their burden is the national figure of the ME/CFS
model (`../global_burden/`, CCC, both post-COVID routes averaged), which uses each country's age structure,
infection history before Omicron and vaccination. It covers 22 of the 25 countries (Japan, South Korea and Israel were
added to the model on 2026-11-28, without changing its other numbers). China, India and Brazil are not in the model and
get no ME/CFS or long COVID point in the national view (no population-share estimate, at the user's request), so
they are left off the national ME/CFS ranking. The points are drawn as rings and marked as estimates. All 120 comparator diseases have GBD estimates.

## Shortfall list by country (added 2026-12-14)

The "Diseases ranked by shortfall" list on the topic page (called "Largest papers shortfalls" before v118) has its own country picker and burden switch (they share the
scatter plot's choice). For a country it lists every disease against that country's trend. `analyse.py` also gives
the 120 diseases 90% ranges there (`rng` in the JSON), with the method used for ME/CFS above: bootstrap of the trend's
diseases, burden from a lognormal fitted to the GBD 95% interval, count from Gamma(count + 0.5). They come from a second
random stream (`RANGE_SEED`), so every earlier number stayed the same. They are stored as round(100 × log10) to keep
the page light, and the build leaves them out of the homepage and the country pages, which don't show the list
(`"page_only_keys"` in `catalog.json`). The world list keeps the ranges from `../expanded/shortfalls.py`, which
also redraws the burden and counts of the diseases behind the trend, so the two methods differ a little.

## European Union (added 2026-12-14)

The picker also offers the **European Union** as one unit. It is 14 member states: Austria, Belgium, Denmark, Finland,
France, Germany, Greece, Ireland, Italy, the Netherlands, Poland, Portugal, Spain and Sweden. These are the members
with both a national GBD file in `gbd/` and a figure in the ME/CFS model, about 85% of the EU's people. The other 13
(Bulgaria, Croatia, Cyprus, Czechia, Estonia, Hungary, Latvia, Lithuania, Luxembourg, Malta, Romania, Slovakia,
Slovenia) have neither, so they are left out of both papers and burden. This was the user's shortcut: use the data
already here.

- **Papers**: one PubMed search per disease that ORs the 14 country filters (`countries.EU`), so a paper counts once
  if any author is in one of the 14. Greece (`Greece[ad]`) and Portugal (`Portugal[ad]`) have filters only for this.
  "Greece" also matches Greece, New York: at most 56 of 57,472 Greek papers 2021–2025 name New York and no Greek
  city. `python3 -I burden_countries/fetch.py --eu` adds the 124 EU rows (country code `EU`) to the newest
  `papers_by_country_<date>.csv`. **The EU rows were pulled on 2026-12-14**, the other rows on 2026-11-28. A second
  pull gave the same 248 counts.
- Adding up the countries' own counts would count papers by teams from two member states twice. For the 12 members
  that also have their own rows, the sum is on average (median) 22% higher than one search over all 14: 418 against 330 for
  ME/CFS, 2,577 against 2,239 for long COVID.
- **Burden**: the sum of the 14 countries' GBD DALYs, cause by cause (bounds summed too, as for causes summed within
  one country). ME/CFS and long COVID: the sum of the 14 national medians, 5th and 95th percentiles of the model.
  Summing percentiles treats the countries' errors as moving together, which is close to true for the model, since
  its countries share most uncertain inputs. All ME/CFS: 803,000 DALYs (463,000–1,430,000).
- Analysis as for any country: the EU's own trend of common worldwide diseases. Adding the EU left every earlier
  number unchanged (the EU's random draws come last).

| EU (14 members) | ME/CFS papers | National burden: shortfall | Rank | Global burden: shortfall |
|---|---|---|---|---|
| All ME/CFS | 330 | 9.2× (6.8–12.7) | 4 of 111 | 9.2× (6.7–12.7) |
| Classic ME/CFS | 287 | 7.7× (5.2–11.7) | 4 | 7.6× (5.0–11.4) |
| Long COVID, incl. post-COVID ME | 2,239 | 1.4× (1.0–1.8) | 35 | 1.4× (1.1–1.9) |

Trend (national burden): slope 0.43, R² 0.47; 111 of the 120 diseases have EU burden above 0. The EU's 9.2× is
in the middle of its members (Austria 4.5× to Italy 27×). It is not an average of them: the EU's trend and ME/CFS
count are made from its total output, so the countries that publish most weigh most.

## Caveats

- Whole counting favours countries that collaborate a lot: a paper with authors in 10 countries counts 10 times.
  This matters less here because each country is compared only with itself.
- Global burden asks how each country divides its research across the world's diseases. Diseases mainly in
  low-income regions sit low for rich countries partly because their burden is elsewhere; the national view answers
  the other question (research against the country's own burden).
- Title searches, burden and groups are those of the papers-vs-burden scatterplot (176 diseases since 2026-12-17, 173 with related research since 2026-12-18), with the same
  caveats (`../expanded/`).
- Papers titled only "long COVID" are not in the ME/CFS count.
- Small countries have few ME/CFS papers (Finland 3, India 11, Ireland 9, Brazil 9), so one more or fewer
  study moves their shortfall a lot. The ranges show this.
