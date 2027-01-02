# Working in pais-data

## Branches
- `main` is the only long-lived branch. Each session's work should end up merged into `main`.
- Start new work from the latest `main`. When a session's work is finished and committed, merge it
  into `main` (ask first if the user hasn't said to).
- On 2026-11-25 all session branches were merged into `main` except `ccr-12a2e595-h65a6a`.
  That one holds a single commit (34f0494) that pooled Crohn's and UC into one IBD query. The
  later work replaced it by plotting Crohn's and UC separately, so it was left out on purpose.
  The other old `ccr-*` branches are fully contained in `main` and can be deleted.
- `claude/sweet-mccarthy-newgz2` (2026-12-17) was left out on purpose, at the user's request: two commits (c15e413,
  41b48d3) that compared the global ME/CFS model with the AIHW's Australian Burden of Disease Study 2026 (a paragraph
  under "How much health is lost", a table in `global_burden/README.md`). Don't merge it.

## Catalog page
- `docs/index.html` and the catalog section of `README.md` are generated. Do not edit them by hand.
- The site lives at https://data.howtosolveadisease.org/ (v56; `"site"` in `catalog.json`). Vercel (project `pais-data`,
  the user's account, where the domain was bought) deploys `main`. The project's Root Directory (dashboard setting) is `docs`, so only `docs/` is served and Vercel
  reads `docs/vercel.json`, not a file at the repo root (tested 2026-12-04 with deliberately broken configs on a branch).
  Vercel functions go in `docs/api/`; `docs/vercel.json` names each one under `"functions"`, so a build fails if one
  is not found. Vercel domains: howtosolveadisease.org redirects (308) to data; www redirects (307) to the
  Substack until the user pays for Substack's custom domain, which will then take over www. `"blog"` is
  https://www.howtosolveadisease.org/ so links keep working after that switch. (The project also lists
  viralpersistence.substack.com, added by the user as the redirect target; it can never verify, which is harmless.)
- Analytics (v82): Vercel Web Analytics is on in the Vercel project. `ANALYTICS` in `tools/build_catalog.py` puts
  Vercel's script (`/_vercel/insights/script.js`, served by Vercel on the site's domain) in every real page; not in
  the redirect stubs or the artifact copy. Visits count only once the change is on `main` (production). Vercel's AI
  had opened PR #1 that hand-edited the generated pages (lost on the next build); it is replaced by this.
