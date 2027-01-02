# ME/CFS in each country

Question: for one country, how many people have ME/CFS and long COVID, how ill are they, how far does the
country's research fall short of its burden, and how much does it spend? One page per country,
`docs/country-<iso code>.html` (for example `country-nl.html`), each with a panel that downloads as one image.

## Files

- `profiles.py` → `country_profiles.csv`: one row per country. It reads the newest output of other folders and
  types in no numbers itself, so the pages follow when any of them is re-run. `tools/build_catalog.py` runs it on
  every build, so a rebuild is all that is needed after a new model run, papers pull or funding update.
- The pages are built by `tools/build_catalog.py` (`country_body()`). They reuse the panels of the topic pages:
  the 120-disease papers scatter, ME/CFS papers by country and the biomedical R&D bars, each opened on the country
  (`window.PAGE_COUNTRY`), plus the funding-over-time chart where one exists (US, Netherlands).

## Where each number comes from

| Column | Source |
|---|---|
| `me_*`, `me_classic`, `me_post_covid` | [Rozendal, 2026. ME/CFS burden model.](https://data.howtosolveadisease.org/global-burden.html) (`../global_burden/`), CCC, 2026, both post-COVID routes averaged: median and 90% range |
| `sev_*_pct` | The model's severity mix for CCC (`MIX` in `../global_burden/me_model.py`; DecodeME and European ME Alliance surveys). The same in every country |
| `lc_*` | The model's all long COVID for the country; `lc_*_pct` is its split by limitation (ONS survey, winter 2023–24), the same in every country |
| `children_u15`, `me_u15*`, `lc_u15*` | Same model: children under 15 (its first age band) in 2026, and those with ME/CFS (classic + post-COVID, both routes averaged) and with long COVID: median and 90% range. The page splits them by severity with the adults' mix (the model has no separate mix for children) |
| `both_daly` | Same model: DALYs of ME/CFS and long COVID together, post-COVID ME counted once (`mix_daly`). Shown in the panel where there is no money figure |
| `lc_without_me` | Median of all long COVID minus median of post-COVID ME. Rough: the model does not give this per country |
| `papers_*` | `../burden_countries/`: ME/CFS (classic + post-COVID) papers 2021–2025 with an author in the country, and how many times fewer than the trend of common worldwide diseases predicts for its burden, with 90% range. National burden where GBD has it, else global (`papers_burden`). `papers_gap_rank` is 1 for the smallest shortfall |
| `money_*` | `../funding_over_time/`: dedicated ME/CFS and long COVID money in the current year, or the newest earlier year with an ME/CFS figure (US: NIH RCDC plus RECOVER spread evenly; Netherlands: ZonMw PAIS budget, set beforehand), its share of the health research grants budget, and ME/CFS money per person with ME/CFS |
| `*_daly*` | Disease burden in healthy years lost a year (DALYs), same model: `me_daly` all ME/CFS, `me_classic_daly`, `me_post_covid_daly`, `lc_daly` all long COVID with post-COVID ME at the ME/CFS weight, `lc_without_me_daly` = `lc_daly` − `me_post_covid_daly` (medians, rough). For the Euler diagram's Disease burden view |
| `rnd_*` | `../funding/biomedical_rnd_2024.csv`: public biomedical R&D budget as % of GDP |

The page cites the model as "Rozendal, 2026. ME/CFS burden model.", linked to the global burden page: the one
citation used everywhere on the site (`MODEL_CITE` in `../tools/build_catalog.py`).

## Countries

24: every country the model gives a national figure for. China, India and Brazil have no page (no national
estimate, by choice). Portugal and Greece have no papers figure (not in the papers-by-country pull); Belgium,
Denmark, Switzerland, Israel, New Zealand and Greece have no R&D budget figure. Only the US and the Netherlands
have a figure for dedicated research money so far.

## Homepage link

The homepage shows "ME/CFS in <country> →" for the visitor's country. The country Vercel reads from the visitor's IP
address decides (`docs/api/country.js`, which returns only the two-letter code and stores nothing). Until it answers,
or if it fails, the page guesses only when the guess is safe: the browser's language region (for example nl-NL) if
that country's clock matches the device's, or the time zone's country if no other listed country keeps the same clock.
Time zones alone are not enough: Amsterdam, Berlin and Stockholm keep the same clock, and tablets often carry another
country's zone. Without a safe guess it says "ME/CFS in your country" and opens the list of countries.

## Share link

https://data.howtosolveadisease.org/mycountry opens the reader's own country page, from the same IP lookup
(`docs/mycountry.html`). If there is no page for their country, or the lookup fails, it shows the list.

## Caveats

- The patient numbers are model estimates for rich countries, adjusted for each country's ages, COVID waves and
  vaccination. They are not counts, and the ranges are wide.
- Severity and long COVID limitation are not measured per country.
- Research money covers dedicated programmes only, not ME/CFS projects funded through general calls.

## Dutch copy

`docs/country-nl-nl.html` is the Netherlands' page in Dutch. `dutch.py` makes it from the finished English page on every build, so the
numbers are always the same. The build names any English text that no longer has a translation.