- Preview (user's request: give this link every session, after pushing): Vercel builds every pushed branch at
  https://pais-data-git-<branch>-siebes-projects-7201c0c3.vercel.app/ (e.g. `.../research-vs-burden.html`); it needs the user's
  Vercel login. Long branch names are cut and hashed: read the exact URL from the "Vercel Preview Comments" check run
  (`gh api repos/ebise-wq/pais-data/commits/<sha>/check-runs`); Vercel's build result is in the commit statuses. Chart PNGs load from the branch there since v162 (`PREVIEW_JS`; the build writes in the branch it ran on, so build on the branch and push the PNGs), and from `main` if the branch lacks them.
- GitHub Pages still serves `docs/` from `main` at https://ebise-wq.github.io/pais-data/ ; a script at the top of every
  page (`MOVE_JS`) sends visitors there on to the same page on the new domain, and the canonical tags point there.
  The page loads chart images from raw.githubusercontent.com on `main`, so a new chart shows only after it is
  merged into `main`.
- Every chart and data file must have an entry in `catalog.json` (title, one-line description,
  the script that makes it). Mark superseded items with `"old": true` instead of deleting them.
- After adding or changing outputs, run `python3 -I tools/build_catalog.py` and commit the result. The data files' "updated"
  dates come from git history: in a shallow clone run `git fetch --unshallow origin` first, or they come out wrong (v168).
  `--check` exits non-zero if any chart or data file is missing from the catalog.
- A section with `"hidden": true` stays in `catalog.json` (so `--check` passes) but is left off the
  page and the README. The first 13-disease comparison is hidden this way at the user's request.
- A chart can carry a `"toggle"`: one or a list of other PNGs with the same layout, each with a button
  label. The page shows a switch between them. Draw all views from one function so they line up.
- For two or more independent switches, a chart carries `"switches"` (a list; each is a list of button
  labels, and a switch with one label is an on/off pill) and `"views"`, a map from the chosen option of each
  switch ("1,0") to its PNG; the default (all zeros) is `"file"`. The trials chart uses this: drug trials /
  all trial types, and a "Commercial sponsor" pill.
  On phones (≤560px) the switches are compact (smaller text and padding, v72, user's request) so two short ones
  share a row; the framing stacked chart's three switches take two rows at 390px.
- `"solid": true` on a chart means each of its PNGs has a copy on the page's green glow at `<folder>/solid/<name>`
  (charts on the page are transparent). The page links it as "Solid background" under the chart and in the
  full-size view. Chart scripts write both with a `save(fig, path)` helper.
- The build writes `docs/index.html` (overview) and one page per section (`docs/<section id>.html`).
- Topic pages (v28) are one reading column (52rem) with one chart per row, also on desktop, at the
  user's request; side-by-side grids inside fragments are forced to one column there. Charts on desktop
  should be landscape: `"wide": true` on a chart means each of its PNGs (and solid copy) has a landscape
  copy at `<folder>/wide/<name>` (solid: `<folder>/wide/solid/<name>`), shown on topic pages at
  ≥800px via `<picture>`; switches, "Full size", "Solid background" and the full-size view follow the shape
  on screen. The trials chart (all four views) and the sex scatter have wide copies; portrait charts
  without one are capped at 82vh on desktop. Interactive charts draw landscape at ≥700px wide.
- The overview is kept clean at the user's request (v16): each topic shows its question, the lead page's main chart and, under
  it, "Open page →". No section title between question and chart (v170: "double titles"), so the chart's own title must say
  what it is (ME/CFS, the funder). No findings, chart captions,
  README links, data files, earlier versions or subsection links; those are on the topic pages. PNG
  charts show without their caption card, and the explanation lines inside interactive fragments
  (`bvr-sub`, `fnd-sub`, `fnd-note`, `py-sub`, `pme-lede`, `hint`) are hidden by CSS under `.overview`.
- Page text (v137, user's choice "B: Short" from mockups): `"finding"` is a list of 2–3 short paragraphs (first = plain
  opening line; `*bold*` for key words), `"how"` a list of [label, text] folded under "How this was counted" with the README
  links (`intro_html()`). About 40–80 words before the chart; ranges, R², weighting and definitions go in `"how"`. Plain
  English for outsiders: say "trend line", "years of healthy life lost"; no rule numbers, file names or random seeds. Text is
  soft grey-green (`--soft`, first line `--soft-2`, bold `--strong`), never near-white `--ink` (headings only). Caveats in
  fragments are a `.qa` block: each caveat a question that opens.
- Texts between panels (v140, user's request): a panel that the page's opening text doesn't introduce gets a short text
  section before it (`<div class="finding bridge">`, 1-2 short paragraphs: why the next chart, how to read it, what stands
  out). Never put introductions inside a panel: tried in v139, the user called it clutter. On `research-vs-burden`
  (three, in `expanded/burden_interactive.html`), `framing` (one, before the paper types; v141) and `sex` (one, before the groups; v142). Be conservative (user):
  add none where the page already has text or the context isn't needed; if in doubt, ask first.
- Don't retell the chart in the text (v142, user's request; opening texts and texts between panels): no lists of values or
  peaks the reader can see in the graph. Say why it matters, how to read it and the main point, with one or two key numbers
  at most, for the same period as the chart's labels. Typed numbers need a check after a data change.
- Brand (v169, user's request): the overview's only header is "How To Solve A Disease?" (`"subtitle"` in `catalog.json`; its
  question mark takes the accent colour), on one line at every width, with `"tagline"` under it ("Data and graphs on ME/CFS,
  Long Covid, and 173 other diseases") and the blog button beside that. "Data & Graphs" (`"title"`) remains in page
  titles and link previews.
- Blog links (v43): the blog is the Substack (https://viralpersistence.substack.com/; siebepersists.substack.com is only the
  user's profile), linked through `"blog"` in `catalog.json` = https://www.howtosolveadisease.org/, which redirects there. The
  overview has a "Read the blog →" button with a mint outline ("Blog →" on phones); the user wants it kept (v169). Topic pages have "Blog →" at the right of the "← All topics"
  row; every footer has "Blog: How To Solve A Disease?". Blog links open
  in the same tab (one site with the blog), except in the artifact copy. The user plans to move to their own domain
  (blog at www.howtosolveadisease.org on Substack, this site at data.howtosolveadisease.org on Vercel; done in v56).
- Header in two columns from 820px wide (v89, user's request: it sat on the left while the chart below spans the page):
  title, blog line and byline on the left (`.hero-l`), the country link at the right, level with the byline; the title
  and blog line shrink with the screen on tablets so the title stays on one line; the country list opens over the page.
- Overview on phones (≤560px, v168–v170, user's request: the first screen showed no data, then "still a little cluttered"):
  one-line title, subtitle with the Blog button beside it, one slim country row with "Others", the byline and date in the
  footer, the contents bar fixed and shown only once the header has scrolled away (`.toc.show`). CSS block in `COUNTRY_CSS`
  (`.ph-only` / `.ph-no` for texts).
- Too many options on panels (user, v169–v170: wants it cleaner without hiding choices behind a button). The papers-vs-burden
  scatterplot has its choices as words in its title: "Papers ▾ vs disease burden, all countries ▾" (`.bvr-w`, `popup()`), and
  above the plot what the vertical axis counts and Log / Linear (`.bvr-axr`). The burden switch shows only with a country
  picked. No zoom buttons: linear opens at 4× (`start` in `plotZoom.view`) with a "Show all" button; tapping Linear again goes
  back to 4×. Downloads use the plain title (`data-title`). On the overview the legend sits under the plot with shorter names
  (`SHORT`) and no trend line choice (that is on the topic page).
- Same pattern elsewhere (v171, the user liked it): the shortfall list, the NIH / Horizon Europe scatterplot and its list
  ("NIH ▾ funding vs US burden ▾"; linear opens at 4× with "Show all"), Ratio / Absolute as plain words above the axis, legends
  under the scatterplots on every page. PNG charts show no second title or file path under the image, panels no second
  source line, the licence text in the footer is folded (`#licence` links open it), and topic pages name only "How To Solve A
  Disease?" at the top (links to the overview).
- Country pages are calmer (v171, user's request): no "At a glance", no child figure per severity level, one line for share and
  range. The square download keeps everything (`.cp-sq` = square only, `.cp-pg` = page only). The ME/CFS-papers-by-country
  and R&D panels became picture cards under "Compare countries"; they open their page on that country (`?c=NL`, `OPEN_ON`).
  Subtitle of the scatterplot only when there is something to warn about; no trend line choice.
- Under the overview header: "By Siebe Rozendal" with links to X and LinkedIn (from `"author"` in `catalog.json`)
  and "Last updated" (the build date).
- Contents (v19): one slim bar under the header, sticky while scrolling and collapsed by default, in
  plain regular-weight text. It names the section in view; tapping it opens the list of sections over
  the page. (A headline number per section, v16-17, and an open list at the top, v18, were dropped at the
  user's request.) Topic pages have the same bar at the top (v25), not sticky, naming the current page; its
  links open the other topic pages. The user may later want search, tags and filters here; keep it simple
  until asked.
- In titles, the part after the first comma ("120 diseases", "2024") is shown small.
- A section can carry `"interactive"` (an HTML fragment plus its JSON data), e.g. the 120-disease
  burden charts in `expanded/burden_interactive.html`. Its CSS classes and ids start with `bvr-` so
  they don't clash with the page. The parts between `<!-- more:start -->` and `<!-- more:end -->`
  (replaced by a link) and between `<!-- page-only:start -->` and `<!-- page-only:end -->` (dropped)
  show on the topic page only. The headline-number boxes were removed at the user's request (v25).
  Its scatter plots use their own exporter (`window.DL_CUSTOM`), which redraws the chart off screen for
  the square version.
  Solid copies and downloads both paint the same glow as the page (light from the top left; `glow()` in
  the chart scripts, `paintBg()` in the fragment).
- Downloads (v29): every interactive chart has one download button (topic pages only) that opens a menu:
  "Square image" (first; 1600 × 1600) or "As on screen". Mark the element to capture with `data-dl="<file
  stem>"`, plus optional `data-dl-skip` (selectors left out, e.g. controls), `data-dl-title` /
  `data-dl-title-from` / `data-dl-sub-from` (a header drawn above), `data-dl-source` and `data-dl-ver` (footer
  line) or `data-dl-custom` (an exporter in `window.DL_CUSTOM`). The page script adds the button, renders the
  element with html-to-image (cdnjs, loaded on first use), and puts it on the page's green glow with
  "Siebe Rozendal · How To Solve A Disease?" under it. No line about the scale or what is hidden. Parts in
  `data-dl-skip` are hidden on the page during the capture (so the image is sized without them); don't
  repeat a legend the chart already labels (e.g. the 131-disease chips). Square lays the element out at
  560px wide first (or `data-dl-square-width`; class `dl-sq` is added so CSS can change the layout, e.g.
  the PAIS diagrams side by side), waits for the charts to redraw, then centres it in the square; the
  120-disease scatter plots redraw to fill it. A cover hides the brief layout change. In a second pass the
  exporter sets `--dl-extra` (the height left over in the square) and fires a resize; charts that draw
  their own height add `window.dlExtra(el)` to it (the 131-disease chart and the funding scatter), so they
  fill the square instead of leaving bands above and below. Text in downloads is a bit larger than on the page
  (titles about 1.65rem; `.dl-capturing` rules in the page CSS; larger canvas header and footer).
  The button is a small icon (v67, user's request, so it takes no line of its own): floated at the right of the
  panel's heading (its first H2-H4 child, else its first child), z-index above the heading, but under it while a
  sticky title is pinned (`.dl:has(+ .stk.stuck)`); the menu opens downwards.
  PNG charts (v73, user's request) get the same icon (`.dl-png`, 28px) over the image's top right corner, level with the
  title drawn in the image: it downloads the solid copy of the view on screen (fetched from raw.githubusercontent.com);
  charts with a wide copy get a menu "Tall (phone)" / "Wide" (file `<name>-wide.png`). v77 (user's request): the PNG icon
  also shows on the overview, and `"square": true` on a chart adds "Square" to the menu: a solid copy only, for downloads,
  at `<folder>/square/solid/<name>` (file `<name>-square.png`; the funding-over-time charts, drawn 8 × 8 in = 2400 px). Keep the top right of chart PNGs
  clear (about 30px square) so the icon doesn't cover a title or subtitle.
- Tap a year (v87, user's request): a PNG chart with `"years": "<folder>/chart_years.json"` gets per-year tap areas.
  The chart script writes, for each tall and wide image, the year columns (fractions of the image width, from
  `ax.transData` after `add_credit`), the plot's top and bottom, and per year `[title, [[name, value, colour], ...],
  note]` (`hotspots()` in `funding_over_time/analyse.py`). The build embeds the chart's part as `data-years`; the page
  script lights the column and shows a pop-up (`.hs-tip`) on click/tap inside the plot; taps on the title or labels
  still open the full-size view. Used by both funding-over-time charts.
  The user's 70-year-old mother should be able to read the labels: in the square download, line and
  disease labels are about 15–17px (131-disease chart, rankings, funding). Inter is embedded in every
  download (`window.dlFonts()` inlines the page's Google Fonts, latin subset). The card's side padding is
  dropped during capture, and the 131-disease chart sizes its label margin from measured label widths.
  The rankings lay out at 700px wide and the funding bars at 720px for the square.
- Y-axis numbers start at the left edge of the chart, in line with the title and other text (user's
  request, v36); the plot starts just after the widest number (measured). Used in the 131-disease
  chart, the funding scatter and the 120-disease scatter plots. Long lists are cut to 15 rows
  in the square image only (user's request): the shortfall rankings show the top 12 plus the 3 other
  groups, the funding bars the largest 15 ("Largest 15 of N shown."); both check for `dl-sq` on their card. Downloads do nothing in
  the claude.ai artifact copy (the viewer blocks them); interactive download buttons are hidden on the overview (PNG
  icons show there since v77).
- Sticky titles (v58, user's request; redone in v61 because a separate bar looked unnatural): when a chart is taller than
  90% of the screen, its own title stays at the top while scrolling through it, looking exactly as it normally does.
  Interactive charts: the heading that is a direct child of the `[data-dl]` element gets class `stk` (position: sticky);
  only while it is pinned (`stuck`) does a cover appear behind it: the page's own glow, fixed to the screen like the body's, plus
  the card's tint, so it matches its surroundings exactly (a flat colour showed as a dark band, v62). PNG charts: the title is
  drawn in the image, so catalog `"sticky_title"` (share of the image height holding the title, measured from the PNG's
  alpha) adds a strip with the top of the same image, laid over it and shown only while pinned (`.stk-img`; set for the
  commercial trials chart). `--stick-top` puts them under the overview's sticky contents bar.
- Download footer: when the credit row is wider than the chart ("As on screen" on a phone), "CC BY 4.0" moves to its own
  line (v58). The scatter plots' own exporters do the same since v157: title, source and credit are fitted to the image's
  width by `dlTitle()`, `dlWrap()` and `dlFoot()` in the page script; use these in any new exporter. The ME/CFS-by-country list lays out at 800px for the square image, so it fills the square.
- Subtitles stay short (user's request, v58): one line of what is plotted; details go in the Caveats list.
- Linear view opens at 4× (v169, user's request), on the NIH / Horizon Europe scatterplot too (v171).
- Scatter plot zoom (v103, user's request): every scatter plot (papers / trials vs burden, NIH / Horizon Europe funding vs
  burden, R&D output vs budget) zooms with the mouse wheel or a trackpad pinch over the plot and with a two-finger pinch on
  phones; a mouse drag (or moving the two fingers) pans; "Reset zoom" (top left of the plot) or a double-click goes back.
  One finger still scrolls the page, and the wheel still scrolls it while the page is already scrolling or the chart is fully
  zoomed out. Shared code: `ZOOM_JS` (`window.plotZoom`) in the head of every page, so it exists before the fragments draw.
  Each chart asks `plotZoom.view(host, key, [x0, x1, y0, y1])` (axis units, log10 on log axes) for the window and calls
  `plotZoom.on(host, plot box, redraw)` after drawing; the zoom resets when `key` (the reader's choices) changes. Unzoomed,
  the charts draw exactly as before (checked: identical SVG). Zoomed: only dots inside the plot, finer ticks, up to 60 names,
  labels keep clear of the reset button; downloads show the zoomed view (file name gets "zoomed").
- An interactive with `"overview": false` shows on its topic page only; the overview gets a link line
  (text from `"more"`). With `"overview": {"html": ..., "pick": {"name": "a/b/c", ...}}` the overview
  shows that small fragment instead, given only the picked parts of the data (slash paths into the JSON).
  The Global ME/CFS burden model (`global_burden/`, data about 380 KB, ids `gme-`, styles under `.gme`)
  uses this: `global_burden/overview.html` shows the model's flowchart (v97, user's request; CCC, both routes, now, medians
  and 90% ranges, downloadable: `data-dl-keep` shows its download button on the overview). The flowchart is one shared file,
  `global_burden/flowchart.html` (`window.gmeFlow()`, classes `gfl-`), put into both fragments by the build's
  `<!-- include:path -->` (in `fill_credit()`, which also fills `__MODEL_URL__`). It must fit on one phone screen (about
  660px at 390px wide, footer included): keep box texts to one or two short lines.
  Its Monte Carlo code is in the repo (`global_burden/me_model.py`, inputs from `build_inputs.py`). Countries added
  later (Japan, South Korea, Israel) draw from their own random generator, so the published numbers don't move.
- A section can carry `"subsections"` (same fields as a section, minus interactive). They show at the end
  of its topic page; `docs/<subsection id>.html` redirects there.
  The WHO ICTRP analysis is a subsection of the 120-disease section this way.
- An interactive's `"data"` can be a map `{"name": path}`; the fragment then gets an object of those
  tables (used by `clinicaltrials/per_year_interactive.html`).
- A data path with `*` means the newest matching file by name (`load_data()`): the PAIS page reads
  `global_burden/pais_draws_*.json`, which `me_model.py` writes with the date of its `OUT`, so a model rerun and a
  rebuild update it (v129). The PAIS page (`pais/burden_me.html`, `pme-`) defaults to 24 high-income countries;
  its editable table is folded at the bottom under a sticky strip with the two shares and mini diagrams.
- No caption cards under current PNG charts, on any page (v172, user's request): `caption` in `catalog.json` is used only for charts under
  "Earlier versions" and in the README. Put what a reader needs in the chart itself, the opening text or `"how"`.
- Data files show in a collapsed block under each section's charts on its topic page.
- A data entry with `"hidden": true` is catalogued but not shown: use it for pipeline inputs whose
  contents already appear in another table (e.g. `sex/sex_labels.csv`, `expanded/cleaned_counts_*.csv`).
- Keep the number of files low: add columns or rows to an existing table rather than a new small file,
  put short tables and search strings in the folder README, and never save the same data in two shapes.
- Link preview (v41, user's choice): every page has Open Graph and X card tags. The card title is
  "Data & Graphs · How To Solve A Disease?" (no quotes; the Substack name joined with no-break spaces, so Signal's
  two title lines beside the image break after "·"; topic pages: "<section> · Data & Graphs"), and the
  description, shown under the image, is "by Siebe Rozendal".
  The overview's image, `docs/preview.png` (1200 × 630), is only the 176-disease papers-vs-burden scatter with ME/CFS and
  long COVID labelled, no title text (also used by /mycountry). Small previews in Signal, WhatsApp and iMessage crop the middle
  630 × 630 square, so labels and axis names stay inside it; only dots reach past it.
  Remake it with `python3 -I tools/make_preview.py` if the title, tagline or data change. It works only once
  merged into `main`, since the tags use the site URL.
  Every other page has its own picture (v109, user's request): `docs/previews/<page>.png`, made by
  `python3 -I tools/make_previews.py` from the built pages (the page's main chart as on its overview card, on the glow,
  no title; country pages: their first panel laid out two by two as in the square download; catalog `"preview"`
  overrides `"thumb"`, e.g. the global model page uses its flowchart). `head()` links a page's picture when the file
  exists. Re-run it after a chart changes (build, make_previews, build), like the thumbnails.
- Search engines (v43): every page has a canonical URL and og:url (from `"site"`), topic pages a description cut
  from their finding (155 characters), and JSON-LD: the overview a WebSite (author a Person whose `sameAs` lists
  the blog, X and LinkedIn), topic pages with data files a Dataset with each CSV as a DataDownload (for Google
  Dataset Search), others a WebPage. The build writes `docs/sitemap.xml` and `docs/robots.txt`; robots.txt only
  counts at a domain's root, so it starts to matter on the user's own domain.
- For AI agents and other readers without scripts (v160, user's request): (1) `expanded/export_table.py` writes
  `research_vs_burden_2021-2025.csv`, the page's current numbers with clear column names, on every build; (2) the builder
  puts the same table as plain HTML in the page's folded "Data table" (`rvb_table()`, `__RVB_TABLE__`; the fragment's
  `table()` redraws it, so keep columns and rounding the same); (3) JSON-LD downloads carry each file's `about`;
  (4) `docs/llms.txt` (`llms_txt()`) from `catalog.json`: a data entry with `"answers"` (a question) is listed at its top as
  the file for that question. Mark a data file `"old": true` once its numbers no longer match the page, so agents don't use it.
- `docs/404.html` (v152) is generated too; Vercel shows it for unknown addresses. Topic page titles are `<h1>`.
- Spelling (v153, user's preference): "Long Covid" everywhere readers see it. `spell()` in the builder and `add_credit()` for
  chart PNGs apply it; data files and script keys keep "Long COVID". "Post-COVID ME" and "COVID-19" stay.
  Same for "Sjögren's" (v155): `spell()` adds the ö, data keep "Sjogren's"; the per-year page's search ignores accents.
- The first topic's title is the question "Which diseases are neglected in research, and by how much?" (v153, user). It is
  not the question of the whole site: most of the site is about ME/CFS and Long Covid, and the tagline says so.
- Bump `page_version` in `catalog.json` whenever the page changes, so the user can tell which
  version is showing.
- The page is also published as a private claude.ai artifact:
  https://claude.ai/artifact/5uV4e1v6e69pmemxP1HQro . To update it, run the build with
  `--fragment <scratchpad>/pais-catalog.html` and republish that file to this URL with the
  Artifact tool, passing every chart PNG in `files` under its repo path.

- Two trends (v52, user's request): in the 120-disease charts ME/CFS, long COVID and the 90 common worldwide diseases are
  measured against the trend of the common worldwide diseases; the 30 "mainly low-income regions" diseases against the
  trend of all 120, or their own trend when common worldwide is hidden (legend toggles). `expanded/shortfalls.py`
  computes shortfalls, 90% ranges, ranks and the comparator-set table into `expanded/burden_interactive_2021-2025.json`.
  v118 (user's request): the comparator-set card ("Does the choice of diseases matter?") is off the page (data kept in
  `sens`); the shortfall list is titled "Diseases ranked by shortfall" (subtitle names papers or trials and the order)
  and sits above the ME/CFS-by-country list. (The "A fix exists" legend button of v118 went with v144, see below.)
  v120 (user's request): the list has a Ratio / Absolute switch (`ABS`, list only; `ctx(m, world, abs)` ranks by `p.ab`
  = trend − actual, a year). Linear axis with 0 at the trend. World ranges from `shortfalls.py` (`ref` [t, sf, p5, p95,
  g5, g95]); country ranges worked out on the page (`absRange()`, same method as `burden_countries/analyse.py` `ranges()`,
  seeded; storing them cost about 100 KB compressed). File names get "-absolute".
  v121 (user's request): the same Ratio / Absolute switch on the ME/CFS-by-country list (`data-a` on `#bvr-c-ctry`; refs
  [sf, p5, p95, rank, g5, g95, ab, rank_ab] from `burden_countries/analyse.py`) and on the NIH / Horizon Europe funding
  list (`nfb-ab`; CSV columns `<view>_g5_<ref>`, `<view>_g95_<ref>` from `nih_funding/analyse.py`; with no funding the
  absolute shortfall is the trend itself, so Horizon Europe's zero rows get rows of their own in that view).
- The question the site answers (user, v145, stated at the top of the fix page): which diseases are neglected in R&D,
  and by how much? For some the neglect is in research; where a fix exists, much of it is in delivery (getting it to
  people). E.g. measles is not neglected in R&D, though research on delivery may still be worthwhile. Don't write
  "the list was fixed beforehand" (it reads as the other "fix"); say "chosen before looking at any rates".
- The fix page's two shortfall lists have the Ratio / Absolute switch and the order arrow too (v149, user's request);
  shared code `window.fxaList` in `fix_page.html` (absolute = actual − predicted, 90% ranges `g5`, `g95` and ranks `rank_ab`
  from `fix_adjust.py`).
- Interactive legends (user, v148: "nearly every panel should have" one): tap an entry to hide it; ME/CFS cycles
  highlighted → blended in (the common colour, normal size, no bold, also in lists: `grp` needs `hl()`) → hidden. The fix
  page's three charts share `window.fxaLegend()` (in `fix_page.html`).
- Diseases with a fix (v121; moved to its own page in v144, user's request: "everything fix-related" on the separate
  page, because a beta tester didn't understand it): `expanded/fix_adjust.py` → `fix_adjusted_2021-2025.json`; page
  `expanded/fix_page.html` (section `fix-exists`, topic "How much research is there?"): a measles example (filled from the
  data by the card script), the scatterplot `fix_scatter.html` (fix diseases yellow, others muted, ME/CFS peach; Papers /
  Trials and "Today / If the fix reached everyone", which slides the adjusted dots to their burden with a line back;
  burden 0 sits in a "0" lane; plotZoom; the x axis starts at the smallest burden shown and widens as the dots move,
  v145; ME/CFS is always named), the list `fix_card.html` (one colour, an arrow from today to if fixed; on
  phones each disease is a tile: name and "20× → 9.0×" on one line, its arrow close below, grid lines only behind the
  arrow, v148), the list `fix_rest.html` (v147,
  user's request: the other 145 diseases and ME/CFS ranked with the 28 left out; same trend line, so one shortfall per
  disease across the site; the 28 stay in the main scatterplot, because redrawing the trend without them moves the others
  only 6–8% for papers, 5–14% for trials: typed in a caveat, recheck after a data change) and tables showing the "rich-country rate" as % of the world rate. The research
  vs burden page has only a sentence and `__CARD(fix-exists)__` (a picture card). Plain words: "Today", "If the fix
  reached everyone", "rich-country rate"; no "A fix exists" tag on screen, no ratio like 0.1.
  The 28 diseases of `match_check.FIX`; rate ratio high-income ÷ world (all ages); below 0.90 (user's cut) the burden is
  world DALYs × ratio, same trend, not refitted. Since v144 every disease there is measured against the common worldwide
  trend, as on the research vs burden page by default. After `shortfalls.py`, re-run `fix_adjust.py` (`fx` in
  `shortfalls.py` gives the 90% range from the same draws). The second table, "Considered but not counted as a fix"
  (`match_check.NOT_FIX`), is `considered` in the JSON. The builder fills `__ROWS(path|fields)__` (picked fields of a
  JSON's rows) for the scatterplot. Trial filters accept plural condition names (Filariases, Cholelithiases, Fibroses;
  v125). `build_data.py` and `fetch_per_year.py` take their date from PULL_DATE (default today, which refetches
  everything): run them with PULL_DATE=2026-12-17.
- Papers and trials scatter plots share one card (v84, user's request) with a Papers / Trials choice (`#bvr-what`,
  `setPT()`), on the overview and the topic page; the card's `data-dl`, `data-dl-custom` and source follow the switch.
  Trials have no country split, so the country picker and burden switch hide in trials view; country pages show papers only (the word can't be tapped).
  The card takes the full width, also on the overview on desktop (v88); on desktop the plot is landscape and at most
  the screen height minus 380px (at least 440px), so the whole card fits on screen.
- Papers by country (`burden_countries/`, no fragment of its own since v52): whole counting by PubMed affiliation for 25
  countries. Part of the 120-disease interactive: the papers-vs-burden scatterplot has a country picker (a small panel, not a
  native <select>, whose phone list was too big; v54). Burden switch (v55, user's request): picking a country switches
  to its national burden automatically (global if GBD lacks it, e.g. Brazil), and the switch can set it back to global (for
  readers who want global burden); "All countries" is always global and hides the switch. A national view hides the
  low-income diseases at first. An "ME/CFS publications shortfall" ranking (by country) sits below it (topic page), with its own copy
  of the same switch (national: all countries row global).
- Legend (v54, user's request): tap a category to hide it; ME/CFS and long COVID cycle highlighted -> blended (mint, like
  common worldwide) -> hidden. All dots are the same size. Trend lines are legend buttons too, shown one at a time
  (common worldwide by default). Selected trend = reference (v56, user's request): every shortfall, range and rank on
  the page (charts, lists, data table, country ranking) uses the trend selected last, for all diseases alike; the ME/CFS
  drop line and shortfall label go to it and show while its line is shown. Lists flip their order with a small arrow button
  above the numbers (↓ largest first, ↑ smallest first; v58, replacing a "Furthest below" switch); the papers and trials shortfall lists are one card with a Papers / Trials switch (v57).
  Both lists show every row (all 121 diseases; all countries) in a panel no taller than the screen that scrolls inside
  (`.bvr-scroll`, v59, user's request); the axis numbers and the arrow sit in a header pinned to the panel's top (`hdr()`).
  Downloads (v119, user's request): "As on screen" shows the panel as on screen, at the rows in view (the page script
  moves them up and cuts them under the pinned header, since the image renders a copy at scroll 0; the list keeps its scroll
  afterwards); the square image lifts the height cap (`.dl-sq .bvr-scroll`) and shows 15 rows. Long disease names
  wrap to the name column in as many lines as needed. Pop-ups (details of a dot or row) open on click/tap only, never on
  hover or touch-down, so they don't appear while scrolling; a list's pop-up closes when the list or page scrolls (v63).
  Tapping a country row shows its pop-up (it does not pick the country or jump to the scatter plot; v64, user's request). Caveats are plain English for outside readers (v63, user's request). Controls keep their place on screen while charts redraw (`keep()`; `.bvr` has
  `overflow-anchor: none`), because a shorter subtitle above a switch made the page jump. The interactive's data is the
  map {"bvr", "ctry"}. `burden_countries/` is a subsection of research-vs-burden (README, data); `docs/burden-countries.html`
  redirects. European Union (v101, user's request): picker option `EU` (second, after "All countries") = 14 members with
  national GBD data and a model figure (`countries.EU`); papers from one ORed search (`fetch.py --eu`, rows appended to
  the papers CSV, pulled 2026-12-14), burden summed. Not a country: `country/profiles.py` leaves it out of rankings;
  sentences use `inN()` ("14 EU countries"). Shortfall list by country (v102, user's request): the list card has its own
  picker and burden switch (`PICKS`, `#bvr-view2`), sharing `CODE` with the scatter plot (papers only); comparator ranges
  per country are `rng` from `analyse.py` (100 × log10), dropped from pages without the list by the interactive's
  `"page_only_keys"`. The build no longer fills `__DATA__` inside HTML comments (every fragment's header comment had
  carried a second copy of its data; pages are 10–40% smaller since v102). National views need all 122 causes in the national GBD files in `gbd/` (24 countries; Brazil lacks 85
  causes). National ME/CFS and long COVID burden is the ME/CFS model's country figure (`global_burden/model_output_*.json`,
  22 countries; China, India and Brazil get none, at the user's request: no population-share estimates). After a new
  download or model run, update the path in `burden_countries/analyse.py` if needed, re-run it and rebuild.

- Shortfall lists read from the left (v136, user's request): every shortfall list (diseases ranked by shortfall, ME/CFS by
  country, the fix card, the NIH / Horizon Europe list) puts the largest shortfall at the left end of its axis (`mirror()`;
  the fix card's "0" lane sits at the right end). One scale everywhere (v145, user's request: "2× more" next to
  "2× shortfall" was very confusing): the number is always predicted ÷ actual, red (`#f28e80`) from 1× up, green below
  1× (`sfCol()` / `paint()` in the three fragments; in lists, plot labels, pop-ups and tables). Absolute views show actual −
  trend (v146, user's request): shortfall "−" in red, surplus "+" in green (the data stays trend − actual; `fmtAbs()` /
  `fmtA()` flip the sign). Ratios get no sign: "−10×" was considered and rejected. Never write "× more" for a value below 1. A thin bar under the axis numbers runs red (shortfall) → neutral at the
  trend → mint (more than the trend) (`axisCue()`). List pop-ups sit on the card, outside the scrolling panel, above the
  row if they fit on screen, else below (`mkTip()` / `showTip()`; class `bvr-ltip` / `nfb-ltip`).
- Long Covid in the shortfall list (v163, user's request): "Long COVID" (incl. post-COVID ME) is ranked among the diseases like
  All ME/CFS (`X.inPool`, `X.poolAll` in the fragment; `export_table.py` uses the same rule); only the two overlapping mixes stay under
  "Other groups". In the square image it keeps a row under "Further down the list" when it is outside the top rows.
- Papers and drug trials per year (v163, user's request): Per year / Cumulative switch (since 1996), and the "Add diseases" list
  grouped and filterable by common worldwide / mainly low-income regions.
- NIH funding vs burden (v65, `nih_funding/`, section `nih-funding`): fragment `nih_funding/funding_burden_interactive.html`
  (ids and classes `nfb-`), copied from the 120-disease fragment (same trend bands, log/linear, groups, list, downloads)
  plus a US / global burden switch; data `nih_funding/funding_vs_burden_fy2025.csv` from `analyse.py`. FY2025 RCDC
  funding. Diseases follow one rule fixed in advance (comment above `MATCH`): only the papers-vs-burden scatterplot's diseases (176 since
  2026-12-17: 60 rows), and only where
  NIH has a category for the same condition with the same scope. The user asked not to make case-by-case exclusions
  and not to report how a choice moves the ME/CFS result. Long COVID adds a RECOVER estimate ($662M FY2025–2029 plan /
  5; README explains). After a new RCDC pull (`fetch.py`) re-run `analyse.py` and rebuild.

- Funding over time (v68, `funding_over_time/`, section `funding-time`): ME/CFS and long COVID money per year from NIH
  (RCDC + RECOVER spread evenly: $1.15B over FY2021–24, $662M over FY2025–29), the Netherlands (the user's ZonMw PAIS
  budget sheet, `nl_pais_budget.csv`, without the 8% overhead) and the EU (CORDIS, rule in `fetch_eu.py`; POINT added
  2026-12-04; since v78, user's request for accuracy, COVID-19 projects with long COVID as one listed aim count with an
  equal share per aim, e.g. ORCHESTRA 1/4, and SilentFlame 1/4 for ME/CFS; the Horizon Europe funding-vs-burden chart keeps its own rule). v73, user's requests: charts in the framing charts' style (see-through fills with a line on top, rounded
  steps, names at the right end, no sharp corners); "ME/CFS + long COVID" with a plus. (1) Amounts: one image per funder
  behind a US / Netherlands / EU switch (`amounts_<us|nl|eu>.png`), long COVID (blue) stacked on ME/CFS (peach); no
  violet or pink (the user disliked them here). Later years lighter and dashed (committed only); the US stops at FY2025
  so RECOVER-only years don't look like a cut. (2) % of the grants budget for health research (`grants_share_*.png`,
  toggle both / ME/CFS / long COVID, 2018–2025; funders ink / mint / muted). Grants budget = Eurostat GBARD NABS07 per
  year (the directed column of `funding/biomedical_rnd_2024.csv`), EU €2.5bn/yr from 2021 and about €2.0bn/yr before
  (Horizon 2020 estimate). The Netherlands and the EU show 0 before their money began (v86, user's request: the
  lines and stacks start from zero, not in the air). After a new RCDC pull, new
  EU grants or a new GBARD release (delete `funding_over_time/cache/gbard_nabs07.json`), re-run both scripts. Another
  session labels all Horizon Europe projects (for an EU funding-vs-burden chart); the EU line could later use those labels.
- Horizon Europe (v73, `horizon_europe/`, subsection `horizon-europe` of `nih-funding`): the funding chart has a funder
  dropdown (NIH / Horizon Europe; `FUNDERS` in the fragment, data map {"nih", "he"}); Horizon Europe has global burden
  only, so the burden switch hides. Every CORDIS project was labelled by Haiku agents with the 120 diseases + ME/CFS +
  long COVID, following `labelling_rule.md` (fixed before the run); `pipeline.py` makes the chunks (pre-filter for the
  projects not read in full), checks and merges them into `labels_<date>.csv`; `analyse.py` reuses the trend code of
  `nih_funding/analyse.py`. Diseases with no project sit in a "0" lane (log view) and share one row in the list. Long COVID is left off the
  Horizon Europe view (v79, user's request: one rule for all diseases there counts mixed COVID-19 projects in full;
  its rows stay in the CSV with `on_chart` = 0 and a `note`; the fragment drops rows with `on_chart` 0 and the
  legend hides its button); the notes give both figures (€80.8M by
  this rule, €44.5M with a share per listed aim, preferred).
  Updates (v100, v164): the steps are at the top of `pipeline.py`. `fetch.py --since` must go back to before the zip was last
  refreshed (it lagged by two months), else signed projects count as gone; delete `funding_over_time/cache/HORIZON.zip` for a
  fresh copy. `analyse.py` keeps only the 120 labelled diseases (v164: the added ones had shown as "no project" since v115).
  RESTART counts half for long COVID (user, 2026-12-31).
  More funders (e.g. Australia's NHMRC) can be added to `FUNDERS` with a CSV in the same shape.

- Papers and drug trials per year (v156, user's request: "interventional trials replaced by drug trials"): the trials view
  of `clinicaltrials/per_year_interactive.html` shows `trials_drug` (drug, biologic or gene therapy, any phase, weighted),
  added to `expanded/per_year_2026-12-17.csv` by `fetch_per_year.py --drug <csv>`; run that after any rerun of
  `fetch_per_year.py`, which writes the table without these columns. The trials-vs-burden scatterplot and the
  shortfall lists still count all interventional trials.
- Topics (v82–83, user's request): the overview groups the sections under four questions (`"topics"` in `catalog.json`: id,
  title, lead, sections): How much research is there? (first since v88: the papers scatter is the user's flagship chart) / How many
  people have it? / How much funding does each disease get? (v84) / What kind of research?. Each shows its lead section as before (title link + charts) and a picture card for each other page. The
  topic filter buttons in the mockup were dropped (user's request). A visible section no topic names lands in "More".
  One main panel per topic (v91, user's request, phone and desktop alike): the lead page shows only its main panel at the
  full width (`overview_lead()`: its interactive, unless `"overview": false` or `"after_charts"`, else its first chart with
  the landscape copy on desktop); its other panels become picture cards before the other pages' cards, listed in the
  section's `"more_panels"` ({id of the element on the page, title, sub, "file" PNG or "dl" panel}; picture
  `docs/thumbs/<section>--<id>.png`, made by `make_thumbs.py`; chart figures have id `c-<file stem>`). A chart or panel added
  to a lead page shows on the homepage only if it is the main one or listed there. The global burden overview fragment is
  its flowchart (v97).
  The contents bar lists topics with their pages. Cards use `docs/thumbs/<id>.png` (340 × 220), made by
  `python3 -I tools/make_thumbs.py` from the built pages at desktop width, so charts are landscape (v92, user's request;
  PNG charts use their `wide/` copy, cropped to the plot), (largest svg/canvas in the first `[data-dl]`; catalog
  `"thumb": {"dl": ..., "whole": true}` or `{"file": ...}` overrides); re-run it after a chart changes, then rebuild.
- Country pages (v82): `docs/country-<iso>.html` for the 24 countries with a national model figure (not China, India,
  Brazil). Numbers come from `country/profiles.py` → `country/country_profiles.csv`, which the build runs every time
  (it reads the newest model output, papers-by-country, funding and R&D files), so a rebuild updates every page; no
  number is typed in. Page: flag + name (h1 capitalises "The"), a downloadable panel (`data-dl="mecfs-<iso>"`, two by
  two in the square image): people with ME/CFS and with long COVID (both "includes post-COVID ME"), each as a
  full-width bar split by severity / limitation with labels spaced evenly under it (level + %, count, a child figure +
  the number under 15; placed by `CP_BAR_JS`, which reruns on resize and uses a smaller font if labels would touch),
  then "Children under 15: N (1 in M)"; papers shortfall as one dashed bar (what its burden warrants) with the published
  part filled; and in the last corner money (bars ME/CFS vs long COVID, per patient; no % of research grants or of GDP: "quite meaningless", user, v176) where there is a
  money figure (US, NL; the current year, or the newest year with an ME/CFS figure: v167, user's request, as budgets are set the year before), else "Disease burden, 2026": DALYs of both together (`both_daly`) with a small Euler diagram
  in DALYs, its lines matching the papers block so the square lines up. v126 (user's request: readable from a distance and in the link
  preview): the four block headers (`.cp-l`, "People with ME/CFS", "Research papers, 2021–2025", ...) are semibold ink
  in the display font, 1.1rem on the page and 1.6rem in the square; the link preview leaves out "At a glance, 2026"
  (`make_previews.py`), so the rest draws larger. v98 (user's choice from mockups): severity
  colours yellow, orange, red, dark red `#7a2030` (`SEV_COL`); long COVID mint, darker = more limited (`LIM_COL`);
  Euler diagrams ME/CFS orange, long COVID mint. Children: the model's first age band (`u15` in the model output,
  added 2026-12-08 without changing any other number); then an Euler diagram (classic / post-COVID ME / long COVID without ME) with the pointer to the
  model, then the papers-vs-burden scatterplot opened on the country via `window.PAGE_COUNTRY` and the funding-over-time PNG for US/NL (with its landscape copy
  from 800px, v92). The US page shows the NIH funding-vs-burden scatter (US burden) instead of the papers scatter (v92,
  user's request). The user's term is
  "post-COVID ME". The model is cited as "Rozendal, 2026. ME/CFS burden model." (see "Model citation" below).
- Tap a severity level on a country page (v177, user's request: children per level and what each level means): `stack_bar()` makes
  a pop-up (`.cp-tip`) per level. ME/CFS meanings are read from `SEV` in `global_burden/burden_interactive.html`; long COVID's are the
  answers in the ONS survey (`LIM_MEANS`). A changed meaning needs its Dutch line in `country/dutch.py`.
- Dutch copy of the Netherlands' page (v174, user's request): `docs/country-nl-nl.html`, linked with a "Nederlands" / "English" button. Made
  from the finished English page on every build by `country/dutch.py` (exact English texts -> Dutch, Dutch numbers, disease names), so the
  numbers follow. When an English text on that page changes, the build prints "no translation used for ...": update its line there. Words:
  ME/CVS, ziektelast, tekort; the model citation stays English. Its funding chart is `amounts_nl_dutch.png`
  (`funding_over_time/analyse.py --dutch` redraws only that one; a full run makes it too). Pages it links to are English and say so.
- Homepage country link: "ME/CFS in <country> →" with the flag. The country Vercel reads from the IP address decides
  (`docs/api/country.js`, returns `x-vercel-ip-country`, stores nothing; a country without a page resets the link). Before
  it answers, a guess (v84, user's report: their Dutch tablet said Sweden): the browser's language region (nl-NL) if that
  country's clock matches the device's now, else the time zone's country only if no other listed country keeps the same
  clock (in practice Australia and New Zealand); otherwise "ME/CFS in your country", which opens the list.
  The country page's Euler diagram has a People / Disease burden switch (v84); burden uses `lc_daly` (all long COVID,
  post-COVID ME at the ME/CFS weight) minus post-COVID ME burden for "long COVID without ME", as the global diagram does.
  Flags are emoji with a Noto Color Emoji subset for Windows (as in the funding chart).
- Share link (v85, user's request): https://data.howtosolveadisease.org/mycountry opens the visitor's own country page
  (`docs/mycountry.html`, `mycountry_body()`; `docs/vercel.json` rewrites /mycountry to it). It asks `/api/country` and
  goes there with `location.replace`; a country without a page, an error or no answer in 4 s shows the list. Its own link
  preview reads "ME/CFS in your country · Data & Graphs", so the card is the same for every recipient.

- Author's note (v94, user's request): a section's `"author_note"` (list of paragraphs, the user's own words; don't
  reword them) shows as a boxed "Author's note" on its topic page, after the intro text (v169, user's request; before: above it; `author_note_html()`).
  " [more] " in a paragraph folds the rest of the note behind "Read more" (v168, user's request).
  Used on the global ME/CFS burden model page. A finding may mark words as `*bold*` (`finding_html()`; `plain()` strips
  the marks for meta descriptions and JSON-LD).
- Global burden page navigation (v95, fragment v11.7, user's request): sticky "Sections" menu in the `.gme-top` header
  (`SECTIONS` in the fragment; names the part in view), a flowchart at the top of "How it's built" (`renderFlow()`, HTML
  boxes, live numbers for the chosen criteria and route; boxes jump to their steps), the 2040 projection folded in a
  `<details class="fold">`, and sensitivity rows (tornado, dropped steps, uncertainty bars) that open their step
  (`SENS` map; step ids `gme-s-<A|B|LC|LR>-<key>`) with a floating "Back" button. Jumps scroll with behavior "instant"
  (the page's smooth scrolling made the old fallback fire mid-scroll).
- v96 (fragment v11.8, user's requests): sensitivity analyses are one component, titled "Sensitivity analysis: <part>"
  (folded panels at the end of classic ME, route 1, all long COVID, route 2, averaging; "whole model" as its own section
  with a People / Disease burden switch, following the route setting). Views Low / high, Share, Left out; numbers from
  `sens()` in `me_model.py` (`C.sens`, `D.lc.sens`; page keys like `B:recover`, target ids from `sTarget()`). Steps carry
  data / judgement marks (`TAGS`, `tagOf()`). Opened steps offer "Copy link to this step"; `#gme-...` hashes open their
  step (the page script's own hash handler skips them). Flowchart adjustments folded (`flowOpen`). National figures,
  sources and the new "Changes" list (update it with every model or page change) are folded. YLD and YLL shown apart.
  Rerunning `me_model.py` must leave every earlier number unchanged (it did on 2026-12-08: only keys were added).

- Disability weights (v150, user's request: "helps to put things in context"; `disability_weights/`, section
  `disability-weights`, topic "How many people have it?"): a list of the 173 diseases plus ME/CFS and long COVID, with the
  lightest to heaviest health state as a line and the average patient (YLDs ÷ people living with it) as a dot; tap a row for
  its states and GBD's descriptions. GBD 2021 (Lancet appendix, CC BY, from the open PMC copy): IHME's site blocks downloads,
  and WHO's copy of the weights has errors (README). ME/CFS and the long COVID average come from the newest model output, so
  re-run `build.py` after a model run. The user asked to make clear that these are assumed (v151): open dots, a dashed line
  for ME/CFS, an "assumed" tag in the row, legend and caveat. A new disease on the page needs a line in `SEQ`.

## Reporting results (user's request, 2026-12-17)
- The user wants accuracy, not a narrative that ME/CFS is the most neglected disease. Don't lead summaries, findings or
  commit messages with ME/CFS's rank or shortfall, and don't call out each time it moves. Report what changed in the
  method and data; put ME/CFS numbers in tables next to the others. Check far-from-trend diseases in both directions.
- Name charts precisely (user, 2026-12-18): "papers-vs-burden scatterplot" (and trials-vs-burden), never the vague
  "papers chart".

## Planned: all named GBD diseases (user's decision, 2026-12-17)
- The site will move from the 120 diseases to the larger list in `expanded/diseases_more.py` (176 so far), with
  everything that depends on the 120: `expanded/` (cleaned counts, per-year counts, the interactive's JSON, which was
  first assembled in claude.ai and needs a script), `burden_countries/` (papers by country; the national GBD files in
  `gbd/` already hold every added cause), `nih_funding/` (its `MATCH` rule), `horizon_europe/` (labels cover only the
  120: relabelling), `sex/` (the female shares in `sex_labels.csv` are hand-coded for the 120; redo the analysis),
  `clinicaltrials/sponsor_class.py`, `expanded/ictrp/`, the preview image, thumbnails and finding texts.
- Open before the switch: one search rule for every disease: a search names the disease, its synonyms and its defining
  forms (e.g. hypertensive heart disease: hypertension together with LV hypertrophy, diastolic dysfunction, heart
  failure or remodelling), not its risk factors or prevention alone (so not safe-sleep research for SIDS). The same rule
  should then decide conduct disorder and tension-type headache (excluded earlier for their searches). Low back pain and
  neck pain stay out as single symptoms (user, 2026-12-17: a syndrome such as ME/CFS, defined by a set of criteria, is
  not a single symptom); rule 1 in `expanded/diseases_more.py`.
- Search check done 2026-12-17 (rule 3, `expanded/search_check.py`, written before counting): COVID-19 and pyoderma
  fail precision (left out); hypertensive heart disease uses its wider search; conduct disorder and tension-type
  headache pass (counted in the 176). Trials check (`expanded/trial_check.py`): the user chose weighted trial
  counting for every disease (title names it → 1, else share of listed conditions; `clean_trials.py`) and a 70% bar for
  trials (set after round 1 was seen). Final scoring (user's choice): a mixed trial counts as on topic when its weight is
  below 1. Outcome: measles fails (left out of trials only); HHD, iNTS and acute GN use wider trial searches; melanoma,
  iNTS and CD use their round 3 fixes; all others their base search (round 4: ascariasis, neonatal sepsis, glaucoma
  and macular degeneration checked later, all pass). The 120's `EXCLUDE` in
  `expanded/analyse.py` still drops CD and TTH; the switch should follow the check.
- Switch progress (branch `claude/eloquent-pascal-a78u2g`, merged into `main` on 2026-12-18 at v115, user's go-ahead):
  step 1 done (v107): `expanded/build_data.py` builds the interactive's rows (176 + 4 groups, all counts pulled
  2026-12-17, weighted trials, measles trials null) into the JSON, then `shortfalls.py` (any N, null n); the fragment
  takes its counts from the data. Step 2: `burden_countries/` refetched for all 180 searches (cache per pull date).
  v108: NIH `MATCH` rule applied to the 56 (8 rows added, incl. skin cancer = melanoma + non-melanoma by rule 2; 60
  rows); per-year chart from one file for 187 diseases (184 since v114) (`expanded/fetch_per_year.py` reuses `build_data.py`'s list and
  weighted trial rules for all years; the fragment's data map is {"more", "burden"}).
  v109: sex analysis on 176 (labels for the 56 coded by hand as best guesses; reads the interactive JSON; charts now
  interactive, `sex/sex_interactive.html`, classes `sxi-`, the PNGs old); ICTRP rescaled to the 176 chart with the
  existing exports only (user: no new ICTRP pulls); per-page link previews; thumbnails redrawn.
  v110 (user's go-ahead): the commercial-sponsor comparison chart uses the 176 page's trials with their weights for every
  row (`sponsor_class.py` default mode, `sponsor_trials_2026-12-18.csv`; 26 diseases with 10–30M DALYs, measles out, plus
  all ME/CFS and long COVID); the per-year drug charts keep the 25 Nov pull (`--first-120`). Weighting lowers cancer
  shares (multi-cancer company trials); README has both.
  v111: remaining texts brought up to date (by-country finding with the 176 numbers, without a rank; Horizon Europe texts
  say its labels cover the first 120 diseases). Horizon Europe is not relabelled for the 56 added diseases (user,
  2026-12-18: too costly in tokens); its view stays on 120 diseases plus ME/CFS.
  The per-year page is `papers-and-trials-per-year` since v166 (user: "sources" had nothing to do with its content).
  The section id is `research-vs-burden` since v158 (user's request; before: `burden-120`). To rename a page: change its `"id"`, put
  the old one in `"old_ids"` (the build writes a redirect page), add a permanent redirect to `docs/vercel.json`, and
  `git mv` its pictures in `docs/thumbs/` and `docs/previews/`. PubMed scripts read `NCBI_API_KEY` (10 requests a second) when it is set.

## Match check: 173 diseases (v113–v115, user's go-ahead 2026-12-18)
- Why: hypertensive heart disease looked far below the trend only because its research is filed as heart failure and
  its burden is coded very differently between countries. User: "Applying a rule without looking at whether it leads to
  an accurate picture is folly." Rules 6–8 (top of `expanded/match_check.py`) were committed before any count.
- Rule 6: for each disease, topics where research that serves it is filed under other names (other names, defining
  forms, specific cause, main treatment, conditions trials list) were counted without its own titles and, where they could
  move the dot, sampled (40 titles; 160 for 9 uncertain topics; 6,143 labelled by one reader,
  `match_samples_2026-12-18.csv`). Option C (user's choice): every sampled topic adds count × its mean label, minus
  overlaps (`match_corrections_2026-12-18.json`, `match_check.extra()`). `build_data.py --correct` sets n = n0 + x (it
  starts from n0, so it can be re-run); `shortfalls.py` resamples the labels in every draw, so ranges include them.
  Round 3 (v115, user's request): the 46 pairs first left unread (they could not move the dot) were sampled too
  (`match_check.py --draw-unread`, column `round`), so the correction works in both directions. Group rows: an All ME/CFS
  topic counts in full for All ME/CFS; for classic and for long COVID + classic its COVID-19 titles count 0.
- Rule 7: hypertensive heart disease, SIDS and pressure ulcers left out everywhere (`exclude` in the corrections JSON;
  NIH, sponsor, sex, per-year and country scripts all read it). Rule 8: "A fix exists" (`fix` in a row, 19 diseases;
  no longer shown as a tag since v144); they stay in the trends.
- Dependent parts: countries (`burden_countries/fetch.py --fields`, point estimates per country), per-year chart (topics
  counted per year, weighted by the 2021–2025 share; columns `papers_related`, `trials_related`), NIH (59 rows), sex
  analysis, ICTRP, commercial-sponsor comparison (25 comparators; own searches only). Order after a change: build_data.py
  --correct, shortfalls.py, burden_countries/analyse.py, nih_funding/analyse.py, horizon_europe/analyse.py,
  sex/analyse_sex.py, expanded/ictrp/analyse_ictrp.py, sponsor_class.py + sponsor_summary.py + sponsor_charts.py, rebuild.

## FDA guidance study (2026-12-25; page since v160, 2026-12-29)
- `fda_guidance/`: do companies start more trials in a disease after FDA guidance? The user asked for it in chat, then for a small page: section
  `fda-guidance` under "What kind of research?". The plan was committed before the data; checks added later are marked as such in the README. Keep it that way.
- Page: the PNG chart (`plot.py`, tall and wide), then `endpoints_interactive.html` (classes `fdg-`): one text between the panels, dots per disease in three
  endpoint groups (tap for numbers; group averages are `groups` in `checks.json`), caveats. `by_disease.png` is `"old"`. The page uses the corrected weights;
  "Change of method" in `"how"` gives the planned result too. Numbers in the texts are typed: check them after a rerun.
- The intro says why the user looked (v162, their request): the ME/CFS guidance is an outdated 2014 draft without useful endpoints, linked to their
  post on X. Findings can hold links since v162: `[text](https://...)` (`MD_LINK`).

## Post-mortem brain research (on `main` since v172, 2027-01-01)
- `brain_studies/`, section `brain-studies` under "What kind of research?": post-mortem brain studies for 17 diseases (PubMed hits x the share that
  counts in a labelled sample), donors in the NIH NeuroBioBank and the Netherlands Brain Bank, and a list of every ME/CFS report found
  (`mecfs_brains.csv`, shown by `mecfs_interactive.html`, classes `bst-`). The plan was committed before the papers were read.
- User's request: say "neurological disease", not "brain disease", and that ME/CFS may or may not be one. Charts group the diseases as often
  fatal (at least 20 deaths a year per 1,000 patients, `analyse.py`) / usually not fatal.
- Update when the Amsterdam group's ME/CFS paper comes out (manuscript in review, late 2026) or the Dutch bank's next yearly report. Totals in the texts
  ("about 20 donors", "18 to 21 people", "at most six") are typed.

## Video explainers (parked, user 2026-12-23)
- Two planned: ME/CFS neglect for people who know nothing about it (first), then the most neglected diseases in R&D. Vertical
  (TikTok, Reels). Not a priority: the website launch comes first. A first draft (2026-12-22) was not kept.
- Next time: send the script for review first, before any voice or graphics. User's feedback on the draft: script not great;
  disliked all the synthetic voices (sounded American although described as Irish and Northern English); start the
  papers-vs-burden scatterplot on the log scale, then switch to linear and zoom in (not the reverse); show research over
  time for a few diseases including ME/CFS (data: the papers and trials per year page); name Long Covid, with some
  context, where the script says "after COVID"; stronger ending than "tell someone"; better graphics (Blender?).
- Only the site's own numbers and wording: no outside studies, and no new sums from the severity mix ("72% housebound").

## User's to-do list
- Download age-standardised DALY rates (GBD 2023, 2023, both sexes) for the 22 high-income countries and the world, for
  the causes in `match_check.FIX`, so the "Diseases with a fix" ratios (and rule 8, test 2) don't depend on age
  structure. Until then the page says the rates are for all ages (2026-12-19).
- Download YLDs and YLLs (GBD 2023, global, 2023, both sexes, all ages, Number) for all causes of the 173 diseases, to
  test properly whether diseases that cause mostly disability sit below the research trend as a group (2026-12-19).
  A rough check with deaths per DALY (deaths are already in `gbd/`) found: papers, the 49 diseases with under 0.5
  deaths per 1,000 DALYs have a median shortfall of 2.3× against 0.96× for the rest (Spearman −0.41); trials, no
  difference in medians (1.17× both; Spearman −0.24).
- Ask Orji et al. (University of Tasmania; Qual Life Res 2023, doi 10.1007/s11136-023-03498-8) for their EQ-5D-5L
  answers per person (198 people with ME/CFS in Australia), to score mild, moderate and severe ME/CFS on the UK
  EQ-5D-3L scale (5L-to-3L mapping) and compare them with the 199 conditions in Falk Hvidberg & Hernández Alava 2023
  (PharmacoEconomics 41:1287–1388; Danish registers + surveys, n = 55,616, UK and US 3L value sets; ME/CFS not in it).
  Orji is the only ME/CFS EQ-5D study with a severity split (DSQ-SF disability: mild 0.69, n=40; moderate 0.44, n=137;
  severe 0.02, n=19; Australian scoring algorithm), so its published means can't be put on the catalogue's scale.
  Nothing in the repo yet (2026-12-22).

## Model citation (v93, user's request)
- Every reference to the ME/CFS burden model uses one citation, "Rozendal, 2026. ME/CFS burden model." (`MODEL_CITE` in
  `tools/build_catalog.py`), linked to `global-burden.html` wherever the page can link: fragments write `__MODEL__` in
  their text (filled by `fill_credit()`), findings get it linked by `finding_html()`, and panel footers link it when their
  source names it (`window.srcHTML()`; fragments that change a footer's source use it too). Put it last in a source list,
  since it ends in a full stop. Chart PNGs and downloads carry the same text without a link; READMEs link to
  https://data.howtosolveadisease.org/global-burden.html. The country pages no longer show the model version.

## Credit and licence (v42)
- Credit (user, 2026-12-29): the name "Siebe Rozendal" or a link to the site is enough, not both. Same wording in the page
  footer, `llms.txt` and `README.md`.
- Charts, text and tables are CC BY 4.0; code is GPL-3.0. Every page footer has a plain-English licence note
  (`licence_html()` in `tools/build_catalog.py`, anchor `#licence`), which also names the non-commercial terms
  of GBD (IHME) and WHO ICTRP data.
- Every chart carries the credit row the user liked in the downloads: a thin rule, then "Siebe Rozendal"
  (bold, ink) · "How To Solve A Disease?" (mint) · "CC BY 4.0" (muted).
  - Chart PNGs: call `add_credit(fig, version)` from `tools/chart_credit.py` last, before `save()`. It ends
    the lowest text line (the source) with " · <version>" and draws the rule and credit under it.
  - Panel footers (v66, user's request, so a screenshot of one panel carries the credit): the page script adds a
    footer to every `[data-dl]` element and every `[data-foot]` element (panels without a download, e.g. the
    the global model's country table, the overview's two model cards): a small line
    "Data: <source> · <version>" (from `data-dl-source`, or the shorter `data-foot-source` when the download's source
    is too long for a phone, and `data-dl-ver`), then the credit row (`.pfoot`). Kept to two lines, about 45px, on
    phones from 375px wide: keep `data-foot-source` short (one line at ~330px, 0.78rem Inter), and the credit
    shrinks a little in narrow panels (container queries on `.pfoot`). Panels no longer write their own source line
    or `__CREDIT__`. Downloads leave the footer out (`.pfoot` and `.credit-row` are in the skip list; the custom
    scatter exporters draw from data) and draw their own footer, which ends in "· CC BY 4.0".
  - `__CREDIT__` (the credit row alone; on the page "CC BY 4.0" sits at the right end with no dot and links to
    `#licence`) is now only at the end of the global ME/CFS model fragment, under its method sections.
- Old charts (`"old": true`) and the hidden 13-disease charts were not redrawn with the credit.

## Conventions
- Run scripts from the repo root with `python3 -I <folder>/<script>.py`.
- Put the pull date in data file names (`counts_2026-11-08.csv`). Keep API caches in `cache/`
  folders, which are git-ignored.
- Charts and page use the "Forest glass" style (v21, chosen by the user on 2026-11-26 from twelve mockups):
  deep green page `#0e2a22` with soft light from the top left; charts are saved with a transparent
  background (`savefig(..., transparent=True)`) so the green shows through. Ink `#e9efe9`, muted
  `#a7bdb2`, grid `#ffffff1f`, mint `#9fd8b5` (was ocean), peach `#f2b880` (was sunset), blue
  `#7fb2f0` and violet `#b48cf0` for more categories (the user wants some blue, e.g. "mostly men"; no pale
  lilac). ME/CFS stays peach; long COVID is violet where both appear. Titles in a sans-serif (Inter Tight on the page, Inter in charts),
  never a serif. Sized for phone screens; the version number ends the source line, above the credit row (see above). Transparent PNGs have
  light text, so they don't work on a white background (Substack, X): the solid copies in
  `<folder>/solid/` are for sharing. Scripts that only make old or hidden charts (`expanded/analyse.py`,
  `analysis/burden_vs_research.py`, `analysis/long_covid_trials.py`, `analysis/shortfall_ccc.py`) still
  use the old navy colours; that's fine while their charts stay old or hidden.
- Each folder has a README with method, choices, results and caveats. Update it with the outputs.
- Fragments and tables on phones (v116–v117, user's reports): a fragment's top-level grid needs
  `grid-template-columns: minmax(0, 1fr)`, or a wide table sets the column's width and the page cuts the rest off. Data
  tables scroll in their own box; the frozen first column has a solid background (`#18332b`, a see-through one let the
  scrolled numbers show through), a thin edge line, and wraps at 9.5rem on phones (14rem from 700px).
- Readable on phones (user's mother): the framing charts draw their phone copy at 5.2 in wide, so a point is about a
  screen pixel (labels 12.5 pt, titles 19 pt), and name categories to the right of the last column instead of a legend, breaking lines only between words
  (the red category is "Psychosomatic/rehab"; v65).
  Chart <img> tags carry width and height (from the PNG header), and the contents menu holds the chosen section in
  place for a moment while content above it loads (v64).
- Framing section (`framing/`, v71, user's choice of 2026-12-03): chart A (`plot_lines.py`, `lines_mecfs.png`) is
  ME/CFS only, the psychosomatic/rehab share of trials, papers and citations as three lines, no switches; chart B
  (`plot_stack.py`) stacks the three frames for one disease, with switches disease / papers or trials / number per
  year (default) or share, and labels of at most two lines at the right end (value after the name), allowed to reach below the zero line so a
  thin bottom layer's label stays level with it (v72). Papers come from
  the keyword census (`census.py`). Chart C (v75, user's request) is the study type of papers from the random sample,
  same style, switches disease / number per year or share. Neutral, mixed and unclear are one layer on
  the charts but separate in the data. v89 (user's request): charts B and C are interactive (`framing/stack_interactive.html`,
  classes `frs-`, data `stack_interactive.json` from `plot_stack.py`): tap a name to move that category to the bottom, tap
  the chart for a period's numbers (count, share and, for papers, the 95% range; `ranges()` in `plot_stack.py`). The
  interactive has `"after_charts": true` (a builder option) so chart A's PNG comes first on the topic page. Chart B's PNGs
  are `"old"`; `plot_stack.py --png` redraws them.
