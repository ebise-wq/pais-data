"""Build the catalog site (docs/index.html plus one page per topic, docs/<section id>.html) and the
catalog section of README.md from catalog.json.

A section can carry "interactive": {"html": fragment, "data": json or csv (optional), "charts": n, "more": text}. The
fragment is inserted with its data (placeholder __DATA__ or __BVR_DATA__; a CSV becomes a list of row objects;
"data" can also be {"name": path, ...}, which becomes an object of those; a path can be {"file": csv, "columns": [...]}, which
becomes an object of column arrays, smaller than row objects for long tables); the part between <!-- more:start --> and <!-- more:end --> shows on the
topic page only, replaced on the overview by a link to it. Parts between <!-- page-only:start --> and
<!-- page-only:end --> also show on the topic page only, with nothing in their place. With "overview": false the
whole fragment shows on the topic page only, and the overview gets a link line (its text from "more"); with
"overview": {"html", "pick"} the overview shows that small fragment, given only the picked parts of the data.
A chart's "toggle" can be one alternative image or a list of them.

The overview shows each section's title (a link to its topic page) and charts only; the top is a contents
list of section titles, with a bar pinned to the top once that list scrolls away. Findings, captions, notes and data files are on the topic pages.

A section can carry "subsections": a list of {id, title, readme, finding, charts, data}. They show at the end
of the topic page; the overview gets one link line per subsection. docs/<subsection id>.html redirects there.

GitHub Pages serves the docs/ folder only, so docs/index.html loads the chart images from
raw.githubusercontent.com (the main branch). The --fragment copy uses relative image paths,
for publishing as an artifact with the PNGs bundled.

Run from the repo root:   python3 -I tools/build_catalog.py
Check only (no writes):    python3 -I tools/build_catalog.py --check
Also write an artifact copy (no <html>/<head> wrapper):  --fragment PATH

Sizes, row counts and "updated" dates are read from the files and from git, so they never
need editing by hand. The script fails if a catalogued file is missing, and lists any chart
or data file in the repo that is not in catalog.json yet.
"""
import csv, datetime, glob, html, json, math, os, re, subprocess, sys, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CAT = json.load(open("catalog.json"))
REPO, BRANCH = CAT["repo"], CAT["branch"]
BLOB = f"https://github.com/{REPO}/blob/{BRANCH}/"
RAW = f"https://raw.githubusercontent.com/{REPO}/{BRANCH}/"
TREE = f"https://github.com/{REPO}"   # not .../tree/main/: GitHub answers that with an error (400)
SITE = CAT["site"]
# File types that count as outputs. Anything with these extensions must be in the catalog.
OUTPUT_EXT = (".png", ".svg", ".csv", ".json", ".gz", ".txt")
NOT_OUTPUTS = {"catalog.json", "LICENSE", "vercel.json"}
NOT_OUTPUT_DIRS = ("tools/", "docs/", ".claude/", ".github/")


# The research-vs-burden numbers as one plain CSV, remade from the page's own data on every build (v160).
import importlib.util
_x = importlib.util.spec_from_file_location("export_table", os.path.join("expanded", "export_table.py"))
export_table = importlib.util.module_from_spec(_x)
_x.loader.exec_module(export_table)
RVB = export_table.build(write="--check" not in sys.argv)


def git_date(paths):
    out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", *paths],
                         capture_output=True, text=True).stdout.strip()
    return out or datetime.date.today().isoformat()


def rows_of(path):
    if path.endswith(".csv"):
        with open(path, newline="", encoding="utf-8") as f:
            return max(sum(1 for _ in csv.reader(f)) - 1, 0)
    if path.endswith(".json"):
        d = json.load(open(path))
        if isinstance(d, dict) and isinstance(d.get("rows"), list):
            return len(d["rows"])
        return len(d) if isinstance(d, (list, dict)) else None
    return None


def human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit in ("B", "KB") else f"{n:.1f} {unit}"
        n /= 1024


def expand(entry):
    files = sorted(glob.glob(entry["file"]))
    if not files:
        sys.exit(f"Missing file in catalog.json: {entry['file']}")
    entry["files"] = files
    entry["size"] = sum(os.path.getsize(f) for f in files)
    r = [rows_of(f) for f in files]
    entry["rows"] = sum(r) if all(x is not None for x in r) else None
    entry["updated"] = git_date(files)
    return entry


def tracked_outputs():
    out = subprocess.run(["git", "ls-files"], capture_output=True, text=True).stdout.split()
    return {f for f in out if f.endswith(OUTPUT_EXT) and f not in NOT_OUTPUTS
            and not f.startswith(NOT_OUTPUT_DIRS)}


def view_label(c, key):
    """Label of one view of a chart with "switches": the chosen option of each switch, joined."""
    parts = []
    for labels, i in zip(c["switches"], map(int, key.split(","))):
        if len(labels) > 1:
            parts.append(labels[i])
        elif i:
            parts.append(labels[0])
    return ", ".join(parts)


def views_of(c):
    """All images of a chart as (key, file, label), the default first. A chart can have one "toggle" (one
    row of buttons) or several "switches" with a "views" map {"i,j": file}; a switch with one label is on/off."""
    if c.get("switches"):
        k0 = ",".join("0" for _ in c["switches"])
        return [(k0, c["file"], view_label(c, k0))] + [(k, f, view_label(c, k)) for k, f in c["views"].items()]
    t = c.get("toggle")
    t = [] if not t else (t if isinstance(t, list) else [t])
    return [("0", c["file"], c.get("label", "All"))] + [(str(i + 1), x["file"], x["label"]) for i, x in enumerate(t)]


def switch_specs(c):
    if c.get("switches"):
        return c["switches"]
    v = views_of(c)
    return [[lab for _, _, lab in v]] if len(v) > 1 else []


def toggles(c):
    """The other images of a chart (not the default), as {"file", "label"}."""
    return [{"file": f, "label": lab} for _, f, lab in views_of(c)[1:]]


def png_size(f):
    """(width, height) of a PNG in the repo, from its header; None if it can't be read. Written into the
    <img> tags so the page keeps room for each chart before it loads (otherwise jumps to a section land short)."""
    try:
        with open(os.path.join(ROOT, f), "rb") as fh:
            head = fh.read(24)
        return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
    except OSError:
        return None


def dims(f):
    wh = png_size(f)
    return f' width="{wh[0]}" height="{wh[1]}"' if wh else ""


def wide_of(f):
    """A chart's landscape copy for desktop topic pages: <folder>/wide/<name>."""
    return os.path.join(os.path.dirname(f), "wide", os.path.basename(f))


WIDE_MQ = "(min-width: 800px)"


def square_of(f):
    """A chart's square copy, for downloads only (solid background): <folder>/square/<name>; see solid_of."""
    return os.path.join(os.path.dirname(f), "square", os.path.basename(f))


def solid_of(f):
    """A chart's copy on solid green, for sharing on white pages: <folder>/solid/<name>."""
    return os.path.join(os.path.dirname(f), "solid", os.path.basename(f))


# ---------- gather ----------
sections = CAT["sections"]
catalogued = set()


def units(s):
    """A section and its subsections, which have the same charts/data/readme fields."""
    return [s, *s.get("subsections", [])]


def data_paths(spec):
    """The files behind an interactive's "data": a path, {"file", "columns"} or {"name": either of those}."""
    d = spec.get("data")
    if not d:
        return []
    if isinstance(d, str) or "file" in d:
        d = {"": d}
    return [v if isinstance(v, str) else v["file"] for v in d.values()]


for s in (u for sec in sections for u in units(sec)):
    for item in s.get("charts", []) + s.get("data", []):
        expand(item)
        catalogued.update(item["files"])
        for t in toggles(item):
            catalogued.update(expand(t)["files"])
        for _, f, _ in views_of(item):
            extra = ([solid_of(f)] if item.get("solid") else []) + \
                    ([wide_of(f)] + ([solid_of(wide_of(f))] if item.get("solid") else []) if item.get("wide") else []) + \
                    ([solid_of(square_of(f))] if item.get("square") and item.get("solid") else [])
            for x in extra:
                if not os.path.exists(x):
                    sys.exit(f"Missing chart copy: {x}")
                catalogued.add(x)
    if s.get("interactive"):
        ov = s["interactive"].get("overview")
        for f in [s["interactive"]["html"], *data_paths(s["interactive"]),
                  *([ov["html"]] if isinstance(ov, dict) else [])]:
            if not (glob.glob(f) if "*" in f else os.path.exists(f)):
                sys.exit(f"Missing interactive file in catalog.json: {f}")
    for r in [s["readme"], *s.get("extra_readmes", [])]:
        if not os.path.exists(r):
            sys.exit(f"Missing README in catalog.json: {r}")
        catalogued.add(r)

missing = sorted(tracked_outputs() - catalogued)
if missing:
    print("Not in catalog.json yet:\n  " + "\n  ".join(missing))
if "--check" in sys.argv:
    sys.exit(1 if missing else 0)

# Sections with "hidden": true stay in catalog.json (so --check passes) but are left off the page.
sections = [s for s in sections if not s.get("hidden")]
n_charts = (sum(1 for s in sections for c in s["charts"] if not c.get("old"))
            + sum(s.get("interactive", {}).get("charts", 0) for s in sections))
# Data entries with "hidden": true (pipeline inputs whose contents are in other tables) stay catalogued
# but are not shown.
n_data = sum(len(d["files"]) for sec in sections for s in units(sec) for d in s.get("data", []) if not d.get("hidden"))
last = max(i["updated"] for sec in sections for s in units(sec) for i in s.get("charts", []) + s.get("data", []))
built = datetime.date.today().isoformat()
version = CAT["page_version"]

# Topics (v82): the overview groups the sections under four questions. Each topic shows its lead section's charts
# and a small picture card for each of its other pages. A visible section that no topic names goes into "More".
SEC = {s["id"]: s for s in sections}
topics = [dict(t, sections=[i for i in t["sections"] if i in SEC]) for t in CAT.get("topics", [])]
topics = [t for t in topics if t["sections"]]
_named = {i for t in topics for i in t["sections"]}
if any(s["id"] not in _named for s in sections):
    topics.append({"id": "t-more", "title": "More", "sections": [s["id"] for s in sections if s["id"] not in _named]})
for t in topics:
    if t.get("lead") not in t["sections"]:
        t["lead"] = t["sections"][0]

# Country pages (v82): one row per country from country/profiles.py, re-read on every build so the pages follow
# the model, papers and funding outputs.
import importlib.util
_spec = importlib.util.spec_from_file_location("profiles", os.path.join("country", "profiles.py"))
profiles = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(profiles)
COUNTRIES, CMETA = profiles.build(write=True)
_spec = importlib.util.spec_from_file_location("dutch", os.path.join("country", "dutch.py"))
dutch = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dutch)


def nice_date(iso):
    d = datetime.date.fromisoformat(iso)
    return f"{d.day} {d.strftime('%b %Y')}"


e = html.escape

# The credit under every chart, as in the downloads: "Siebe Rozendal · How To Solve A Disease? · CC BY 4.0".
# Interactive fragments write __CREDIT__ after their footer; the chart PNGs draw the same row with
# tools/chart_credit.py. "CC BY 4.0" links to the licence note at the bottom of the page.
PUB = CAT["subtitle"]
CC_BY = "https://creativecommons.org/licenses/by/4.0/"
# On the page "CC BY 4.0" sits at the right end of the row (no dot), so on a phone it drops to its own line cleanly.
CREDIT_HTML = (f'<div class="credit-row"><span class="who"><b>{e(CAT["author"]["name"])}</b><i>·</i>'
               f'<span class="pub">{e(PUB)}</span></span><a class="lic" href="#licence">CC BY 4.0</a></div>')


# One citation for the ME/CFS burden model everywhere (user's request, v93), linked to the model's page. Fragments
# write __MODEL__ in their text; panel footers link it when their source names it (srcHTML() in SCRIPT).
MODEL_CITE = "Rozendal, 2026. ME/CFS burden model."


def model_link():
    return page_link("global-burden", e(MODEL_CITE), "cite")


def profile_row(iso):
    with open(os.path.join("country", "country_profiles.csv"), newline="") as f:
        row = next(r for r in csv.DictReader(f) if r["iso2"] == iso)
    def num(v):
        try:
            return float(v) if any(c in v for c in ".eE") else int(v)
        except ValueError:
            return v
    return {k: num(v) for k, v in row.items()}


def rvb_table():
    """The folded data table on the research-vs-burden page as plain HTML, for readers without scripts (AI agents, some
    crawlers; v160). The page's script redraws it with the same numbers when the reader picks another trend line:
    keep the columns and rounding the same as table() in expanded/burden_interactive.html."""
    def sig(v, n=2):
        return f"{float(f'{v:.{n}g}'):g}"

    def dalys(v):
        return sig(v / 1e6, 3 if v >= 1e7 else 2) + "M" if v >= 1e6 else f"{v / 1e3:.0f}k" if v >= 1e3 else f"{v:.0f}"

    def num(v):
        return f"{math.floor(v + 0.5):,}" if v >= 100 else sig(v)   # halves up, as in the browser

    def times(v):
        return (f"{v:.0f}" if v >= 10 else f"{v:.1f}" if v >= 1 else "<0.01" if v < 0.01 else sig(v)) + "×"
    head = ["Disease or group", "Group", "Disease burden (DALYs)", "Papers/yr", "Shortfall", "Rank", "Trials/yr", "Shortfall", "Rank"]
    out = ["<tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr>"]
    for r in RVB:
        cells = [e(r["category"]) + (" (mainly low-income regions)" if r["mainly_low_income_regions"] == "yes" else ""),
                 dalys(r["burden_dalys"])]
        for m in export_table.METRICS:
            cells += ([num(r[f"{m}_per_year"]), times(r[f"{m}_shortfall_ratio"]), str(r[f"{m}_shortfall_rank"])]
                      if f"{m}_per_year" in r else ["–"] * 3)
        out.append(f"<tr><td>{e(r['disease'])}</td>" + "".join(f"<td>{c}</td>" for c in cells) + "</tr>")
    out.append('<tr><td colspan="9">Against the trend of common worldwide diseases.</td></tr>')
    return "\n".join(out)


def fill_credit(frag):
    # <!-- include:path --> puts a shared file in place (the global burden flowchart, on the model page and the overview)
    frag = re.sub(r"<!-- include:([\w./-]+) -->", lambda m: open(m.group(1)).read(), frag)
    # __JSON(path)__ puts a small JSON file in place, for a shared card that carries its own numbers (the "Diseases with
    # a fix" card, on the 173-disease page and on its own page)
    frag = re.sub(r"__JSON\(([\w./-]+)\)__", lambda m: json.dumps(json.load(open(m.group(1))), separators=(",", ":"),
                                                                 ensure_ascii=False).replace("</", "<\\/"), frag)
    # __ROWS(path|a,b.c)__ puts picked fields of a JSON file's "rows" in place, as lists (a light copy for one chart)
    def picked(m):
        out = []
        for r in json.load(open(m.group(1)))["rows"]:
            vals = []
            for key in m.group(2).split(","):
                v = r
                for part in key.split("."):
                    v = v.get(part) if isinstance(v, dict) else None
                vals.append(v)
            out.append(vals)
        return json.dumps(out, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    frag = re.sub(r"__ROWS\(([\w./-]+)\|([\w.,]+)\)__", picked, frag)
    # __CARD(id)__ puts that page's picture card in place, so a fragment can point to another page
    frag = re.sub(r"__CARD\(([\w-]+)\)__", lambda m: thumb_card(SEC[m.group(1)]), frag)
    if "__RVB_TABLE__" in frag:
        frag = frag.replace("__RVB_TABLE__", rvb_table())
    # __PROFILE(NL)__ puts a country's row of country/country_profiles.csv in place (numbers as numbers), so a fragment
    # takes the burden model's national figures (the PAIS burden diagram uses the Netherlands)
    frag = re.sub(r"__PROFILE\((\w\w)\)__", lambda m: json.dumps(profile_row(m.group(1)), separators=(",", ":")), frag)
    return (frag.replace("__CREDIT__", CREDIT_HTML).replace("__MODEL__", model_link())
            .replace("__MODEL_URL__", page_href("global-burden")))


MD_LINK = re.compile(r"\[([^\]]+)\]\((https://[^)\s]+)\)")   # in findings (v162)


def finding_html(t):
    """*text* is shown bold (the user's emphasis), [text](https://...) as a link; the model citation becomes a link."""
    h = re.sub(r"\*([^*]+)\*", r"<strong>\1</strong>", e(t))
    h = MD_LINK.sub(lambda m: f'<a href="{m.group(2)}" target="_blank" rel="noopener">{m.group(1)}</a>', h)
    return h.replace(e(MODEL_CITE), model_link())


def paras(s):
    """A section's finding as a list of paragraphs (v137); a hidden section may still have one string."""
    f = s["finding"]
    return [f] if isinstance(f, str) else f


def plain(s):
    """A section's finding without the *emphasis* marks and link addresses, for meta descriptions and JSON-LD."""
    return MD_LINK.sub(r"\1", " ".join(paras(s)).replace("*", ""))


def intro_html(s):
    """The text above a page's charts (v137, user's choice "B: Short"): a few short paragraphs, then the method ("how":
    [[label, text], ...]) and the README links folded under "How this was counted"."""
    ps = "".join(f'<p{" class=\"lead\"" if i == 0 else ""}>{finding_html(t)}</p>' for i, t in enumerate(paras(s)))
    how = "".join(f"<li><b>{e(a)}:</b> {finding_html(t)}</li>" for a, t in s.get("how", []))
    how = f"<ul>{how}</ul>" if how else ""
    return (f'<div class="finding">{ps}</div>\n    <div class="qa"><details><summary>How this was counted</summary>{how}'
            f'<p class="full">Full method: {readme_links(s)}</p></details></div>')


def intro_md(s):
    md = lambda t: re.sub(r"\*([^*]+)\*", r"**\1**", t)
    out = []
    for t in paras(s):
        out += [md(t), ""]
    return out + [f"- {a}: {md(t)}" for a, t in s.get("how", [])] + ([""] if s.get("how") else [])


# On a Vercel preview of a branch, charts load from that branch instead of main, so new and redrawn PNGs show before the
# merge (v162, user's report). The build writes in the branch it ran on; if an image is not there (any more), main's is
# used. Does nothing on the real site. Must come before the page script, which reads these addresses.
_branch = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True).stdout.strip()
PREVIEW_JS = "" if _branch in ("", BRANCH) else """<script>
(function () {
  if (!/^pais-data-git-(?!main-).*\\.vercel\\.app$/.test(location.hostname)) return;
  var M = __MAIN__, B = __BRANCH__;
  function swap(el, a, b) {
    [].forEach.call(el.attributes, function (x) { if (x.value.indexOf(a) >= 0) x.value = x.value.split(a).join(b); });
  }
  document.querySelectorAll("main *").forEach(function (el) { swap(el, M, B); });
  addEventListener("error", function (ev) {
    var i = ev.target;
    if (i.tagName !== "IMG" || (i.currentSrc || i.src).indexOf(B) < 0) return;
    if (i.parentNode.tagName === "PICTURE") i.parentNode.querySelectorAll("source").forEach(function (s) { swap(s, B, M); });
    swap(i, B, M);
  }, true);
})();
</script>
""".replace("__MAIN__", json.dumps(RAW)).replace(
    "__BRANCH__", json.dumps(f"https://raw.githubusercontent.com/{REPO}/{_branch}/"))


def page_script():
    return (("" if PAGE_BASE else PREVIEW_JS) + SCRIPT.replace("__MODEL_HREF__", json.dumps(page_href("global-burden")))
            .replace("__MODEL_EXT__", "true" if PAGE_BASE else "false"))


def licence_html():
    """Plain-English note on what the licence allows, at the bottom of every page."""
    return f"""<details class="licence" id="licence"><summary>Free to use with credit (CC BY 4.0)</summary>
    <p>Charts, text and tables here are {link(CC_BY, "CC BY 4.0")}. You can share,
    copy and adapt them, also commercially: in an article, a talk, or a company&rsquo;s fundraising deck. Two
    conditions: give credit with the name {e(CAT["author"]["name"])} or a link to {link(CAT["site"], "this site")} (either is enough),
    and say if you changed anything. Leaving the credit line on the image is enough. Removing it, or presenting
    the work as your own, is not allowed.</p>
    <p>Some data keep their own terms. GBD 2023 (IHME) and WHO ICTRP data are free for non-commercial use only,
    so commercial users should check {link("https://www.healthdata.org/node/822", "IHME&rsquo;s")} and
    {link("https://www.who.int/tools/clinical-trials-registry-platform/network/who-data-set/downloading-records-from-the-ictrp-database", "WHO ICTRP&rsquo;s")}
    terms for charts built on them. PubMed and ClinicalTrials.gov counts have no such limit. Code is GPL-3.0.</p>
  </details>"""


# ---------- HTML ----------
def link(href, text, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<a{c} href="{e(href)}" target="_blank" rel="noopener">{text}</a>'


IMG_BASE = ""   # prefix for <img src>; set per output below
PAGE_BASE = ""  # prefix for links to topic pages; absolute in the artifact copy


def page_href(sid):
    return f"{PAGE_BASE}{sid}.html"


def page_link(sid, text, cls=""):
    c = f' class="{cls}"' if cls else ""
    ext = ' target="_blank" rel="noopener"' if PAGE_BASE else ""
    return f'<a{c} href="{e(page_href(sid))}"{ext}>{text}</a>'


def png_size(path):
    """(width, height) from a PNG's header."""
    with open(path, "rb") as fh:
        head = fh.read(24)
    return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")


def sticky_strip(c):
    """Catalog "sticky_title" (share of the image height that holds the drawn title): a strip with the top of the
    same image, laid over its title. The page script shows it, pinned, while a long chart scrolls (see .stk-img)."""
    frac = c.get("sticky_title")
    if not frac or views_of(c)[1:]:
        return ""
    w, h = png_size(c["file"])
    th = round(h * frac)
    return (f'\n        <div class="stk-img" aria-hidden="true" style="--img:url(&quot;{e(IMG_BASE + c["file"])}&quot;);'
            f'aspect-ratio:{w}/{th};margin-bottom:-{th / w * 100:.3f}%"></div>')


def chart_id(c):
    return "c-" + os.path.splitext(os.path.basename(c["file"]))[0]


def script_links(scripts, label=None):
    """One link per script: "script" in catalog.json can name several, separated by commas."""
    names = [x.strip() for x in scripts.split(",")]
    return ", ".join(link(BLOB + n, e(label or n) if len(names) == 1 or not label else e(os.path.basename(n))) for n in names)


def chart_card(c, bare=False, wide_ok=False):
    """A chart with its title, caption and links (earlier versions only); bare=True (all current charts) shows the image and switches only.
    wide_ok: the overview's main chart, which also uses its landscape copy on desktop."""
    f = c["file"]
    script = script_links(c["script"], "Script") if c.get("script") else ""
    solid = c.get("solid")
    wide = c.get("wide") and (not bare or wide_ok)   # landscape copies on desktop topic pages
    solid_link = link(RAW + solid_of(f), "Solid background", "solid") if solid else ""
    toggle, views = "", ""
    v = views_of(c)
    wide_attrs = ""
    col = lambda fn: e("|".join(fn(x) for _, x, _ in v))
    if wide:
        wide_attrs = f' data-wide="{col(lambda x: IMG_BASE + wide_of(x))}" data-wraws="{col(lambda x: RAW + wide_of(x))}"'
    # Download menu (also on the overview): the solid wide and square copies of each view.
    if solid and c.get("wide"):
        wide_attrs += f' data-wsolids="{col(lambda x: RAW + solid_of(wide_of(x)))}"'
    if solid and c.get("square"):
        wide_attrs += f' data-ssolids="{col(lambda x: RAW + solid_of(square_of(x)))}"'
    if len(v) > 1:
        # Images with the same layout; the switches pick which one shows.
        col = lambda fn: e("|".join(fn(x) for _, x, _ in v))
        views = (f' data-keys="{e("|".join(k for k, _, _ in v))}" data-views="{col(lambda x: IMG_BASE + x)}"'
                 f' data-paths="{col(lambda x: x)}" data-raws="{col(lambda x: RAW + x)}"'
                 + (f' data-solids="{col(lambda x: RAW + solid_of(x))}"' if solid else ""))
        groups = []
        for i, labels in enumerate(switch_specs(c)):
            if len(labels) > 1:
                b = "".join(f'<button type="button" data-sw="{i}" data-v="{j}" aria-pressed="{"true" if j == 0 else "false"}">{e(l)}</button>'
                            for j, l in enumerate(labels))
                groups.append(f'<div class="toggle" role="group" aria-label="Chart view">{b}</div>')
            else:
                groups.append(f'<button type="button" class="pill" data-sw="{i}" aria-pressed="false"><i></i>{e(labels[0])}</button>')
        toggle = '\n        <div class="switches">' + "".join(groups) + "</div>"
    solid_attr = f' data-solid="{e(RAW + solid_of(f))}"' if solid else ""
    if c.get("years"):
        # Tap a year: its column in each image of this chart (tall and wide) and what the pop-up shows (see the script)
        yrs = json.load(open(c["years"]))
        yrs = {k: yrs[k] for _, x, _ in v for k in (x, wide_of(x)) if k in yrs}
        wide_attrs += f' data-years="{e(json.dumps(yrs, ensure_ascii=False, separators=(",", ":")))}"'
    return f"""
      <figure class="chart" id="{e(chart_id(c))}"{views}{wide_attrs}>{toggle}{sticky_strip(c)}
        <button class="chart-img" type="button" data-full="{e(IMG_BASE + f)}"{solid_attr} data-title="{e(c['title'])}" aria-label="Open {e(c['title'])} full size">
          {f'<picture><source media="{WIDE_MQ}" srcset="{e(IMG_BASE + wide_of(f))}"{dims(wide_of(f))}>' if wide else ""}<img src="{e(IMG_BASE + f)}"{dims(f)} alt="{e(c['title'])}" loading="lazy" decoding="async">{"</picture>" if wide else ""}
        </button>{"" if bare else f"""
        <figcaption>
          <p>{e(c['caption'])}</p>
          <div class="links">
            {link(RAW + f, "Full size", "full")}{solid_link}{script}
          </div>
        </figcaption>"""}
      </figure>"""


def data_row(d):
    files = d["files"]
    meta = [f"{d['rows']:,} rows" if d["rows"] is not None else None, human_size(d["size"]),
            f"updated {nice_date(d['updated'])}"]
    meta = " · ".join(m for m in meta if m)
    if len(files) == 1:
        f = files[0]
        name = link(BLOB + f, e(os.path.basename(f)), "fname")
        view = f.endswith((".csv", ".json", ".txt"))
        actions = (link(BLOB + f, "View") if view else "") + link(RAW + f, "Download")
    else:
        name = f'<span class="fname">{e(os.path.basename(d["file"]))}</span>'
        actions = "".join(link(RAW + f, e(os.path.basename(f))) for f in files)
    folder = os.path.dirname(files[0]) + "/"
    script = f' · made by {script_links(d["script"])}' if d.get("script") else ""
    return f"""
        <li class="data">
          <div class="data-main">
            <div class="data-name">{name}<span class="folder">{e(folder)}</span></div>
            <p>{e(d['about'])}</p>
            <div class="meta">{meta}{script}</div>
          </div>
          <div class="actions">{actions}</div>
        </li>"""


def load_data(path):
    """JSON as is; CSV as a list of row objects, with numbers parsed and blanks as null.
    A path with * means the newest file (by the date in its name), e.g. global_burden/pais_draws_*.json,
    so a page follows a model rerun without editing catalog.json."""
    if "*" in path:
        found = sorted(glob.glob(path))
        if not found:
            sys.exit(f"No file matches {path}")
        path = found[-1]
    if not path.endswith(".csv"):
        return json.load(open(path))

    def cell(v):
        if v == "":
            return None
        try:
            return float(v) if any(c in v for c in ".eE") else int(v)
        except ValueError:
            return v
    with open(path, newline="", encoding="utf-8") as f:
        return [{k: cell(v) for k, v in r.items()} for r in csv.DictReader(f)]


def load_spec(v):
    """A data path, or {"file": csv, "columns": [...]} -> {column: [values, ...]} (one array per column)."""
    if isinstance(v, dict):
        rows = load_data(v["file"])
        return {c: [r[c] for r in rows] for c in v["columns"]}
    return load_data(v)


def interactive_html(s, full):
    spec = s["interactive"]
    frag = fill_credit(open(spec["html"]).read())
    if spec.get("data"):  # optional: some fragments hold their own numbers
        d = spec["data"]
        d = {k: load_spec(v) for k, v in d.items()} if isinstance(d, dict) and "file" not in d else load_spec(d)
        if not full and spec.get("page_only_keys"):   # data only the topic page's parts use, e.g. the per-country
            drop = set(spec["page_only_keys"])         # ranges of the shortfall list ("rng"): left out of other pages

            def walk(v):
                if isinstance(v, dict):
                    return {k: walk(x) for k, x in v.items() if k not in drop}
                return [walk(x) for x in v] if isinstance(v, list) else v
            d = walk(d)
        data = json.dumps(d, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
        # fragments name the placeholder in their header comment: fill only the code, or every page carries a
        # second copy of the data inside that comment (it did until v102)
        frag = re.sub(r"<!--.*?-->", lambda m: m.group(0).replace("__BVR_DATA__", "(data)").replace("__DATA__", "(data)"),
                      frag, flags=re.S)
        frag = frag.replace("__BVR_DATA__", data).replace("__DATA__", data)
    if not full:  # the overview: the charts only; the title links to the topic page for the rest
        frag = re.sub(r"<!-- more:start -->.*?<!-- more:end -->", "", frag, flags=re.S)
        frag = re.sub(r"<!-- page-only:start -->.*?<!-- page-only:end -->", "", frag, flags=re.S)
    return frag


def snapshot_html(s):
    """A small overview fragment ("overview": {"html", "pick"}) that gets only the picked parts of the
    interactive's data, given as slash paths into the JSON, so the overview stays light."""
    ov = s["interactive"]["overview"]
    full = load_data(s["interactive"]["data"])

    def walk(path):
        v = full
        for k in path.split("/"):
            v = v[k]
        return v
    data = json.dumps({k: walk(v) for k, v in ov["pick"].items()}, separators=(",", ":"), ensure_ascii=False)
    return fill_credit(open(ov["html"]).read()).replace("__DATA__", data.replace("</", "<\\/"))


def readme_links(s):
    return "".join(link(BLOB + r, e(r)) for r in [s["readme"], *s.get("extra_readmes", [])])


def title_html_of(t, tag="h2", href=None):
    """Title with the part after the first comma ("120 diseases") set small."""
    main, _, rest = t.partition(", ")
    inner = e(main) + (f' <span class="tsub">{e(rest)}</span>' if rest else "")
    if href:
        ext = ' target="_blank" rel="noopener"' if PAGE_BASE else ""
        inner = f'<a href="{e(href)}"{ext}>{inner}</a>'
    return f"<{tag}>{inner}</{tag}>"


ANOTE_JS = """<script>
(function (n) {
  var o = n.querySelector("[data-open]"), x = n.querySelector(".anote-x");
  n.classList.add("fold", "cut");
  o.onclick = function () { n.classList.remove("cut"); x.focus({ preventScroll: true }); };
  n.querySelector("[data-close]").onclick = function () {
    n.classList.add("cut"); o.focus({ preventScroll: true });
    if (n.getBoundingClientRect().top < 0) n.scrollIntoView({ block: "start", behavior: "instant" });
  };
})(document.currentScript.previousElementSibling);
</script>"""


def author_note_html(s):
    """Optional "author_note" (list of paragraphs): a signed note from the author after a topic page's intro text.
    "[more]" in a paragraph folds everything after it behind a "Read more" button. The script folds it, so readers
    without scripts get the whole note."""
    note = s.get("author_note")
    if not note:
        return ""
    ps, folded = "", False
    for t in note:
        head, cut, rest = t.partition(" [more] ")
        if cut:
            folded = True
            ps += (f'<p>{e(head)} <button type="button" class="anote-b" data-open aria-expanded="false">Read more</button>'
                   f'<span class="anote-x" tabindex="-1">{e(rest)}</span></p>')
        else:
            ps += f'<p{" class=anote-x" if folded else ""}>{e(t)}</p>'
    if folded:
        ps += '<button type="button" class="anote-b" data-close aria-expanded="true">Read less</button>'
    return (f'<aside class="anote" aria-label="Author\'s note"><div class="anote-h">Author\'s note</div>{ps}</aside>'
            + (ANOTE_JS if folded else "") + "\n    ")


def section_html(s, page=False):
    if not page:
        return overview_section(s)
    parts = [f"""
  <section id="{e(s['id'])}">
    <header class="sec-head">
      {title_html_of(s['title'], "h1")}
    </header>
    {intro_html(s)}{author_note_html(s)}"""]
    fh = files_html(s)
    if s.get("interactive"):
        # "after_charts": the interactive follows the PNG charts (framing: chart A first, then the stacked charts)
        k = 1 if s["interactive"].get("after_charts") and any(not c.get("old") for c in s.get("charts", [])) else 0
        fh.insert(k, interactive_html(s, full=True))
    parts += fh
    for sub in s.get("subsections", []):
        parts.append(f"""    <div class="subsec" id="{e(sub['id'])}">
    <header class="sec-head">
      {title_html_of(sub['title'], "h3")}
    </header>
    {intro_html(sub)}""")
        parts += files_html(sub)
        parts.append("    </div>")
    parts.append("  </section>")
    return "\n".join(parts)


def main_is_interactive(s):
    spec = s.get("interactive")
    return bool(spec) and spec.get("overview", True) is not False and not spec.get("after_charts")


def overview_lead(s):
    """A topic's lead page on the overview (v91, user's request): one main panel at the full width (the interactive,
    or else the first chart, with its landscape copy on desktop); the page's other panels become picture cards
    ("more_panels" in the catalog, see panel_card)."""
    parts = [f"""
  <section id="{e(s['id'])}" class="ov">"""]   # no section title (v170, user's request): the topic's question above it, the chart's own title in it
    if main_is_interactive(s):
        ov = s["interactive"].get("overview", True)
        parts.append(interactive_html(s, full=False) if ov is True else snapshot_html(s))
    else:
        c = next(c for c in s.get("charts", []) if not c.get("old"))
        parts.append('    <div class="charts one">' + chart_card(c, bare=True, wide_ok=True) + "\n    </div>")
    parts.append('    ' + page_link(s["id"], f'Open page<span class="vh">: {e(s["title"])}</span> →', "ov-open"))
    parts.append("  </section>")
    return "\n".join(parts)


def panel_card(s, p):
    """A picture card for another panel of a lead page: docs/thumbs/<section>--<panel id>.png (tools/make_thumbs.py),
    linking to the panel on that page. p = {"id": element id on the page, "title", "sub", "file" (a PNG) or "dl"}."""
    name = f"{s['id']}--{p['id']}.png"
    ext = ' target="_blank" rel="noopener"' if PAGE_BASE else ""
    img = (f'<img src="{e(PAGE_BASE + "thumbs/" + name)}" width="340" height="220" alt="" loading="lazy" decoding="async">'
           if os.path.exists("docs/thumbs/" + name) else '<span class="tc-none" aria-hidden="true"></span>')
    sub = f'<span class="tc-s">{e(p["sub"])}</span>' if p.get("sub") else ""
    return f'<a class="tcard" href="{e(page_href(s["id"]) + "#" + p["id"])}"{ext}>{img}<span class="tc-t">{e(p["title"])}{sub}</span></a>'


def overview_section(s, tag="h2"):
    """Overview: the title (a link to the topic page) and the charts, nothing else. Findings, captions,
    notes, data files and subsections are on the topic page."""
    href = page_href(s["id"])
    parts = [f"""
  <section id="{e(s['id'])}" class="ov">
    <header class="ov-head">
      {title_html_of(s['title'], tag, href=href)}
      {page_link(s["id"], "Open page →", "open")}
    </header>"""]
    spec = s.get("interactive")
    inter = []
    if spec:
        ov = spec.get("overview", True)
        if ov is True:
            inter.append(interactive_html(s, full=False))
        elif isinstance(ov, dict):
            inter.append(snapshot_html(s))
    charts = [c for c in s.get("charts", []) if not c.get("old")]
    if spec and spec.get("after_charts"):
        inter, parts_after = [], inter
    else:
        parts_after = []
    parts += inter
    if charts:
        parts.append('    <div class="charts">' + "".join(chart_card(c, bare=True) for c in charts) + "\n    </div>")
    parts += parts_after
    parts.append("  </section>")
    return "\n".join(parts)


def files_html(s):
    """Chart grid, data block and earlier versions of a section or subsection."""
    charts = [c for c in s.get("charts", []) if not c.get("old")]
    old_charts = [c for c in s.get("charts", []) if c.get("old")]
    data = [d for d in s.get("data", []) if not d.get("old") and not d.get("hidden")]
    old_data = [d for d in s.get("data", []) if d.get("old") and not d.get("hidden")]
    parts = []
    if charts:
        parts.append('    <div class="charts">' + "".join(chart_card(c, bare=True, wide_ok=True) for c in charts) + "\n    </div>")
    if data:
        label = "Data behind these charts" if charts or s.get("interactive") else "Data files"
        parts.append(f'    <details class="datablock"><summary>{label} <span class="count">{len(data)}</span></summary>\n'
                     '    <ul class="datalist">' + "".join(data_row(d) for d in data) + "\n    </ul></details>")
    if old_charts or old_data:
        n = len(old_charts) + len(old_data)
        inner = ""
        if old_charts:
            inner += '<div class="charts old">' + "".join(chart_card(c) for c in old_charts) + "</div>"
        if old_data:
            inner += '<ul class="datalist">' + "".join(data_row(d) for d in old_data) + "</ul>"
        parts.append(f'    <details class="older"><summary>Earlier versions ({n})</summary>{inner}</details>')
    return parts


def short_title(t):
    return t.split(",")[0].split(" (")[0]


def toc_html(current=None):
    """Contents bar, collapsed by default: the four topics, each with its pages (the part after the first comma
    set small). On the overview (current=None) the links jump within the page, the bar is sticky and names the
    topic in view; elsewhere they open the pages, and the bar names the current page (or `current` if a string)."""
    ext = ' target="_blank" rel="noopener"' if current is not None and PAGE_BASE else ""
    groups = []
    for t in topics:
        th = f"#{t['id']}" if current is None else f"{PAGE_BASE}index.html#{t['id']}"
        dt = f' data-toc="{e(t["id"])}"' if current is None else ""
        subs = []
        for sid in t["sections"]:
            s = SEC[sid]
            main, _, rest = s["title"].partition(", ")
            sub = f' <span class="tsub">{e(rest)}</span>' if rest else ""
            href = f"#{sid}" if current is None else page_href(sid)
            here = ' aria-current="true"' if s is current else ""
            subs.append(f'<li><a href="{e(href)}"{ext}{here}>{e(main)}{sub}</a></li>')
        groups.append(f'<li class="toc-t"><a href="{e(th)}"{ext}{dt}>{e(t["title"])}</a><ol>{"".join(subs)}</ol></li>')
    cur = e(current if isinstance(current, str) else short_title(current["title"])) if current else ""
    return f"""<nav class="toc{' toc-static' if current else ''}" id="toc" aria-label="Contents">
  <div class="wrap">
    <button class="toc-btn" type="button" aria-expanded="false" aria-controls="toc-drop">
      <span class="lab">Contents</span><span class="cur">{cur}</span><span class="chev" aria-hidden="true"></span>
    </button>
    <div class="toc-drop" id="toc-drop" hidden><ol class="toc-list">{"".join(groups)}</ol></div>
  </div>
</nav>"""

def head(title, path="", desc=None, ld=None):
    """<head> tags for one page. path is the page's file name ("" for the overview). For search engines:
    a canonical URL, a description of the page itself and schema.org data (JSON-LD)."""
    full = e(CAT['title'] + ' · ' + CAT['subtitle'])
    og = OG_TITLE if title == FULL_TITLE else title.replace(" · " + CAT["subtitle"], "")  # topic pages: "<section> · Data & Graphs"
    url = SITE + path
    out = (HEAD.replace(f"<title>{full}</title>", f"<title>{e(title)}</title>", 1)
           .replace(f'<meta property="og:title" content="{e(OG_TITLE)}">', f'<meta property="og:title" content="{e(og)}">', 1))
    # each page's own link preview (tools/make_previews.py, user's request 2026-12-17); the overview and /mycountry keep
    # docs/preview.png
    stem = path[:-5] if path.endswith(".html") else ""
    if stem and os.path.exists(os.path.join("docs", "previews", stem + ".png")):
        out = re.sub(r'<meta property="og:image" content="[^"]*">',
                     f'<meta property="og:image" content="{e(SITE)}previews/{e(stem)}.png">', out, count=1)
        out = re.sub(r'<meta property="og:image:alt" content="[^"]*">',
                     f'<meta property="og:image:alt" content="{e("Main chart of the page: " + og)}">', out, count=1)
    if desc:
        out = out.replace(f'<meta name="description" content="{e(CAT["tagline"])}">',
                          f'<meta name="description" content="{e(desc)}">', 1)
    out += f'\n<link rel="canonical" href="{e(url)}">\n<meta property="og:url" content="{e(url)}">'
    if ld:
        out += f'\n<script type="application/ld+json">{json_ld(ld)}</script>'
    return out


def json_ld(obj):
    return json.dumps({"@context": "https://schema.org", **obj}, ensure_ascii=False).replace("</", "<\\/")


def short_desc(text, n=155):
    """A search-result description: the first n characters, cut at a word."""
    text = " ".join(text.split())
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0].rstrip(",;:") + "…"


PERSON = {"@type": "Person", "name": CAT["author"]["name"], "url": CAT["blog"],
          "sameAs": [CAT["blog"]] + [l["url"] for l in CAT["author"]["links"]]}
SITE_LD = {"@type": "WebSite", "name": CAT["title"] + " · " + CAT["subtitle"], "url": SITE,
           "description": CAT["tagline"], "author": PERSON, "license": "https://creativecommons.org/licenses/by/4.0/",
           "isPartOf": {"@type": "Blog", "name": CAT["subtitle"], "url": CAT["blog"]}}


def topic_ld(s):
    """A topic page with data files is a schema.org Dataset (Google Dataset Search reads these); without, a WebPage."""
    files = [(f, d) for u in units(s) for d in u.get("data", []) if not d.get("old") and not d.get("hidden") for f in d["files"]]
    base = {"name": s["title"], "description": plain(s), "url": SITE + f"{s['id']}.html", "author": PERSON,
            "isPartOf": {"@type": "WebSite", "name": CAT["title"] + " · " + CAT["subtitle"], "url": SITE}}
    if not files:
        return {"@type": "WebPage", **base}
    fmt = {".csv": "text/csv", ".json": "application/json", ".tsv": "text/tab-separated-values"}
    return {"@type": "Dataset", **base, "creator": PERSON, "license": "https://creativecommons.org/licenses/by/4.0/",
            "isAccessibleForFree": True, "dateModified": built,
            "distribution": [{"@type": "DataDownload", "name": os.path.basename(f), "description": d["about"], "contentUrl": RAW + f,
                              "encodingFormat": fmt.get(os.path.splitext(f)[1], "application/octet-stream")} for f, d in files]}


# Link-preview title. Signal shows at most two title lines beside the image and the description below it, so
# the Substack name is joined with no-break spaces: the line breaks after "Data & Graphs ·", not inside it.
OG_TITLE = CAT["title"] + " · " + CAT["subtitle"].replace(" ", "\u00a0")

# The old GitHub Pages address (still served from docs/) sends visitors on to the site's own domain, keeping
# the page and #anchor. Pages cannot send a server redirect; this plus the canonical tags tells Google it moved.
OLD_HOST = f"{REPO.split('/')[0]}.github.io"
MOVE_JS = ("" if OLD_HOST in SITE else
           f'<script>if(location.hostname==="{OLD_HOST}")location.replace("{SITE}"+location.pathname.replace(/^\\/{REPO.split("/")[1]}\\/?/,"")+location.search+location.hash);</script>\n')

# Zoom for the scatter plots (v103, user's request): the mouse wheel or a trackpad pinch over the plot, a two-finger
# pinch on a touch screen; drag with the mouse (or move the two fingers) to pan; double-click or "Reset zoom" to go
# back. One finger still scrolls the page, and the wheel still scrolls it while the page is already scrolling or the
# chart is fully zoomed out. In the head, so it exists before the fragments draw. Charts keep their own drawing:
# they ask plotZoom.view() for the window to draw (in axis units: log10 on log axes) and call plotZoom.on() after each
# draw with the plot area in svg pixels.
ZOOM_JS = """<script>
(function () {
  var MAXZ = 50, lastScroll = 0, lastWheel = 0;
  addEventListener("scroll", function () { lastScroll = Date.now(); }, { passive: true, capture: true });
  function shift(a, w, lo, hi) { a = Math.max(lo, Math.min(hi - w, a)); return [a, a + w]; }
  var Z = window.plotZoom = {
    // d = the full window [x0, x1, y0, y1]; key = the reader's choices that make a new chart (zoom resets when it changes);
    // start = a smaller window the chart opens at (optional; its button then says "Show all")
    view: function (host, key, d, start) {
      if (host.pzKey !== key) { host.pzKey = key; host.pz = start ? start.slice() : null; host.pzStart = !!start; }
      host.pzD = d.slice();
      var z = host.pz;
      if (z) {
        var x = shift(z[0], Math.min(z[1] - z[0], d[1] - d[0]), d[0], d[1]), y = shift(z[2], Math.min(z[3] - z[2], d[3] - d[2]), d[2], d[3]);
        host.pz = [x[0], x[1], y[0], y[1]];
        if (!Z.zoomed(host)) host.pz = null;
      }
      return (host.pz || d).slice();
    },
    zoomed: function (host) {
      var z = host.pz, d = host.pzD;
      return !!(z && d) && (z[1] - z[0] < (d[1] - d[0]) * 0.999 || z[3] - z[2] < (d[3] - d[2]) * 0.999);
    },
    // box = the plot area {l, t, r, b} in svg pixels; redraw draws the chart again on the same host
    on: function (host, box, redraw) {
      host.pzBox = box; host.pzRedraw = redraw;
      if (getComputedStyle(host).position === "static") host.style.position = "relative";
      host.style.touchAction = "pan-x pan-y";  // the browser leaves pinches on the plot to us
      if (!host.pzOn) { host.pzOn = 1; listen(host); }
      var zm = Z.zoomed(host), svg = plotSvg(host);
      host.classList.toggle("pz-zoomed", zm);
      if (zm && svg) {
        var b = document.createElement("button"), sr = svg.getBoundingClientRect(), hr = host.getBoundingClientRect(), k = sr.width / svg.viewBox.baseVal.width;
        b.type = "button"; b.className = "pz-reset"; b.textContent = host.pzStart ? "Show all" : "Reset zoom";
        b.style.left = (sr.left - hr.left + box.l * k + 6) + "px"; b.style.top = (sr.top - hr.top + box.t * k + 6) + "px";
        b.addEventListener("click", function (e) { e.stopPropagation(); host.pz = null; schedule(host); });
        host.appendChild(b);
      }
      // a pinch's first touch targets stay in the page (hidden) while the chart redraws, so their touch events still arrive
      if (host.pzHold) {
        host.pzHold.forEach(function (n) { if (!n.isConnected) host.pzKeep.appendChild(n); });
        host.appendChild(host.pzKeep);
      }
    },
    // ticks for a zoomed log axis from 10^lo to 10^hi: powers of ten, or finer as the window narrows
    logTicks: function (lo, hi) {
      var sets = [[1], [1, 3], [1, 2, 5], [1, 2, 3, 5], [1, 1.5, 2, 3, 5, 7], [1, 2, 3, 4, 5, 6, 7, 8, 9]];
      for (var s = 0; s < sets.length; s++) {
        var out = [];
        for (var e = Math.floor(lo); e <= Math.ceil(hi); e++) sets[s].forEach(function (m) {
          var v = +(m * Math.pow(10, e)).toPrecision(3), l = Math.log10(v);
          if (l >= lo - 1e-9 && l <= hi + 1e-9) out.push(v); });
        if (out.length >= 3) return out;
      }
      return Z.linTicks(Math.pow(10, lo), Math.pow(10, hi));
    },
    linTicks: function (lo, hi) {
      var raw = (hi - lo) / 4, p = Math.pow(10, Math.floor(Math.log10(raw))), r = raw / p, st = (r < 1.5 ? 1 : r < 3.5 ? 2 : 5) * p, out = [];
      for (var v = Math.ceil(lo / st - 1e-9) * st; v <= hi + st * 1e-6; v += st) out.push(+v.toPrecision(12));
      return out;
    }
  };
  function plotSvg(host) { return host.querySelector(":scope > svg"); }
  function schedule(host) {
    if (host.pzRaf) return;
    host.pzRaf = requestAnimationFrame(function () { host.pzRaf = 0; if (host.pzRedraw) host.pzRedraw(); });
  }
  function cur(host) { return (host.pz || host.pzD).slice(); }
  function set(host, z) {
    var d = host.pzD, x = shift(z[0], z[1] - z[0], d[0], d[1]), y = shift(z[2], z[3] - z[2], d[2], d[3]);
    host.pz = [x[0], x[1], y[0], y[1]];
    if (!Z.zoomed(host)) host.pz = null;
    schedule(host);
  }
  // a point on screen as a share of the plot's width (u, from the left) and height (v, from the bottom)
  function at(host, cx, cy) {
    var svg = plotSvg(host), b = host.pzBox;
    if (!svg || !b) return null;
    var r = svg.getBoundingClientRect(), k = r.width / svg.viewBox.baseVal.width, x = (cx - r.left) / k, y = (cy - r.top) / k;
    return { u: (x - b.l) / (b.r - b.l), v: (b.b - y) / (b.b - b.t), pw: (b.r - b.l) * k, ph: (b.b - b.t) * k,
             inside: x >= b.l && x <= b.r && y >= b.t && y <= b.b };
  }
  // window z zoomed in f times around the point (u0, v0), that point then moved to (u1, v1)
  function zoomed(z, d, f, u0, v0, u1, v1) {
    var out = [];
    [[0, u0, u1], [2, v0, v1]].forEach(function (a) {
      var i = a[0], full = d[i + 1] - d[i], w0 = z[i + 1] - z[i], p = z[i] + a[1] * w0, w = Math.min(full, Math.max(full / MAXZ, w0 / f));
      out[i] = p - a[2] * w; out[i + 1] = out[i] + w;
    });
    return out;
  }
  function listen(host) {
    host.addEventListener("wheel", function (e) {
      if (!host.pzD || !e.deltaY || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
      var p = at(host, e.clientX, e.clientY);
      if (!p || !p.inside) return;
      var now = Date.now(), going = now - lastWheel < 300;
      if (!e.ctrlKey && !going && now - lastScroll < 400) return;  // the page is scrolling: let it go on
      var dy = e.deltaY * (e.deltaMode === 1 ? 33 : e.deltaMode === 2 ? 600 : 1), f = Math.exp(-dy * (e.ctrlKey ? 0.01 : 0.0025));
      if (f < 1 && !Z.zoomed(host) && !going && !e.ctrlKey) return;  // fully zoomed out: the wheel scrolls the page
      e.preventDefault(); lastWheel = now;
      set(host, zoomed(cur(host), host.pzD, f, p.u, p.v, p.u, p.v));
    }, { passive: false });
    // mouse: drag to pan once zoomed in; a drag is not a click on a dot
    var drag = null;
    host.addEventListener("pointerdown", function (e) {
      if (e.pointerType !== "mouse" || e.button !== 0 || !Z.zoomed(host) || e.target.closest(".pz-reset")) return;
      var p = at(host, e.clientX, e.clientY);
      if (p && p.inside) drag = { x: e.clientX, y: e.clientY, z: cur(host), pw: p.pw, ph: p.ph, id: e.pointerId, moved: false };
    });
    host.addEventListener("pointermove", function (e) {
      if (!drag || e.pointerId !== drag.id) return;
      var dx = e.clientX - drag.x, dy = e.clientY - drag.y, z = drag.z;
      if (!drag.moved) {
        if (dx * dx + dy * dy < 16) return;
        drag.moved = true; host.classList.add("pz-drag");
        try { host.setPointerCapture(e.pointerId); } catch (_) {}
      }
      var sx = (z[1] - z[0]) * dx / drag.pw, sy = (z[3] - z[2]) * dy / drag.ph;
      set(host, [z[0] - sx, z[1] - sx, z[2] + sy, z[3] + sy]);
    });
    var end = function (e) {
      if (!drag || e.pointerId !== drag.id) return;
      if (drag.moved) { host.pzNoClick = Date.now(); host.classList.remove("pz-drag"); }
      drag = null;
    };
    host.addEventListener("pointerup", end); host.addEventListener("pointercancel", end);
    host.addEventListener("click", function (e) {
      if (host.pzNoClick && Date.now() - host.pzNoClick < 400 && !e.target.closest(".pz-reset")) { e.stopPropagation(); e.preventDefault(); }
      host.pzNoClick = 0;
    }, true);
    host.addEventListener("dblclick", function (e) {
      var p = at(host, e.clientX, e.clientY);
      if (Z.zoomed(host) && p && p.inside) { host.pz = null; schedule(host); }
    });
    // touch: two fingers zoom and pan; one finger is left to the page
    var pinch = null;
    var two = function (e) { return [].filter.call(e.touches, function (t) { return host.contains(t.target) || (host.pzKeep && host.pzKeep.contains(t.target)); }); };
    var mid = function (t) { return { x: (t[0].clientX + t[1].clientX) / 2, y: (t[0].clientY + t[1].clientY) / 2 }; };
    var dist = function (t) { return Math.max(10, Math.hypot(t[0].clientX - t[1].clientX, t[0].clientY - t[1].clientY)); };
    host.addEventListener("touchstart", function (e) {
      var t = two(e);
      if (t.length !== 2 || !host.pzD) { pinch = null; return; }
      var m = mid(t), p = at(host, m.x, m.y);
      if (!p) return;
      pinch = { z: cur(host), u: p.u, v: p.v, dist: dist(t) };
      if (!host.pzKeep) { host.pzKeep = document.createElement("div"); host.pzKeep.hidden = true; }
      host.pzHold = [];
      t.forEach(function (x) { var n = x.target; while (n && n.parentNode !== host) n = n.parentNode; if (n && host.pzHold.indexOf(n) < 0) host.pzHold.push(n); });
    }, { passive: true });
    host.addEventListener("touchmove", function (e) {
      if (!pinch || e.touches.length !== 2 || !e.cancelable) return;
      e.preventDefault();
      var t = e.touches, m = mid(t), p = at(host, m.x, m.y);
      if (p) set(host, zoomed(pinch.z, host.pzD, dist(t) / pinch.dist, pinch.u, pinch.v, p.u, p.v));
    }, { passive: false });
    var tend = function (e) {
      if (e.touches.length < 2) pinch = null;
      if (!e.touches.length && host.pzHold) { host.pzHold = null; host.pzKeep.remove(); host.pzKeep.textContent = ""; }
    };
    host.addEventListener("touchend", tend); host.addEventListener("touchcancel", tend);
    host.addEventListener("gesturestart", function (e) { e.preventDefault(); });  // Safari: a pinch on the chart does not zoom the page
  }
})();
</script>"""

HEAD = MOVE_JS + ZOOM_JS + f"""<title>{e(CAT['title'] + ' · ' + CAT['subtitle'])}</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="description" content="{e(CAT['tagline'])}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(CAT['title'])}">
<meta property="og:title" content="{e(OG_TITLE)}">
<meta property="og:description" content="{e('by ' + CAT['author']['name'])}">
<meta property="og:image" content="{e(SITE)}preview.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Scatter plot of papers per year against disease burden for 173 diseases, with ME/CFS and long COVID marked.">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Inter+Tight:wght@500;600;700&family=IBM+Plex+Mono:wght@400;500&display=swap">"""

STYLE = """<style>
/* Layout: one reading column. Header, topic chips, then one section per analysis:
   key finding, chart grid, then the data files in a collapsed block. Colours match the charts themselves. */
:root {
  /* Forest glass (v21): deep green with soft light from the top left; cards and charts are see-through.
     --ocean and --sunset keep their names but are now mint and peach. */
  --bg: #0e2a22; --surface: rgba(255, 255, 255, 0.045); --raise: rgba(255, 255, 255, 0.09); --line: rgba(255, 255, 255, 0.11);
  --ink: #e9efe9; --muted: #a7bdb2; --faint: #7e978b;
  --soft: #b3c6bc; --soft-2: #c2d1c9; --strong: #d8e3dc;  /* running text, first lines, bold in running text (v137) */
  --ocean: #9fd8b5; --sunset: #f2b880;
  --f-display: "Inter Tight", "Inter", system-ui, sans-serif;
  --f-body: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
  --f-mono: "IBM Plex Mono", ui-monospace, "SFMono-Regular", Menlo, monospace;
  color-scheme: dark;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; scroll-padding-top: 4.5rem; }
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
html { background: #0b231c; }
body { margin: 0; background: radial-gradient(120% 80% at 10% 0%, #1f4d3e 0%, #12342a 38%, #0e2a22 62%, #0b231c 100%) fixed; color: var(--ink); font: 400 17px/1.55 var(--f-body);
  -webkit-font-smoothing: antialiased; }
body::before { content: ""; position: fixed; inset: 0 0 auto; height: env(safe-area-inset-top, 0px);
  z-index: 10; background: var(--bg); }
a { color: var(--ocean); text-decoration: none; }
a:hover { text-decoration: underline; text-underline-offset: 3px; }
a:focus-visible, button:focus-visible, summary:focus-visible { outline: 2px solid var(--sunset); outline-offset: 3px; border-radius: 4px; }
.wrap { max-width: 1120px; margin: 0 auto; padding-left: max(16px, env(safe-area-inset-left, 0px));
  padding-right: max(16px, env(safe-area-inset-right, 0px)); }

.top { padding-block: 2.75rem 0; }
.top h1 { font: 700 min(4rem, 7.9vw)/1.1 var(--f-display); margin: 0; letter-spacing: -0.02em; }   /* the name stays on one line */
.top h1 span { color: var(--sunset); }
.subline { display: flex; align-items: center; flex-wrap: wrap; gap: 0.6rem 1.1rem; margin-top: 0.8rem; }
.top .tagline { color: var(--strong); font-size: 1.15rem; line-height: 1.4; margin: 0; }
/* The blog: a small mint outline button beside the subtitle (v45, v169). */
.blog-btn { flex: none; display: inline-flex; align-items: center; gap: 0.4rem; padding: 0.45rem 0.85rem 0.47rem;
  border-radius: 999px; color: var(--ocean); font: 600 0.9rem/1 var(--f-body); text-decoration: none; white-space: nowrap;
  box-shadow: inset 0 0 0 1.5px rgba(159, 216, 181, 0.7); transition: background 0.15s; }
.blog-btn:hover { background: rgba(159, 216, 181, 0.12); text-decoration: none; }
.blog-btn b { font-weight: inherit; }
.blog-btn .bb-s { display: none; }
/* Phones: "Blog →" so the button fits beside the subtitle */
@media (max-width: 560px) { .blog-btn .bb-l { display: none; } .blog-btn .bb-s { display: inline; } }
.blog-btn span { transition: transform 0.15s; }
.blog-btn:hover span { transform: translateX(3px); }
.top-row { display: flex; justify-content: space-between; align-items: baseline; gap: 1rem; }
.blog-link { font-size: 0.95rem; font-weight: 600; color: var(--ocean); text-decoration: none; }
.byline { margin: 0.9rem 0 0; font-size: 0.95rem; color: var(--muted); }
.byline a { color: var(--ocean); }
.byline .upd { display: block; margin-top: 0.15rem; color: var(--faint); font-size: 0.88rem; }
/* Contents: one slim bar under the header, sticky while scrolling and collapsed by default. It names the
   section in view; tapping it opens the list of sections over the page. */
.toc { position: sticky; top: env(safe-area-inset-top, 0px); z-index: 20; margin-top: 1.25rem;
  background: color-mix(in srgb, var(--bg) 94%, transparent); backdrop-filter: blur(8px);
  border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); }
.toc .wrap { position: relative; }
.toc-static { position: relative; top: auto; margin-top: 0.6rem; }
/* Topic pages: one reading column, one chart at a time (also on desktop), at the user's request. */
.topic .wrap { max-width: 52rem; }
.topic .charts, .topic .bvr-grid, .topic .nfb-grid, .topic .fnd-grid2, .topic .pme-panels { grid-template-columns: minmax(0, 1fr) !important; }
/* Portrait charts without a landscape copy: no taller than the screen on desktop. */
@media (min-width: 800px) { .topic .chart:not([data-wide]) .chart-img img { width: auto; max-width: 100%; max-height: 82vh; margin: 0 auto; } }
.topic .gme .dists, .topic .gme .eulers { display: flex !important; flex-direction: column; }
.overview .dl:not(.dl-png) { display: none; }
.overview [data-dl-keep] .dl:not(.dl-png) { display: block; }
.dl { position: relative; z-index: 5; float: right; margin: 0 0 0.3rem 0.6rem; }
/* above its title (whose box runs behind it), but under it while the title is pinned, so it scrolls away beneath */
.dl:has(+ .stk.stuck) { z-index: 3; }
.dl-btn { display: grid; place-items: center; width: 34px; height: 34px; padding: 0; color: var(--ocean); background: none;
  border: 1px solid var(--line); border-radius: 9px; cursor: pointer; }
.dl-btn:hover, .dl-btn[aria-expanded="true"] { border-color: var(--ocean); }
.dl .dl-btn svg { display: block; width: 18px !important; height: 18px !important; margin: 0 !important; }
.dl-btn.busy { animation: dl-pulse 0.9s ease-in-out infinite alternate; }
@keyframes dl-pulse { to { opacity: 0.35; } }
.dl-menu { position: absolute; right: 0; top: calc(100% + 6px); z-index: 30; display: grid; min-width: 11rem;
  background: #10302a; border: 1px solid var(--line); border-radius: 10px; padding: 4px; box-shadow: 0 10px 24px rgba(0,0,0,0.35); }
.dl-menu[hidden] { display: none; }
.dl-cover { position: fixed; inset: 0; z-index: 60; display: grid; place-items: center; background: rgba(8, 30, 24, 0.92);
  color: var(--ink); font: 500 1rem var(--f-body); }
.dl-hidden { display: none !important; }
/* Downloads: titles, labels and the lines under them larger than on the page (readable for older eyes) */
.dl-capturing .fnd-bars { --lab: 9.5rem !important; }
.dl-capturing .fnd-lab { font-size: 1.05rem !important; }
.dl-capturing .fnd-v { font-size: 1rem !important; }
.dl-capturing h3 { font-size: 1.65rem !important; line-height: 1.2 !important; }
.dl-capturing .bvr-sub, .dl-capturing .nfb-sub, .dl-capturing .py-sub, .dl-capturing .fnd-sub, .dl-capturing .pme-lede { font-size: 1.05rem !important; }
.dl-capturing .bvr-legend, .dl-capturing .nfb-legend, .dl-capturing .fnd-legend, .dl-capturing .plabel { font-size: 1rem !important; }
.topic .pme-poster.dl-sq .pme-panels { grid-template-columns: 1fr 1fr !important; gap: 18px; }
.dl-capturing { padding-left: 0 !important; padding-right: 0 !important; background: transparent !important; border-color: transparent !important; box-shadow: none !important;
  backdrop-filter: none !important; }
.dl-menu button { font: 500 0.92rem var(--f-body); color: var(--ink); background: none; border: 0; border-radius: 7px;
  padding: 0.5rem 0.7rem; text-align: left; cursor: pointer; }
.dl-menu button:hover { background: var(--raise); }
/* PNG charts (v73, user's request): the same icon, over the image's top right corner, level with the title drawn in it */
.chart { position: relative; }
.dl.dl-png { position: absolute; right: 6px; top: 4px; float: none; margin: 0; }
.dl.dl-png .dl-btn { width: 28px; height: 28px; border-radius: 8px; background: rgba(14, 42, 34, 0.55); }
.dl.dl-png .dl-btn svg { width: 16px !important; height: 16px !important; }
/* PNG charts with data-years: tap a year column in the plot for its amounts */
.hs-band { position: absolute; z-index: 3; pointer-events: none; background: rgba(255, 255, 255, 0.08);
  border-left: 1px solid rgba(255, 255, 255, 0.22); border-right: 1px solid rgba(255, 255, 255, 0.22); }
.hs-tip { position: absolute; z-index: 6; min-width: 11rem; max-width: 17rem; padding: 0.55rem 0.7rem;
  background: rgba(11, 35, 28, 0.96); border: 1px solid var(--line); border-radius: 10px;
  box-shadow: 0 6px 22px rgba(0, 0, 0, 0.35); font: 0.86rem/1.35 var(--f-body); color: var(--ink); }
.hs-tip b { display: block; font: 600 1rem/1.2 var(--f-display); margin-bottom: 0.25rem; }
.hs-tip .r { display: flex; gap: 0.6rem; justify-content: space-between; }
.hs-tip .r span:first-child { display: flex; align-items: center; gap: 0.4rem; }
.hs-tip .r i { width: 0.6rem; height: 0.6rem; border-radius: 3px; flex: none; }
.hs-tip .r span:last-child { font-variant-numeric: tabular-nums; white-space: nowrap; }
.hs-tip small { display: block; margin-top: 0.3rem; color: var(--muted); font-size: 0.78rem; }
.toc-btn { display: flex; align-items: center; gap: 0.6rem; width: 100%; min-height: 44px; padding: 0; border: 0; background: none;
  color: var(--muted); font: 400 0.95rem/1.3 var(--f-body); cursor: pointer; text-align: left; }
.toc-btn .lab { flex: none; color: var(--ink); }
.toc-btn .cur { flex: 1; min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.toc-btn .cur:not(:empty)::before { content: "· "; }
.toc-btn .chev { flex: none; width: 0.45rem; height: 0.45rem; margin: 0 0.3rem 0.2rem; border-right: 1.5px solid var(--muted);
  border-bottom: 1.5px solid var(--muted); transform: rotate(45deg); transition: transform 0.15s; }
.toc-btn[aria-expanded="true"] .chev { transform: rotate(225deg); margin-bottom: -0.1rem; }
.toc-drop { position: absolute; left: 0; right: 0; top: 100%; margin-top: 1px; padding: 0.2rem max(16px, env(safe-area-inset-left, 0px)) 0.5rem;
  background: #10302a; border-bottom: 1px solid var(--line); box-shadow: 0 12px 24px rgba(0, 0, 0, 0.35);
  max-height: calc(100vh - 60px); overflow-y: auto; }
.toc-list { list-style: none; margin: 0; padding: 0; }
.toc-list a { display: block; padding: 0.5rem 0; color: var(--ink); font: 400 0.95rem/1.35 var(--f-body); }
.toc-list li + li a { border-top: 1px solid var(--line); }
.toc-list a:hover { color: var(--ocean); text-decoration: none; }
.toc-list a[aria-current="true"] { color: var(--sunset); }
.toc-list .tsub { font: 400 0.82rem/1.2 var(--f-body); }
.overview { gap: 2.75rem; }
.ov-head { display: grid; grid-template-columns: minmax(0, 1fr) auto; align-items: baseline; gap: 1rem;
  border-top: 1px solid var(--line); padding-top: 1.5rem; }
section.ov:first-child .ov-head { border-top: 0; padding-top: 0; }
.ov-head h2 { font: 600 clamp(1.45rem, 3.6vw, 1.85rem)/1.2 var(--f-display); margin: 0; text-wrap: balance; }
.ov-head h2 a { color: var(--ink); }
.ov-head .open { flex: none; font-size: 0.95rem; white-space: nowrap; }
.tsub { font: 500 0.95rem/1.2 var(--f-body); color: var(--muted); white-space: nowrap; }
/* Overview shows charts only: hide the explanation lines inside the interactive fragments. */
.overview .bvr-sub, .overview .nfb-sub, .overview .hint, .overview .fnd-sub, .overview .fnd-note, .overview .py-sub, .overview .pme-lede { display: none !important; }
footer .stats { font-variant-numeric: tabular-nums; }
/* Long charts (taller than the screen): the chart's own title stays at the top while scrolling through it (user's
   request, v58; v61 keeps it exactly as it looks, just sticky). Interactive charts: their heading gets class stk.
   PNG charts: the title is drawn in the image, so a strip with the top of the same image (catalog "sticky_title":
   the share of the image height that holds the title) appears in its place once it is pinned. Only while pinned
   does a background, matching the card, cover what scrolls under it. --stick-top: under the overview's contents bar. */
.stk { position: sticky; top: calc(var(--stick-top, 0px) + 0.5rem); z-index: 4; }
/* the cover is the page's own glow (fixed to the screen, like the body's) plus the card's tint, so it matches exactly */
.stk::before { content: ""; position: absolute; z-index: -1; pointer-events: none; visibility: hidden;
  inset: -0.5rem var(--stk-r, -0.75rem) -0.45rem var(--stk-l, -0.75rem);
  background: linear-gradient(var(--surface), var(--surface)), radial-gradient(120% 80% at 10% 0%, #1f4d3e 0%, #12342a 38%, #0e2a22 62%, #0b231c 100%) fixed;
  -webkit-mask-image: linear-gradient(#000 calc(100% - 8px), transparent); mask-image: linear-gradient(#000 calc(100% - 8px), transparent); }
.stk.stuck::before { visibility: visible; }
.stk-img { position: sticky; top: var(--stick-top, 0px); z-index: 4; visibility: hidden; pointer-events: none;
  background: var(--img) center top / 100% auto no-repeat; }
.stk-img.stuck { visibility: visible; background: var(--img) center top / 100% auto no-repeat,
  linear-gradient(var(--surface), var(--surface)), radial-gradient(120% 80% at 10% 0%, #1f4d3e 0%, #12342a 38%, #0e2a22 62%, #0b231c 100%) fixed; }

.nav { position: sticky; top: env(safe-area-inset-top, 0px); z-index: 5; background: color-mix(in srgb, var(--bg) 92%, transparent);
  backdrop-filter: blur(8px); border-bottom: 1px solid var(--line); }
.nav .wrap { display: flex; gap: 0.5rem; overflow-x: auto; padding-block: 0.7rem; scrollbar-width: none; }
.nav .wrap::-webkit-scrollbar { display: none; }
.nav a { flex: none; font-size: 0.92rem; color: var(--ink); background: var(--surface); border: 1px solid var(--line);
  padding: 0.35rem 0.8rem; border-radius: 999px; white-space: nowrap; }
.nav a:hover { border-color: var(--ocean); text-decoration: none; }

main { display: grid; gap: 3.5rem; padding-block: 2.25rem 3rem; }
section { display: grid; gap: 1.25rem; min-width: 0; }
.sec-head { display: grid; gap: 0.35rem; border-top: 1px solid var(--line); padding-top: 1.5rem; }
.sec-head h1, .sec-head h2 { font: 600 clamp(1.45rem, 3.6vw, 1.85rem)/1.2 var(--f-display); margin: 0; text-wrap: balance; }
.sec-links { display: flex; flex-wrap: wrap; gap: 0.2rem 0.9rem; font: 400 0.85rem/1.5 var(--f-mono); color: var(--faint); }
section:first-child .sec-head { border-top: 0; padding-top: 0; }
.sec-head { position: relative; }
.sec-head .open { justify-self: start; font-size: 0.92rem; padding: 0.3rem 0.8rem; border: 1px solid var(--line);
  border-radius: 999px; background: var(--surface); margin-top: 0.3rem; }
.sec-head .open:hover { border-color: var(--ocean); text-decoration: none; }
.back { font-size: 0.95rem; color: var(--muted); }
.top-sm { padding-block: 1.4rem 0.6rem; }
.top-sm .site { font: 600 1.35rem/1.2 var(--f-display); color: var(--ink); margin: 0.3rem 0 0; }
.top-sm .site a { color: inherit; } .top-sm .site a:hover { text-decoration: none; }
.top-sm .site span { color: var(--sunset); }
.nav a[aria-current="page"] { border-color: var(--sunset); color: var(--ink); background: var(--raise); }
.bvr-more { font-size: 0.95rem; color: var(--muted); margin: 0; }
.subsec { display: grid; gap: 1.25rem; min-width: 0; margin-top: 1rem; }
.subsec .sec-head h3 { font: 600 clamp(1.25rem, 3.2vw, 1.5rem)/1.2 var(--f-display); margin: 0; text-wrap: balance; }
/* Page text (v137, user's request): soft grey-green instead of near-white, short paragraphs, the method folded away.
   .qa: a list of questions that open (the method, the caveats inside the fragments). */
.finding { max-width: 66ch; display: grid; gap: 0.7rem; font-size: 1rem; line-height: 1.6; color: var(--soft); }
.finding p { margin: 0; }
.finding .lead { font-size: 1.06rem; line-height: 1.5; color: var(--soft-2); }
.finding strong, .qa b { font-weight: 600; color: var(--strong); }
/* A short text between two panels that introduces the next one (v140, user's request): on the page, never in a panel */
.bridge { margin-top: 1.5rem; }
.qa { max-width: 72ch; min-width: 0; font-size: 0.95rem; line-height: 1.55; color: var(--soft); }
.finding + .qa { margin-top: -0.5rem; }
.qa h3 { font: 600 1.1rem/1.3 var(--f-display); color: var(--soft-2); margin: 0 0 0.5rem; }
.qa details { border-top: 1px solid var(--line); }
.qa details:last-child { border-bottom: 1px solid var(--line); }
.qa summary { cursor: pointer; min-height: 44px; padding: 0.45rem 0; display: flex; align-items: center; gap: 0.65rem; color: var(--ocean);
  font-weight: 500; list-style: none; }
.qa summary::-webkit-details-marker { display: none; }
.qa summary::before { content: ""; flex: none; margin-left: 3px; width: 0.42rem; height: 0.42rem; border-right: 2px solid currentColor;
  border-bottom: 2px solid currentColor; transform: rotate(-45deg); transition: transform 0.15s; }
.qa details[open] > summary::before { transform: rotate(45deg); }
.qa p { margin: 0 0 0.65rem; }
.qa ul { margin: 0 0 0.8rem; padding-left: 1.1rem; }
.qa li { margin-bottom: 0.4rem; }
.qa li::marker { color: var(--ocean); }
.qa .full { font-size: 0.88rem; color: var(--muted); overflow-wrap: anywhere; }
.qa .full a + a { margin-left: 0.8rem; }
.anote { margin: 0; max-width: 68ch; padding: 0.85rem 1.1rem 0.9rem; border-left: 3px solid var(--ocean); background: var(--surface);
  border-radius: 0 10px 10px 0; display: grid; gap: 0.6rem; }
.anote-h { font: 600 0.8rem/1.2 var(--f-body); letter-spacing: 0.06em; text-transform: uppercase; color: var(--ocean); }
.anote p { margin: 0; font-size: 1rem; line-height: 1.55; color: var(--muted); }
.anote-b { display: none; border: 0; background: none; padding: 0.4rem 0; margin: -0.4rem 0; font: 500 1rem/1.55 var(--f-body); color: var(--ocean);
  cursor: pointer; text-decoration: underline; text-underline-offset: 3px; }
.anote.cut [data-open] { display: inline; }
.anote.fold:not(.cut) [data-close] { display: block; margin-top: 0; justify-self: start; text-align: left; }
.anote.cut .anote-x { display: none; }
.anote-x:focus { outline: none; }

.charts { display: grid; gap: 1.25rem; grid-template-columns: repeat(auto-fill, minmax(min(100%, 420px), 1fr)); align-items: start; }
.chart { margin: 0; background: var(--surface); border: 1px solid var(--line); border-radius: 12px; overflow: hidden; overflow: clip;
  display: flex; flex-direction: column; min-width: 0; }
.chart-img { display: block; width: 100%; padding: 0; border: 0; background: transparent; cursor: zoom-in; }
.chart-img img { display: block; width: 100%; height: auto; max-width: 100%; }
.chart figcaption { padding: 0.9rem 1rem 1rem; display: grid; gap: 0.35rem; border-top: 1px solid var(--line); flex: 1; align-content: start; }
.chart h3 { margin: 0; font: 600 1.05rem/1.3 var(--f-body); }
.chart p { margin: 0; color: var(--muted); font-size: 0.95rem; }
.links { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.3rem 0.9rem; margin-top: 0.35rem; font-size: 0.92rem; }

.datalist { list-style: none; margin: 0; padding: 0; border: 1px solid var(--line); border-radius: 12px; overflow: hidden; }
.data { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 0.5rem 1.25rem; align-items: start;
  padding: 0.9rem 1rem; background: var(--surface); }
.data + .data { border-top: 1px solid var(--line); }
.data-main { min-width: 0; display: grid; gap: 0.2rem; }
.data-name { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.2rem 0.6rem; }
.fname { font: 500 0.95rem/1.4 var(--f-mono); color: var(--sunset); overflow-wrap: anywhere; }
a.fname:hover { color: var(--sunset); }
.folder { font: 400 0.78rem/1.4 var(--f-mono); color: var(--faint); }
.data p { margin: 0; color: var(--soft); font-size: 0.95rem; }
.meta { font-size: 0.85rem; color: var(--muted); font-variant-numeric: tabular-nums; }
.meta a { color: var(--muted); text-decoration: underline; text-decoration-color: var(--line); text-underline-offset: 3px; }
.actions { display: flex; flex-wrap: wrap; gap: 0.4rem; justify-content: flex-end; max-width: 22rem; }
.actions a { font-size: 0.88rem; padding: 0.3rem 0.7rem; border: 1px solid var(--line); border-radius: 8px; background: var(--raise); white-space: nowrap; }
.actions a:hover { border-color: var(--ocean); text-decoration: none; }
@media (max-width: 640px) {
  .data { grid-template-columns: 1fr; }
  .actions { justify-content: flex-start; max-width: none; }
}

.datablock { border: 1px solid var(--line); border-radius: 12px; background: var(--surface); }
.datablock > summary { cursor: pointer; padding: 0.8rem 1rem; font-weight: 500; list-style: none;
  display: flex; align-items: center; gap: 0.6rem; }
.datablock > summary::-webkit-details-marker { display: none; }
.datablock > summary::before { content: ""; width: 0.5rem; height: 0.5rem; border-right: 2px solid var(--muted);
  border-bottom: 2px solid var(--muted); transform: rotate(-45deg); transition: transform 0.15s; flex: none; }
.datablock[open] > summary::before { transform: rotate(45deg); }
.datablock .count { font: 500 0.8rem var(--f-mono); color: var(--bg); background: var(--muted); border-radius: 999px; padding: 0.05rem 0.5rem; }
.datablock .datalist { border: 0; border-top: 1px solid var(--line); border-radius: 0 0 12px 12px; }
.toggle { display: flex; gap: 0; margin: 0.75rem 1rem 0; align-self: flex-start; border: 1px solid var(--line);
  border-radius: 999px; padding: 3px; background: var(--bg); }
.toggle button { font: 500 0.92rem var(--f-body); color: var(--muted); background: transparent; border: 0;
  border-radius: 999px; padding: 0.35rem 0.9rem; cursor: pointer; }
.toggle button[aria-pressed="true"] { background: var(--raise); color: var(--ink); box-shadow: inset 0 0 0 1px var(--line); }
.chart[data-views] { background: var(--surface); }
.switches { display: flex; flex-wrap: wrap; gap: 0.5rem; margin: 0.75rem 1rem 0; align-items: center; }
.switches .toggle { margin: 0; }
@media (max-width: 560px) {  /* compact switches on phones, so short ones share a row (v72, user's request) */
  .switches { gap: 0.4rem; margin-top: 0.6rem; }
  .switches .toggle { padding: 2px; }
  .switches .toggle button { font-size: 0.86rem; padding: 0.28rem 0.68rem; }
  .switches .pill { font-size: 0.86rem; padding: 0.3rem 0.7rem; }
}
.pill { display: inline-flex; align-items: center; gap: 0.45rem; font: 500 0.92rem var(--f-body); color: var(--muted);
  background: transparent; border: 1px solid var(--line); border-radius: 999px; padding: 0.4rem 0.85rem; cursor: pointer; }
.pill i { width: 0.7rem; height: 0.7rem; border-radius: 2px; border: 1.5px solid var(--sunset); }
.pill[aria-pressed="true"] { color: var(--ink); border-color: var(--sunset); background: rgba(242, 184, 128, 0.14); }
.pill[aria-pressed="true"] i { background: var(--sunset); }
dialog.lb .lb-solid { margin-left: auto; font-size: 0.92rem; white-space: nowrap; }
.chart[data-views] figcaption { background: transparent; }
.older { border: 1px dashed var(--line); border-radius: 12px; padding: 0.8rem 1rem; }
.older summary { cursor: pointer; color: var(--muted); font-size: 0.95rem; }
.older[open] summary { margin-bottom: 1rem; }
.older > * + * { margin-top: 1rem; }
.charts.old .chart { opacity: 0.85; }

footer { border-top: 1px solid var(--line); padding-block: 1.5rem 2.5rem; color: var(--muted); font-size: 0.92rem;
  display: flex; flex-wrap: wrap; gap: 0.6rem 1.5rem; justify-content: space-between; }
footer code { font: 400 0.85rem var(--f-mono); color: var(--ink); background: var(--surface); padding: 0.1rem 0.35rem; border-radius: 4px; }
footer .ver { color: var(--faint); font: 400 0.78rem var(--f-mono); }
footer .licence { flex-basis: 100%; max-width: 44rem; line-height: 1.55; scroll-margin-top: 4rem; }
footer .licence summary { cursor: pointer; }
footer .licence p { margin-top: 0.6rem; }
/* credit row under every interactive chart, as in the downloads */
.credit-row { margin-top: 0.5rem; padding-top: 0.4rem; border-top: 1px solid rgba(255, 255, 255, 0.12);
  display: flex; flex-wrap: wrap; align-items: baseline; gap: 0 0.4rem; font: 500 0.8rem/1.4 var(--f-body); color: var(--muted); }
.credit-row .who { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0 0.3rem; }
.credit-row b { font-weight: 600; color: var(--ink); }
.credit-row i { font-style: normal; }
.credit-row .pub { color: var(--ocean); }
.credit-row .lic { margin-left: auto; color: var(--muted); font-weight: 400; font-size: 0.94em; }
/* footer on each chart panel (added by the page script): source line, then the credit row; one line each on a phone */
.pfoot { margin-top: 0.6rem; container-type: inline-size; }
.pfoot-src { font: 400 0.78rem/1.35 var(--f-body); color: var(--faint); }
.pfoot-src a { color: inherit; text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 2px; }
.pfoot .credit-row { margin-top: 0.3rem; }
/* narrow panels (phones): slightly smaller text, so the credit stays on one line */
@container (max-width: 335px) { .pfoot-src { font-size: 0.75rem; } .pfoot .credit-row { font-size: 0.76rem; } }
@container (max-width: 312px) { .pfoot-src { font-size: 0.72rem; } .pfoot .credit-row { font-size: 0.72rem; } }
.credit-row .lic:hover { color: var(--ink); }
/* scatter plot zoom (plotZoom in the head script) */
.pz-zoomed { cursor: grab; -webkit-user-select: none; user-select: none; }
.pz-drag, .pz-drag * { cursor: grabbing !important; }
.pz-reset { position: absolute; z-index: 4; font: 500 0.8rem var(--f-body); color: var(--ink); background: rgba(14, 42, 34, 0.88);
  border: 1px solid var(--line); border-radius: 999px; padding: 0.22rem 0.7rem; cursor: pointer; }
.pz-reset:hover { background: #1a3f33; }
.pz-reset:focus-visible { outline: 2px solid var(--sunset); outline-offset: 2px; }

dialog.lb { border: 0; padding: 0; background: transparent; max-width: min(96vw, 1400px); max-height: 94vh; }
dialog.lb::backdrop { background: rgba(8, 30, 24, 0.97); }
dialog.lb img { background: var(--bg); display: block; max-width: 100%; max-height: 88vh; width: auto; height: auto; border-radius: 8px; }
dialog.lb .lb-bar { display: flex; justify-content: space-between; gap: 1rem; align-items: center; padding: 0.5rem 0.1rem; color: var(--ink); }
dialog.lb button { font: 500 0.95rem var(--f-body); color: var(--ink); background: var(--raise); border: 1px solid var(--line);
  border-radius: 8px; padding: 0.35rem 0.8rem; cursor: pointer; }
</style>"""

SCRIPT = """<script>
// Charts: switches pick one of the chart's images (key = chosen option of each switch, e.g. "1,0"). Charts with
// data-wide also have landscape copies, shown on desktop; links and the full-size view follow the shape on screen.
// "CC BY 4.0" under a chart opens the licence note in the footer
(function () {
  function open() { var l = document.getElementById("licence"); if (l) l.open = true; }
  document.addEventListener("click", function (ev) { if (ev.target.closest && ev.target.closest('a[href="#licence"]')) open(); });
  if (location.hash === "#licence") open();
})();
var WIDE = window.matchMedia ? window.matchMedia("(min-width: 800px)") : { matches: false };
document.querySelectorAll(".chart[data-views], .chart[data-wide]").forEach(function (fig) {
  var d = fig.dataset, sp = function (k) { return d[k] ? d[k].split("|") : []; };
  var keys = d.keys ? d.keys.split("|") : ["0"], srcs = d.views ? sp("views") : [fig.querySelector(".chart-img img").getAttribute("src")],
      paths = sp("paths"), raws = sp("raws"), solids = sp("solids"), wides = sp("wide"), wraws = sp("wraws"), wsolids = sp("wsolids");
  var img = fig.querySelector(".chart-img img"), source = fig.querySelector("picture source"), open = fig.querySelector(".chart-img");
  var path = fig.querySelector(".path"), full = fig.querySelector("a.full"), solid = fig.querySelector("a.solid");
  if (!raws.length && full) raws = [full.href];
  if (!solids.length && solid) solids = [solid.href];
  var st = keys[0].split(",").map(Number), btns = fig.querySelectorAll("[data-sw]");
  (WIDE.matches && wides.length ? wides : srcs).slice(1).forEach(function (u) { new Image().src = u; });
  function show() {
    var i = keys.indexOf(st.join(","));
    if (i < 0) return;
    var w = WIDE.matches && wides.length;
    img.src = srcs[i]; if (source) source.srcset = wides[i];
    open.dataset.full = w ? wides[i] : srcs[i];
    fig.dataset.vi = i;   // the view on screen, for the download menu
    var so = w && wsolids.length ? wsolids[i] : solids[i];
    if (so) open.dataset.solid = so;
    if (path && paths[i]) path.textContent = paths[i];
    if (full && raws[i]) full.href = w && wraws.length ? wraws[i] : raws[i];
    if (solid && so) solid.href = so;
    btns.forEach(function (b) {
      var k = +b.dataset.sw, on = b.hasAttribute("data-v") ? st[k] === +b.dataset.v : st[k] === 1;
      b.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }
  btns.forEach(function (b) {
    b.addEventListener("click", function () {
      var k = +b.dataset.sw;
      st[k] = b.hasAttribute("data-v") ? +b.dataset.v : 1 - st[k];
      show();
    });
  });
  if (WIDE.addEventListener) WIDE.addEventListener("change", show);
  show();
});
(function () {
  // Contents bar: collapsed list of sections; names the section in view.
  var bar = document.getElementById("toc");
  if (!bar) return;
  var btn = bar.querySelector(".toc-btn"), drop = bar.querySelector(".toc-drop"), cur = bar.querySelector(".cur");
  var links = drop.querySelectorAll("[data-toc]");
  function setOpen(o) { drop.hidden = !o; btn.setAttribute("aria-expanded", o ? "true" : "false"); }
  btn.addEventListener("click", function () { setOpen(drop.hidden); });
  drop.addEventListener("click", function (ev) { if (ev.target.closest("a")) setOpen(false); });
  // Jump to a section and keep it under the bar while charts and images above it load and change height
  // (they used to push it down, so the jump landed short). Stops as soon as the reader scrolls.
  function go(id) {
    var el = document.getElementById(id);
    if (!el) return false;
    var done = false, ro = null;
    function align() {
      if (done) return;
      var off = (bar.classList.contains("toc-static") ? 0 : bar.getBoundingClientRect().height) + 12;
      window.scrollTo({ top: el.getBoundingClientRect().top + window.scrollY - off, behavior: "auto" });
    }
    function stop() { done = true; if (ro) ro.disconnect(); ["wheel", "touchstart", "keydown"].forEach(function (t) { window.removeEventListener(t, stop); }); }
    align();
    if (window.ResizeObserver) { ro = new ResizeObserver(align); ro.observe(document.body); }
    ["wheel", "touchstart", "keydown"].forEach(function (t) { window.addEventListener(t, stop, { passive: true }); });
    [200, 600, 1200].forEach(function (ms) { setTimeout(align, ms); });
    setTimeout(stop, 2500);
    try { history.replaceState(null, "", "#" + id); } catch (e) {}
    return true;
  }
  drop.addEventListener("click", function (ev) {
    var a = ev.target.closest("a");
    var h = a && a.getAttribute("href") || "";
    if (h.charAt(0) === "#" && go(h.slice(1))) ev.preventDefault();
  });
  // links into the global burden model (#gme-...) are handled by its own script, which opens the step and clears its sticky header
  if (location.hash.length > 1 && !/^#gme-/.test(location.hash)) window.addEventListener("load", function () { go(decodeURIComponent(location.hash.slice(1))); });
  document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") setOpen(false); });
  document.addEventListener("click", function (ev) { if (!bar.contains(ev.target)) setOpen(false); });
  var secs = [].slice.call(document.querySelectorAll("main.overview > section"));
  if (!secs.length) return;  // topic page: the bar already names the page
  function spy() {
    var y = bar.getBoundingClientRect().bottom + 48, id = "";
    secs.forEach(function (sec) { if (sec.getBoundingClientRect().top <= y) id = sec.id; });
    if (secs.length && id && window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2) id = secs[secs.length - 1].id;
    var t = "";
    links.forEach(function (a) {
      var hit = a.dataset.toc === id;
      a.setAttribute("aria-current", hit ? "true" : "false");
      if (hit) t = a.firstChild.textContent.trim();
    });
    cur.textContent = t;
  }
  // phones: the bar shows only once the header has scrolled away (CSS at 560px; elsewhere the class does nothing)
  var hero = document.querySelector(".hero"), phone = window.matchMedia("(max-width: 560px)");
  function reveal() {
    var on = !hero || hero.getBoundingClientRect().bottom <= 0;
    if (!on && phone.matches && !drop.hidden) setOpen(false);
    bar.classList.toggle("show", on);
  }
  var raf = 0;
  window.addEventListener("scroll", function () { if (!raf) raf = requestAnimationFrame(function () { raf = 0; reveal(); spy(); }); }, { passive: true });
  reveal(); spy();
})();
// ---------- Download: one button per chart (elements with data-dl), with a small menu of formats.
// The chart is rendered by the browser itself (html-to-image, loaded on first use), then placed on the page's
// green glow with a footer. Charts with data-dl-custom call their own exporter in window.DL_CUSTOM instead.
// The page's web fonts (latin subset) as @font-face rules with the font files inlined, so saved images
// render in Inter instead of the device's fallback font. Loaded once, on the first download.
window.dlFonts = function () {
  if (window.dlFonts.p) return window.dlFonts.p;
  var link = document.querySelector('link[href*="fonts.googleapis.com/css2"]');
  var asData = function (u) {
    return fetch(u).then(function (r) { return r.blob(); }).then(function (b) {
      return new Promise(function (ok) { var fr = new FileReader(); fr.onload = function () { ok(fr.result); }; fr.readAsDataURL(b); });
    });
  };
  window.dlFonts.p = !link ? Promise.resolve("") : fetch(link.href).then(function (r) { return r.text(); }).then(function (css) {
    var blocks = css.split("/* ").filter(function (b) { return b.indexOf("latin */") === 0; }).map(function (b) { return b.slice(9); });
    var urls = {}; blocks.forEach(function (b) { (b.match(/url\\((https:[^)]+)\\)/g) || []).forEach(function (m) { urls[m.slice(4, -1)] = 1; }); });
    return Promise.all(Object.keys(urls).map(function (u) { return asData(u).then(function (d) { urls[u] = d; }); })).then(function () {
      return blocks.join(" ").replace(/url\\((https:[^)]+)\\)/g, function (m, u) { return "url(" + urls[u] + ")"; });
    });
  }).catch(function () { return ""; });
  return window.dlFonts.p;
};
// Shared by the scatter plots' own exporters, so nothing runs off the right edge of a phone-width image.
// dlWrap: text cut into lines no wider than w (the canvas font is already set).
window.dlWrap = function (x, text, w) {
  var out = [], cur = "";
  text.split(" ").forEach(function (wd) { var t = cur ? cur + " " + wd : wd; if (cur && x.measureText(t).width > w) { out.push(cur); cur = wd; } else cur = t; });
  out.push(cur); return out;
};
// dlTitle: the title a little smaller if that keeps it on one line (at least 20px), else at full size on more lines.
window.dlTitle = function (x, text, w, size, font) {
  var fits = function (f) { x.font = "700 " + f + "px " + font; return x.measureText(text).width <= w; }, f = size;
  while (f > 20 && !fits(f)) f--;
  if (!fits(f)) f = size;
  x.font = "700 " + f + "px " + font;
  return { size: f, lines: dlWrap(x, text, w), lh: Math.round(f * 1.2) };
};
// dlFoot: the source line (wrapped), a rule and the credit; "CC BY 4.0" takes its own line if the row is too wide.
// h = the footer's height; draw(x, left, right, bottom).
window.dlFoot = function (src, w, font) {
  var m = document.createElement("canvas").getContext("2d"), parts = [["600", "#e9efe9", "Siebe Rozendal"], ["500", "#9fd8b5", "  ·  How To Solve A Disease?"], ["400", "#a7bdb2", "  ·  CC BY 4.0"]];
  var size = function (f) { return parts.map(function (p) { m.font = p[0] + " " + f + "px " + font; return m.measureText(p[2]).width; }); };
  m.font = "400 12.5px " + font;
  var lines = dlWrap(m, src, w), cf = 15, cw = size(cf);
  while (cw[0] + cw[1] > w && cf > 10) cw = size(--cf);
  var ex = cw[0] + cw[1] + cw[2] > w ? 21 : 0;
  return { h: 72 + ex + (lines.length - 1) * 16, draw: function (x, l, r, b) {
    x.font = "400 12.5px " + font; x.fillStyle = "#7e978b";
    lines.forEach(function (t, i) { x.fillText(t, l, b - 50 - ex - (lines.length - 1 - i) * 16); });
    x.strokeStyle = "rgba(255,255,255,0.12)"; x.lineWidth = 1; x.beginPath(); x.moveTo(l, b - 40 - ex); x.lineTo(r, b - 40 - ex); x.stroke();
    var cx = l;
    parts.forEach(function (p, i) { var own = i === 2 && ex; x.font = p[0] + " " + cf + "px " + font; x.fillStyle = p[1];
      x.fillText(own ? "CC BY 4.0" : p[2], own ? l : cx, b - 15 - (own ? 0 : ex)); cx += cw[i]; });
  } };
};
// Extra height a chart should add while the square download lays it out (0 otherwise); charts call this.
window.dlExtra = function (el) { var c = el && el.closest(".dl-sq"); return c ? (parseFloat(getComputedStyle(c).getPropertyValue("--dl-extra")) || 0) : 0; };
// A source line as HTML: the ME/CFS burden model's citation links to its page. Fragments that change a footer's
// source call this too.
window.MODEL_CITE = __MODEL_CITE__;
window.srcHTML = function (t) {
  var esc = function (x) { return x.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }, i = t.indexOf(MODEL_CITE);
  if (i < 0) return esc(t);
  return esc(t.slice(0, i)) + '<a class="cite" href=' + JSON.stringify(__MODEL_HREF__) + (__MODEL_EXT__ ? ' target="_blank" rel="noopener"' : "") + ">" +
    esc(MODEL_CITE) + "</a>" + esc(t.slice(i + MODEL_CITE.length));
};
// Footer on every chart panel, as in the downloads, so a screenshot of one panel still carries the source and
// credit: "Data: <source> · <version>", then the credit row. Panels are [data-dl] elements plus [data-foot] (no
// download); data-foot-source gives a shorter source for the page. Panels that write their own credit row keep it.
(function () {
  document.querySelectorAll("[data-dl], [data-foot]").forEach(function (root) {
    if (root.querySelector(".credit-row")) return;
    var d = root.dataset, src = d.footSource || d.dlSource, f = document.createElement("div");
    f.className = "pfoot";
    if (src) { var s = document.createElement("div"); s.className = "pfoot-src"; s.innerHTML = srcHTML("Data: " + src + (d.dlVer ? " · " + d.dlVer : "")); f.appendChild(s); }
    f.insertAdjacentHTML("beforeend", __CREDIT_JS__);
    root.appendChild(f);
  });
})();
(function () {
  var roots = document.querySelectorAll("[data-dl]");
  if (!roots.length) return;
  var LIB = "https://cdnjs.cloudflare.com/ajax/libs/html-to-image/1.11.11/html-to-image.min.js", lib = null;
  var FONT = 'Inter, "Helvetica Neue", Arial, sans-serif';
  function load() {
    if (!lib) lib = new Promise(function (ok, no) { var sc = document.createElement("script"); sc.src = LIB; sc.onload = function () { ok(window.htmlToImage); }; sc.onerror = no; document.head.appendChild(sc); });
    return lib;
  }
  function glow(x, w, h) {  // CSS radial-gradient(120% 80% at 10% 0%, ...) of the page
    x.fillStyle = "#0b231c"; x.fillRect(0, 0, w, h); x.save(); x.translate(0.1 * w, 0); x.scale(1.2 * w, 0.8 * h);
    var g = x.createRadialGradient(0, 0, 0, 0, 0, 1);
    [[0, "#1f4d3e"], [0.38, "#12342a"], [0.62, "#0e2a22"], [1, "#0b231c"]].forEach(function (s) { g.addColorStop(s[0], s[1]); });
    x.fillStyle = g; x.fillRect(-1, -1, 2, 2); x.restore();
  }
  function txt(sel) { var n = sel && document.querySelector(sel); return n ? n.textContent.trim() : ""; }
  function save(cv, name) {
    cv.toBlob(function (b) {
      var a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = name + ".png";
      document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
    }, "image/png");
  }
  function generic(root, fmt) {
    var d = root.dataset, skip = ".dl,.pfoot,.credit-row,.pz-reset" + (d.dlSkip ? "," + d.dlSkip : "");
    var title = d.dlTitle || txt(d.dlTitleFrom), sub = txt(d.dlSubFrom);
    var opt = { pixelRatio: 3, backgroundColor: "transparent", cacheBust: false,
      filter: function (n) { return !(n.nodeType === 1 && n.matches && n.matches(skip)); } };
    var wait = function (ms) { return new Promise(function (r) { setTimeout(r, ms); }); };
    var PAD = 24;
    function headOf(width) {  // the header above the chart, fitted to its width
      var m = document.createElement("canvas").getContext("2d"), t = title ? dlTitle(m, title, width, 27, FONT) : null;
      m.font = "400 15px " + FONT; var s = sub ? dlWrap(m, sub, width) : [];
      return { t: t, s: s, h: (t ? t.size + 9 + (t.lines.length - 1) * t.lh : 0) + (s.length ? 22 + (s.length - 1) * 20 : 0) + (t || s.length ? 8 : 0) };
    }
    function srcWrap(width) {  // the footer's source line, wrapped to the chart's width
      var src = d.dlSource ? "Data: " + d.dlSource + (d.dlVer ? " · " + d.dlVer : "") : "", out = [];
      if (!src) return out;
      var m = document.createElement("canvas").getContext("2d"); m.font = "400 12.5px " + FONT; var cur = "";
      src.split(" ").forEach(function (wd) { var t = cur ? cur + " " + wd : wd; if (m.measureText(t).width > width && cur) { out.push(cur); cur = wd; } else cur = t; });
      out.push(cur); return out;
    }
    var cover = document.createElement("div"); cover.className = "dl-cover"; cover.textContent = "Preparing image…";
    return load().then(function (h2i) {
      // Square: lay the chart out at a fixed width first (the charts redraw on resize), so it fills the square
      // whatever the screen size. The card's own background and border would frame the chart: make them
      // transparent while capturing. A cover hides the brief change.
      var go = function () {
        var css = root.getAttribute("style") || "";
        document.body.appendChild(cover);
        root.classList.add("dl-capturing");
        // left-out parts are hidden on the page too, so the image is sized without them
        var gone = Array.prototype.slice.call(root.querySelectorAll(skip));
        gone.forEach(function (n) { n.classList.add("dl-hidden"); });
        // "As on screen": a list that scrolls inside its panel keeps the panel's height and shows the rows in view
        // (the image renders a copy at scroll 0, so the rows are moved up and cut under the pinned header)
        var kept = [];
        if (fmt !== "square") Array.prototype.slice.call(root.querySelectorAll("*")).forEach(function (el) {
          var oy = getComputedStyle(el).overflowY; if ((oy !== "auto" && oy !== "scroll") || el.scrollHeight <= el.clientHeight + 1) return;
          var s = el.scrollTop, kids = Array.prototype.slice.call(el.children), hh = 0;
          kept.push([el, el.getAttribute("style"), s]); el.style.overflow = "hidden";
          kids.forEach(function (k) { if (getComputedStyle(k).position === "sticky") hh = Math.max(hh, k.offsetHeight); });
          if (s > 0) kids.forEach(function (k) { if (getComputedStyle(k).position === "sticky") return;
            kept.push([k, k.getAttribute("style")]);
            k.style.transform = "translateY(" + -s + "px)"; k.style.clipPath = "inset(" + (s + hh) + "px 0 0 0)"; });
        });
        var un = function (v) { root.classList.remove("dl-capturing", "dl-sq"); root.setAttribute("style", css); cover.remove();
          gone.forEach(function (n) { n.classList.remove("dl-hidden"); });
          kept.forEach(function (p) { if (p[1] == null) p[0].removeAttribute("style"); else p[0].setAttribute("style", p[1]); });
          window.dispatchEvent(new Event("resize"));
          // the lists redraw on resize: put each back where the reader had scrolled it
          var back = function () { kept.forEach(function (p) { if (p[2]) p[0].scrollTop = p[2]; }); };
          back(); setTimeout(back, 300); return v; };
        var ready = wait(60);
        if (fmt === "square") {  // data-dl-square-width: another layout width; class dl-sq lets CSS change the layout
          var swn = +(d.dlSquareWidth || 560), sw = swn + "px"; root.classList.add("dl-sq");
          root.style.width = sw; root.style.maxWidth = "none"; root.style.minWidth = sw; root.style.boxSizing = "content-box";
          window.dispatchEvent(new Event("resize"));
          // second pass: charts that read --dl-extra grow by the height left over in the square
          ready = wait(450).then(function () {
            var side = root.offsetWidth + 2 * PAD, spare = side - PAD - headOf(root.offsetWidth).h - (52 + srcWrap(root.offsetWidth).length * 16) - root.offsetHeight - PAD / 2;
            if (spare > 24) { root.style.setProperty("--dl-extra", Math.round(spare) + "px"); window.dispatchEvent(new Event("resize")); return wait(450); }
          });
        }
        return ready.then(function () { return h2i.toCanvas(root, opt); }).then(un, function (e) { un(); throw e; });
      };
      return window.dlFonts().then(function (css) { if (css) opt.fontEmbedCSS = css; else opt.skipFonts = true; return go(); });
    }).then(function (shot) {
      var cw = shot.width / 3, chh = shot.height / 3, pad = PAD, hd = headOf(cw), head = hd.h, srcLines = srcWrap(cw);
      // credit row: "CC BY 4.0" moves to a line of its own when the row is wider than the chart (phones, "As on screen")
      var mc = document.createElement("canvas").getContext("2d"), cf = 15, cr = function (f) {
        mc.font = "600 " + f + "px " + FONT; var a = mc.measureText("Siebe Rozendal").width;
        mc.font = "500 " + f + "px " + FONT; var b = mc.measureText("  ·  How To Solve A Disease?").width;
        mc.font = "400 " + f + "px " + FONT; return [a, b, mc.measureText("  ·  CC BY 4.0").width]; };
      var cws = cr(cf); while (cws[0] + cws[1] > cw && cf > 10) cws = cr(--cf);
      var two = cws[0] + cws[1] + cws[2] > cw, ex = two ? 21 : 0, foot = 52 + ex + srcLines.length * 16;
      var w = cw + 2 * pad, h = pad + head + chh + foot, ox = pad, oy = pad + head, S = 3;
      if (fmt === "square") { var side = Math.max(w, h); ox += (side - w) / 2; oy += (side - h) / 2; w = h = side; S = 1600 / side; }
      var cv = document.createElement("canvas"), x = cv.getContext("2d");
      cv.width = Math.round(w * S); cv.height = Math.round(h * S); x.scale(S, S); glow(x, w, h);
      var tx = fmt === "square" ? ox : pad, ty = (fmt === "square" ? oy - head : pad);
      x.textBaseline = "alphabetic";
      if (hd.t) { x.fillStyle = "#e9efe9"; x.font = "700 " + hd.t.size + "px " + FONT; hd.t.lines.forEach(function (l, i) { x.fillText(l, tx, ty + hd.t.size - 2 + i * hd.t.lh); }); ty += hd.t.size + 9 + (hd.t.lines.length - 1) * hd.t.lh; }
      x.fillStyle = "#a7bdb2"; x.font = "400 15px " + FONT; hd.s.forEach(function (l, i) { x.fillText(l, tx, ty + 16 + i * 20); });
      x.drawImage(shot, ox, oy, cw, chh);
      var fy = (fmt === "square" ? oy + chh + foot : h);
      x.font = "400 12.5px " + FONT; x.fillStyle = "#7e978b";
      srcLines.forEach(function (l, i) { x.fillText(l, tx, fy - 50 - ex - (srcLines.length - 1 - i) * 16); });
      x.strokeStyle = "rgba(255,255,255,0.12)"; x.beginPath(); x.moveTo(tx, fy - 40 - ex); x.lineTo(tx + cw, fy - 40 - ex); x.stroke();
      x.font = "600 " + cf + "px " + FONT; x.fillStyle = "#e9efe9"; x.fillText("Siebe Rozendal", tx, fy - 15 - ex);
      x.font = "500 " + cf + "px " + FONT; x.fillStyle = "#9fd8b5"; x.fillText("  ·  How To Solve A Disease?", tx + cws[0], fy - 15 - ex);
      x.font = "400 " + cf + "px " + FONT; x.fillStyle = "#a7bdb2";
      if (two) x.fillText("CC BY 4.0", tx, fy - 15); else x.fillText("  ·  CC BY 4.0", tx + cws[0] + cws[1], fy - 15);
      save(cv, d.dl + (fmt === "square" ? "-square" : ""));
    });
  }
  roots.forEach(function (root) {
    var box = document.createElement("div"); box.className = "dl";
    // a small icon floated at the right of the panel's title (or its first row), so it takes no line of its own
    box.innerHTML = '<button type="button" class="dl-btn" aria-expanded="false" aria-haspopup="true" aria-label="Download" title="Download">' +
      '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
      '<path d="M12 4v11M7 10.5l5 5 5-5M5 19.5h14"/></svg></button>' +
      '<div class="dl-menu" role="menu" hidden><button type="button" role="menuitem" data-fmt="square">Square image</button>' +
      '<button type="button" role="menuitem" data-fmt="screen">As on screen</button></div>';
    var head = Array.prototype.find.call(root.children, function (c) { return /^H[234]$/.test(c.tagName); }) || root.firstElementChild;
    root.insertBefore(box, head);
    var btn = box.querySelector(".dl-btn"), menu = box.querySelector(".dl-menu");
    function open(o) { menu.hidden = !o; btn.setAttribute("aria-expanded", o ? "true" : "false"); }
    btn.addEventListener("click", function (ev) { ev.stopPropagation(); open(menu.hidden); });
    document.addEventListener("click", function (ev) { if (!box.contains(ev.target)) open(false); });
    menu.querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () {
        open(false); var fmt = b.dataset.fmt, c = root.dataset.dlCustom;
        btn.disabled = true; btn.classList.add("busy");
        var done = function () { btn.disabled = false; btn.classList.remove("busy"); };
        Promise.resolve(c && window.DL_CUSTOM && window.DL_CUSTOM[c] ? window.DL_CUSTOM[c](fmt) : generic(root, fmt))
          .then(done, function (e) { done(); alert("Sorry, the image could not be made in this browser."); console.error(e); });
      });
    });
  });
})();
// Download for PNG charts (topic pages and overview): the solid-background copy of the view on screen (it works on
// white pages, e.g. Substack or X). Charts with a landscape or square copy get a menu: tall (phone), wide, square.
(function () {
  function fetchSave(url, name) {
    return fetch(url).then(function (r) { if (!r.ok) throw new Error(r.status); return r.blob(); }).then(function (b) {
      var a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = name;
      document.body.appendChild(a); a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
    });
  }
  document.querySelectorAll("figure.chart").forEach(function (fig) {
    var open = fig.querySelector(".chart-img[data-solid]");
    if (!open) return;
    var d = fig.dataset, sp = function (k) { return d[k] ? d[k].split("|") : []; };
    var solids = sp("solids"), wsolids = sp("wsolids"), ssolids = sp("ssolids");
    if (!solids.length) solids = [open.dataset.solid];
    var shapes = [["tall", "Tall (phone)", solids, ""]];
    if (wsolids.length) shapes.push(["wide", "Wide", wsolids, "-wide"]);
    if (ssolids.length) shapes.push(["square", "Square", ssolids, "-square"]);
    var box = document.createElement("div"); box.className = "dl dl-png";
    box.innerHTML = '<button type="button" class="dl-btn" aria-label="Download" title="Download">' +
      '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
      '<path d="M12 4v11M7 10.5l5 5 5-5M5 19.5h14"/></svg></button>' +
      (shapes.length > 1 ? '<div class="dl-menu" role="menu" hidden>' + shapes.map(function (s) {
        return '<button type="button" role="menuitem" data-shape="' + s[0] + '">' + s[1] + '</button>'; }).join("") + '</div>' : "");
    fig.insertBefore(box, fig.firstChild);
    var btn = box.querySelector(".dl-btn"), menu = box.querySelector(".dl-menu");
    function place() { box.style.top = (open.offsetTop + 4) + "px"; }
    place(); if (window.ResizeObserver) new ResizeObserver(place).observe(fig);
    function get(shape) {
      var s = shapes.filter(function (x) { return x[0] === shape; })[0], i = +(fig.dataset.vi || 0);
      var url = s[2][i] || s[2][0];
      var name = url.split("/").pop().replace(/\\.png$/, "") + s[3] + ".png";
      btn.disabled = true; btn.classList.add("busy");
      var done = function () { btn.disabled = false; btn.classList.remove("busy"); };
      fetchSave(url, name).then(done, function (e) { done(); window.open(url, "_blank"); console.error(e); });
    }
    function show(o) { if (menu) { menu.hidden = !o; btn.setAttribute("aria-expanded", o ? "true" : "false"); } }
    if (menu) { btn.setAttribute("aria-haspopup", "true"); btn.setAttribute("aria-expanded", "false"); }
    btn.addEventListener("click", function (ev) { ev.stopPropagation(); if (menu) show(menu.hidden); else get("tall"); });
    document.addEventListener("click", function (ev) { if (!box.contains(ev.target)) show(false); });
    if (menu) menu.querySelectorAll("button").forEach(function (b) {
      b.addEventListener("click", function () { show(false); get(b.dataset.shape); });
    });
  });
})();
// PNG charts with data-years (written by the chart script): tapping inside the plot shows that year's amounts in a
// pop-up, with the year's column lit; a tap on the title or labels still opens the full-size view. Click/tap only.
(function () {
  document.querySelectorAll("figure.chart[data-years]").forEach(function (fig) {
    var Y = JSON.parse(fig.dataset.years), btn = fig.querySelector(".chart-img"), img = btn.querySelector("img");
    var band = document.createElement("div"), tip = document.createElement("div"), cur = -1;
    band.className = "hs-band"; tip.className = "hs-tip"; band.hidden = tip.hidden = true;
    tip.setAttribute("role", "status"); fig.appendChild(band); fig.appendChild(tip);
    function data() {   // the image on screen (view and tall or wide)
      var src = decodeURI(img.currentSrc || img.src);
      for (var k in Y) if (src.slice(-k.length - 1) === "/" + k || src === k) return Y[k];
      return null;
    }
    function hide() { band.hidden = tip.hidden = true; cur = -1; }
    function at(ev) {
      var d = data(); if (!d) return null;
      var r = img.getBoundingClientRect(), fx = (ev.clientX - r.left) / r.width, fy = (ev.clientY - r.top) / r.height;
      // the plot plus the year labels under it
      if (fy < d.top - 0.01 || fy > d.bottom + 0.05 || fx < d.x[0] || fx > d.x[d.x.length - 1]) return null;
      for (var i = 0; i < d.x.length - 1; i++) if (fx < d.x[i + 1]) return { d: d, i: i, r: r, fy: fy };
      return null;
    }
    function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
    btn.addEventListener("mousemove", function (ev) { btn.style.cursor = at(ev) ? "pointer" : ""; });
    fig.addEventListener("click", function (ev) {
      if (!btn.contains(ev.target)) return;
      var h = at(ev); if (!h) { hide(); return; }
      ev.stopPropagation(); ev.preventDefault();
      if (h.i === cur) { hide(); return; }
      cur = h.i;
      var d = h.d, t = d.tips[h.i], fr = fig.getBoundingClientRect(), r = h.r;
      var left = r.left - fr.left + d.x[h.i] * r.width, w = (d.x[h.i + 1] - d.x[h.i]) * r.width;
      var top = r.top - fr.top + d.top * r.height, ht = (d.bottom - d.top) * r.height;
      band.style.left = left + "px"; band.style.width = w + "px"; band.style.top = top + "px"; band.style.height = ht + "px";
      tip.innerHTML = "<b>" + esc(t[0]) + "</b>" + t[1].map(function (x) {
        return '<div class="r"><span><i style="background:' + esc(x[2]) + '"></i>' + esc(x[0]) + "</span><span>" + esc(x[1]) + "</span></div>";
      }).join("") + (t[2] ? "<small>" + esc(t[2]) + "</small>" : "");
      band.hidden = tip.hidden = false;
      var tw = tip.offsetWidth, th = tip.offsetHeight, pad = 8;
      // beside the column (right of it if there is room, else left), level with the tap, inside the card
      var x = left + w + pad; if (x + tw > fr.width - pad) x = left - tw - pad; x = Math.max(pad, Math.min(x, fr.width - tw - pad));
      var y = ev.clientY - fr.top - th / 2; y = Math.max(top, Math.min(y, top + ht - th)); y = Math.max(pad, Math.min(y, fr.height - th - pad));
      tip.style.left = x + "px"; tip.style.top = y + "px";
    }, true);
    document.addEventListener("click", function (ev) { if (!fig.contains(ev.target)) hide(); });
    fig.querySelectorAll("[data-sw]").forEach(function (b) { b.addEventListener("click", hide); });
    window.addEventListener("resize", hide);
    if (window.matchMedia) { var mq = window.matchMedia("(min-width: 800px)"); if (mq.addEventListener) mq.addEventListener("change", hide); }
  });
})();
// Long charts (taller than 90% of the screen): their own title stays at the top while scrolling (see .stk in the CSS).
(function () {
  var toc = document.querySelector(".toc:not(.toc-static)"), items = [], raf = 0;
  document.querySelectorAll("[data-dl]").forEach(function (root) {
    var h = Array.prototype.find.call(root.children, function (c) { return /^H[234]$/.test(c.tagName); });
    if (h) items.push({ box: root, t: h, h: true });
  });
  document.querySelectorAll("figure.chart .stk-img").forEach(function (st) { items.push({ box: st.parentNode.querySelector(".chart-img"), fig: st.parentNode, t: st }); });
  if (!items.length) return;
  function layout() {
    var top = toc ? toc.offsetHeight : 0, vh = window.innerHeight;
    document.documentElement.style.setProperty("--stick-top", top + "px");
    items.forEach(function (it) {
      it.long = it.box.getBoundingClientRect().height > vh * 0.9;
      if (it.h) {
        it.t.classList.toggle("stk", it.long);
        if (it.long) {  // the background reaches the card's edges
          var b = it.box.getBoundingClientRect(), r = it.t.getBoundingClientRect(), cs = getComputedStyle(it.box);
          it.t.style.setProperty("--stk-l", -(r.left - b.left - parseFloat(cs.borderLeftWidth)) + "px");
          it.t.style.setProperty("--stk-r", -(b.right - r.right - parseFloat(cs.borderRightWidth)) + "px");
        }
      }
    });
    update();
  }
  function update() {
    raf = 0;
    var top = toc && toc.getBoundingClientRect().top <= 1 ? toc.offsetHeight : 0;
    items.forEach(function (it) {
      var on = false;
      if (it.long) {
        var b = (it.fig || it.box).getBoundingClientRect(), r = it.t.getBoundingClientRect();
        on = b.top < top - 1 && r.top >= top - 1 && r.top <= top + 9 && b.bottom > r.bottom + 4;  // pinned, not pushed up
      }
      it.t.classList.toggle("stuck", on);
    });
  }
  function later() { if (!raf) raf = requestAnimationFrame(update); }
  var lt; function relayout() { clearTimeout(lt); lt = setTimeout(layout, 120); }
  window.addEventListener("scroll", later, { passive: true }); window.addEventListener("resize", relayout);
  window.addEventListener("load", layout);
  if (window.ResizeObserver) { var ro = new ResizeObserver(relayout); items.forEach(function (it) { ro.observe(it.box); }); }
  layout();
})();
(function () {
  var dlg = document.getElementById("lb");
  if (!dlg || typeof dlg.showModal !== "function") return;
  var img = dlg.querySelector("img"), title = dlg.querySelector(".lb-title"), sol = dlg.querySelector(".lb-solid");
  document.querySelectorAll(".chart-img").forEach(function (b) {
    b.addEventListener("click", function () {
      img.src = b.dataset.full; img.alt = b.dataset.title; title.textContent = b.dataset.title;
      sol.hidden = !b.dataset.solid; if (b.dataset.solid) sol.href = b.dataset.solid;
      dlg.showModal();
    });
  });
  dlg.addEventListener("click", function (ev) { if (ev.target === dlg || ev.target.closest("[data-close]")) dlg.close(); });
})();
</script>""".replace("__CREDIT_JS__", json.dumps(CREDIT_HTML)).replace("__MODEL_CITE__", json.dumps(MODEL_CITE))

# Brand: the Substack's name, with "Data & Graphs" under it. The question mark takes the accent colour.
# Title "Data & Graphs", very large; under it the Substack's name, whose question mark takes the accent colour.
title_html = e(CAT["title"])
sub_html = e(CAT["subtitle"]).replace("?", "<span>?</span>", 1)
FULL_TITLE = f"{CAT['title']} · {CAT['subtitle']}"


def blog_a(text, cls=""):
    """A link to the Substack. Same tab on the site (it is one site with the blog); a new tab in the
    claude.ai artifact copy, whose viewer blocks leaving the page."""
    c = f' class="{cls}"' if cls else ""
    tab = ' target="_blank" rel="noopener"' if PAGE_BASE else ""
    return f'<a{c} href="{e(CAT["blog"])}"{tab}>{text}</a>'


def body():
    return f"""{FLAG_FONT}
<div class="wrap top hero">
  <div class="hero-l">
  <h1>{sub_html}</h1>
  <div class="subline">
    <p class="tagline">{e(CAT['tagline']).rstrip('.').replace('Long Covid', 'Long&nbsp;Covid')}</p>
    {blog_a('<b class="bb-l">Read the blog</b><b class="bb-s">Blog</b> <span aria-hidden="true">→</span>', "blog-btn")}
  </div>
  <p class="byline">By {e(CAT['author']['name'])} · {" · ".join(link(l["url"], e(l["label"])) for l in CAT['author']['links'])}
    <span class="upd">Last updated {nice_date(built)}</span></p>
  </div>
{country_cta()}
</div>
{toc_html()}
<main class="wrap overview">
{topics_html()}
</main>
<footer class="wrap">
  <span class="ph-only">By {e(CAT['author']['name'])} · {" · ".join(link(l["url"], e(l["label"])) for l in CAT['author']['links'])} · Last updated {nice_date(built)}</span>
  {licence_html()}
  <span class="stats">{n_charts} charts · {n_data} data files · {link(TREE, "code and data on GitHub")}</span>
  <span>Blog: {blog_a(e(CAT["subtitle"]))}</span>
  <span class="ver">v{version} · built {built}</span>
</footer>
<dialog class="lb" id="lb" aria-label="Chart full size">
  <div class="lb-bar"><span class="lb-title"></span><a class="lb-solid" target="_blank" rel="noopener" hidden>Solid background</a><button type="button" data-close>Close</button></div>
  <img alt="">
</dialog>
{page_script()}"""


# These pages open on the country in the address (?c=NL), as linked from the country pages
OPEN_ON = '<script>window.PAGE_COUNTRY = (/[?&]c=([A-Z]{2})\\b/.exec(location.search) || [])[1];</script>\n'


def topic_body(s):
    return f"""<div class="topic">
<div class="wrap top top-sm">
  <div class="top-row"><a class="back" href="index.html">← All topics</a>{blog_a('Blog <span aria-hidden="true">→</span>', "blog-link")}</div>
  <p class="site"><a href="index.html">{sub_html}</a></p>
</div>
{toc_html(s)}
{OPEN_ON if s["id"] in ("mecfs-countries", "funding") else ""}<main class="wrap">
{section_html(s, page=True)}
</main>
<footer class="wrap">
  {licence_html()}
  <span>{link(TREE, "Code and data on GitHub")}</span>
  <span>Blog: {blog_a(e(CAT["subtitle"]))}</span>
  <span class="ver">v{version} · built {built}</span>
</footer>
<dialog class="lb" id="lb" aria-label="Chart full size">
  <div class="lb-bar"><span class="lb-title"></span><a class="lb-solid" target="_blank" rel="noopener" hidden>Solid background</a><button type="button" data-close>Close</button></div>
  <img alt="">
</dialog>
</div>
{page_script()}"""


# Vercel Web Analytics (turned on in the Vercel project): Vercel serves the script at /_vercel/insights/ on the
# site's own domain. Only on the real pages: not in the artifact copy, not in the redirect stubs.
ANALYTICS = ('<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};</script>\n'
             '<script defer src="/_vercel/insights/script.js"></script>')


def llms_txt():
    """docs/llms.txt (v160): a short guide for AI agents (llmstxt.org): what the site is, which file answers which question
    (a data entry's "answers"), how to read and cite the numbers, then each page with its finding and data files. Files
    are named by their address on GitHub; everything comes from catalog.json."""
    shown = [d for sec in CAT["sections"] for s in units(sec) for d in s.get("data", []) if not d.get("old")]
    out = [f"# {CAT['title']} · {CAT['subtitle']}", "", f"> {CAT['tagline']} By {CAT['author']['name']}. Page version {version}, "
           f"built {built}.", "",
           "The charts are drawn by scripts, so their numbers are not all in the page text. Take them from the data files below.", "",
           "## Which file answers which question", ""]
    out += [f"- {d['answers']} [{os.path.basename(f)}]({RAW + f})" for d in shown if d.get("answers") for f in d["files"]]
    out += ["", "## How to read the numbers", "",
            "- Shortfall = expected ÷ actual. The expected number comes from a trend line through many diseases. "
            "10× means a tenth of what the trend line predicts. Below 1 means more than it predicts.",
            "- The trend line describes what is usual, not what is right. Burden explains a bit under half of the differences "
            "between diseases, so give the 90% range with a shortfall.",
            "- Burden is in DALYs: years of healthy life lost to illness and early death.",
            "- A shortfall does not always mean that research neglects a disease. Some have a cheap, proven fix that does not "
            f"reach everyone: see {SITE}fix-exists.html",
            "- The burden of ME/CFS and Long Covid comes from the author's own model, not from the Global Burden of Disease "
            f"study: {SITE}global-burden.html",
            "- Files under \"Earlier versions\" on a page are out of date and are not listed here.",
            "", "## How to cite", "",
            f"- The name {CAT['author']['name']} or a link to the page you used: either is enough.",
            f"- For the ME/CFS burden model: {MODEL_CITE}",
            f"- Charts, text and tables are CC BY 4.0; code is GPL-3.0. Data from GBD (IHME) and WHO ICTRP are for "
            f"non-commercial use only. Code and methods: {TREE}", ""]
    for t in topics:
        out += [f"## {t['title']}", ""]
        for sid in [t["lead"], *[i for i in t["sections"] if i != t["lead"]]]:
            s = SEC[sid]
            out += [f"### [{s['title']}]({SITE}{sid}.html)", "", plain(s), ""]
            for u in units(s):
                if u is not s:
                    out += [f"{u['title']}: {plain(u)}", ""]
                for d in u.get("data", []):
                    if not d.get("old") and not d.get("hidden"):
                        out += [f"- [{os.path.basename(f)}]({RAW + f}): {d['about']}" for f in d["files"][:1]]
                if u.get("readme"):
                    out += [f"- [Method: {u['readme']}]({BLOB}{u['readme']})", ""]
    out += ["## ME/CFS and Long Covid by country", ""]
    out += [f"- [{r['country']}]({SITE}country-{r['iso2'].lower()}.html)" for r in COUNTRIES]
    return "\n".join(out) + "\n"


def spell(t):
    """The user's spelling, "Long Covid" (2026-12-23), in everything published. The data files and scripts keep the label
    "Long COVID", which several of them use as a key; code and data on a page change together, so they still match.
    Likewise "Sjögren's" (2026-12-25): the data keep "Sjogren's"."""
    t = re.sub(r"\bSjogren", "Sjögren", t)
    return re.sub(r"\b[Ll]ong COVID\b", "Long Covid", re.sub(r"\b[Ll]ong-COVID\b", "Long-Covid", t))


def document(title, inner, path="", desc=None, ld=None):
    return spell(f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{head(title, path, desc, ld)}
{ANALYTICS}
{STYLE}
</head>
<body>
{inner}
</body>
</html>
""")


# ---------- Topics on the overview, picture cards, and the "ME/CFS in <country>" pages (v82) ----------
def thumb_card(s, query=""):
    """A small picture of a page's main chart (docs/thumbs/<id>.png, made by tools/make_thumbs.py) and its title."""
    f = f"docs/thumbs/{s['id']}.png"
    ext = ' target="_blank" rel="noopener"' if PAGE_BASE else ""
    img = (f'<img src="{e(PAGE_BASE + "thumbs/" + s["id"] + ".png")}" width="340" height="220" alt="" loading="lazy" decoding="async">'
           if os.path.exists(f) else '<span class="tc-none" aria-hidden="true"></span>')
    main, _, rest = s["title"].partition(", ")
    sub = f'<span class="tc-s">{e(rest)}</span>' if rest else ""
    return f'<a class="tcard" id="{e(s["id"])}" href="{e(page_href(s["id"]) + query)}"{ext}>{img}<span class="tc-t">{e(main)}{sub}</span></a>'


def topics_html():
    out = []
    for t in topics:
        lead = SEC[t["lead"]]
        rest = [SEC[i] for i in t["sections"] if i != t["lead"]]
        items = [panel_card(lead, p) for p in lead.get("more_panels", [])] + [thumb_card(s) for s in rest]
        cards = f'\n    <div class="tcards">{"".join(items)}</div>' if items else ""
        out.append(f'\n<section id="{e(t["id"])}" class="tg">\n  <h2 class="tg-h">{e(t["title"])}</h2>'
                   f'{overview_lead(lead)}{cards}\n</section>')
    return "".join(out)


FLAG = lambda iso: "".join(chr(0x1F1E6 + ord(ch) - 65) for ch in iso.upper())
# Windows has no flag emoji: load a Noto Color Emoji subset holding only these flags (as the funding chart does).
FLAG_FONT = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Color+Emoji&display=swap&text='
             + urllib.parse.quote("".join(FLAG(r["iso2"]) for r in COUNTRIES)) + '">' if COUNTRIES else "")


def country_href(r):
    return f"{PAGE_BASE}country-{r['iso2'].lower()}.html"


def country_list_html(current=None):
    ext = ' target="_blank" rel="noopener"' if PAGE_BASE else ""
    here = lambda r: ' aria-current="true"' if r is current else ""
    return '<ul class="cty-list">' + "".join(
        f'<li><a href="{e(country_href(r))}"{ext}{here(r)}>'
        f'<span class="flag" aria-hidden="true">{FLAG(r["iso2"])}</span>{e(r["country"])}</a></li>' for r in COUNTRIES) + "</ul>"


def country_cta():
    """Homepage: "ME/CFS in <country> →" for the visitor's country (Vercel's IP country, else the time zone), and the
    list of all countries. Without either it reads "ME/CFS in your country" and opens the list."""
    if not COUNTRIES:
        return ""
    data = {r["iso2"]: {"n": r["name_in"], "h": country_href(r)} for r in COUNTRIES}
    pin = ('<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
           'stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"></path><circle cx="12" cy="9.5" r="2.5"></circle></svg>')
    return f"""<div class="cty-wrap">
  <a class="cty" id="cty" href="#cty-list"><span class="flag cty-f">{pin}</span><span class="cty-t">ME/CFS in your country</span><span class="cty-a" aria-hidden="true">→</span></a>
  <details class="cty-more" id="cty-list"><summary><span class="ph-no">Other countries ({len(COUNTRIES)})</span><span class="ph-only">Others</span></summary>{country_list_html()}</details>
</div>
<script>
(function () {{
  var C = {json.dumps(data, ensure_ascii=False)};
  var a = document.getElementById("cty"), more = document.getElementById("cty-list");
  var flag = function (c) {{ return String.fromCodePoint.apply(null, c.split("").map(function (ch) {{ return 0x1f1e6 + ch.charCodeAt(0) - 65; }})); }};
  var set = function (c) {{
    c = (c || "").toUpperCase();
    if (!C[c]) return false;
    a.href = C[c].h; a.dataset.c = c;
    a.querySelector(".cty-f").textContent = flag(c);
    a.querySelector(".cty-t").textContent = "ME/CFS in " + C[c].n;
    return true;
  }};
  a.addEventListener("click", function (ev) {{ if (!a.dataset.c) {{ ev.preventDefault(); more.open = true; }} }});
  // Guess, before the IP country arrives: a time zone shared by several of these countries (Amsterdam, Berlin and
  // Stockholm keep the same clock) says little, and tablets often carry another country's zone. So the guess is the
  // browser's language region (nl-NL -> NL) when that country's clock matches the device's, else the time zone's
  // country only when no other listed country keeps the same clock right now; otherwise no guess.
  var TZ = {json.dumps(TZ_COUNTRY)}, ZONES = {json.dumps(TZ_ZONES)};
  try {{
    var now = new Date(), utc = new Date(now.toLocaleString("en-US", {{ timeZone: "UTC" }}));
    var off = function (z) {{ return Math.round((new Date(now.toLocaleString("en-US", {{ timeZone: z }})) - utc) / 6e4); }};
    var mine = -now.getTimezoneOffset();
    var fits = function (c) {{ return ZONES[c].some(function (z) {{ return off(z) === mine; }}); }};
    var z = Intl.DateTimeFormat().resolvedOptions().timeZone || "", tzc = null, lc = null;
    for (var k in TZ) if (new RegExp("^(" + TZ[k] + ")$").test(z)) {{ tzc = k; break; }}
    (navigator.languages || [navigator.language || ""]).some(function (l) {{
      var m = /^[a-z]{{2,3}}-([A-Z]{{2}})(?:-|$)/i.exec(l || ""); if (m && C[m[1].toUpperCase()]) {{ lc = m[1].toUpperCase(); return true; }} return false; }});
    if (lc && (lc === tzc || fits(lc))) set(lc);
    else if (tzc && Object.keys(ZONES).filter(fits).length === 1) set(tzc);
  }} catch (e) {{}}
  // The country Vercel reads from the visitor's IP address (docs/api/country.js) decides; it also clears a wrong guess.
  var reset = function () {{
    delete a.dataset.c; a.href = "#cty-list";
    a.querySelector(".cty-f").innerHTML = PIN; a.querySelector(".cty-t").textContent = "ME/CFS in your country";
  }};
  var PIN = a.querySelector(".cty-f").innerHTML;
  if (location.protocol === "https:" && /howtosolveadisease|vercel\\.app/.test(location.hostname))
    fetch("/api/country", {{ cache: "no-store" }}).then(function (r) {{ return r.ok ? r.json() : null; }})
      .then(function (j) {{ if (j && j.country && !set(j.country)) reset(); }}).catch(function () {{}});
}})();
</script>"""


# Time zone -> country, for the first guess on the homepage (regular expressions over IANA names).
TZ_COUNTRY = {
    "US": "America/(New_York|Chicago|Denver|Los_Angeles|Phoenix|Anchorage|Detroit|Boise|Juneau|Sitka|Nome|Adak|Menominee|"
          "Indiana/.*|Kentucky/.*|North_Dakota/.*)|Pacific/Honolulu",
    "CA": "America/(Toronto|Vancouver|Edmonton|Winnipeg|Halifax|St_Johns|Regina|Montreal|Moncton|Glace_Bay|Whitehorse|"
          "Yellowknife|Iqaluit|Swift_Current|Dawson_Creek|Fort_Nelson|Goose_Bay)",
    "GB": "Europe/(London|Belfast)", "IE": "Europe/Dublin", "NL": "Europe/Amsterdam", "BE": "Europe/Brussels",
    "FR": "Europe/Paris", "DE": "Europe/(Berlin|Busingen)", "CH": "Europe/Zurich", "AT": "Europe/Vienna",
    "IT": "Europe/Rome", "ES": "Europe/Madrid|Atlantic/Canary|Africa/Ceuta", "PT": "Europe/Lisbon|Atlantic/(Azores|Madeira)",
    "GR": "Europe/Athens", "DK": "Europe/Copenhagen", "NO": "Europe/Oslo", "SE": "Europe/Stockholm",
    "FI": "Europe/Helsinki", "PL": "Europe/Warsaw", "AU": "Australia/.*", "NZ": "Pacific/(Auckland|Chatham)",
    "JP": "Asia/Tokyo", "KR": "Asia/Seoul", "IL": "Asia/(Jerusalem|Tel_Aviv)"}
# Each country's zones, to compare its clock with the visitor's
TZ_ZONES = {"US": ["America/New_York", "America/Chicago", "America/Denver", "America/Phoenix", "America/Los_Angeles",
                   "America/Anchorage", "Pacific/Honolulu"],
            "CA": ["America/St_Johns", "America/Halifax", "America/Toronto", "America/Winnipeg", "America/Regina",
                   "America/Edmonton", "America/Vancouver"],
            "AU": ["Australia/Sydney", "Australia/Brisbane", "Australia/Adelaide", "Australia/Darwin", "Australia/Perth"],
            "ES": ["Europe/Madrid", "Atlantic/Canary"], "PT": ["Europe/Lisbon", "Atlantic/Azores"],
            "GB": ["Europe/London"], "IE": ["Europe/Dublin"], "NL": ["Europe/Amsterdam"], "BE": ["Europe/Brussels"],
            "FR": ["Europe/Paris"], "DE": ["Europe/Berlin"], "CH": ["Europe/Zurich"], "AT": ["Europe/Vienna"],
            "IT": ["Europe/Rome"], "GR": ["Europe/Athens"], "DK": ["Europe/Copenhagen"], "NO": ["Europe/Oslo"],
            "SE": ["Europe/Stockholm"], "FI": ["Europe/Helsinki"], "PL": ["Europe/Warsaw"], "NZ": ["Pacific/Auckland"],
            "JP": ["Asia/Tokyo"], "KR": ["Asia/Seoul"], "IL": ["Asia/Jerusalem"]}


def rnd_people(v, ref=None):
    """People, rounded as the model's precision allows: ten thousands from a million, thousands from 10,000, hundreds below. With ref (the total
    a row is part of), rounded as the total is, so the rows of one list match."""
    v = float(v)
    t = float(ref if ref is not None else v)
    step = 10000 if t >= 1e6 else 1000 if t >= 10000 else 100
    return f"{math.floor(v / step + 0.5) * step:,.0f}"   # halves up (round() takes them to even)


def pct_txt(v):
    v = float(v)
    return f"{v:.2f}%" if v < 1 else f"{v:.1f}%"


def times_txt(v):
    v = float(v)
    return f"{v:.0f}×" if v >= 10 else f"{v:.1f}×"


def money_txt(v, cur):
    sym = {"EUR": "€", "USD": "$"}.get(cur, cur + " ")
    v = float(v)
    return f"{sym}{v:.1f}M" if v < 10 else f"{sym}{v:,.0f}M"


# Severity colours (v98, user's choice): ME/CFS yellow, orange, red, dark red; long COVID mint, darker = more limited.
SEV_COL = ["#f5d77e", "#f2a35e", "#e3604f", "#7a2030"]
LIM_COL = ["#d4f1df", "#8fcfa8", "#44916a"]
ME_COL, LC_COL = "#f2a35e", "#8fcfa8"   # the two diseases in the overlap diagrams
KID_ICON = ('<svg class="ki" viewBox="0 0 10 15" aria-hidden="true"><circle cx="5" cy="3.1" r="2.7"></circle>'
            '<path d="M1 14.4V9.6a4 4 0 0 1 8 0v4.8z"></path></svg>')


def sig2(x):
    """Two significant figures (370, 3,300), for 'about 1 in 540' and the papers a burden warrants."""
    x = float(x)
    if x <= 0:
        return 0
    e10 = 10 ** max(0, int(math.floor(math.log10(x))) - 1)
    return int(math.floor(x / e10 + 0.5) * e10)


# What each level means, for the pop-up of the severity bars (v177, user's request). ME/CFS: the same words as on the model
# page, read from its SEV list. Long COVID: the three answers in the UK's ONS survey.
SEV_MEANS = [json.loads(f'"{t}"') for t in re.findall(r'\["(?:Mild|Moderate|Severe|Very severe)", "([^"]+)", 0\.', open(
    os.path.join("global_burden", "burden_interactive.html")).read().split("const SEV = {", 1)[1].split("mix:", 1)[0])]
assert len(SEV_MEANS) == 4, "severity levels not found in global_burden/burden_interactive.html"
LIM_MEANS = ["Has symptoms, but says they don't reduce daily activities.", "Says the symptoms reduce daily activities a little.",
             "Says the symptoms reduce daily activities a lot."]


def stack_bar(rows, means, about, hint=False):
    """A full-width bar split by level, labels spaced evenly under it, each joined to its part by a line (placed by
    the script in country_panel). rows: (label, share in %, people, children, colour). Tapping a level (label or part of
    the bar) opens its pop-up: what it means (means), people, and children under 15; about = where the levels come from."""
    segs = "".join(f'<i data-lv="{i}" style="flex:{p:.2f};background:{c}"></i>' for i, (_, p, _, _, c) in enumerate(rows))
    labs = "".join(
        f'<button type="button" class="cp-lab" data-lv="{i}" aria-expanded="false"><span class="nm"><u>{e(l)}</u> <em>{p:.0f}%</em></span><b>{n}</b>'
        f'<span class="k">{KID_ICON}{k}</span></button>' for i, (l, p, n, k, _) in enumerate(rows))
    tips = "".join(
        f'<div class="cp-tip" data-lv="{i}" role="status" hidden><strong><i style="background:{c}"></i>{e(l)}</strong><p>{e(m)}</p>'
        f'<div class="r"><span>People</span><b>{n}</b></div><div class="r"><span>Children under 15</span><b>{k}</b></div>'
        f'<small>{e(about)} Children: split as for adults.</small></div>' for i, ((l, _, n, k, c), m) in enumerate(zip(rows, means)))
    tap = '<div class="cp-tap">Tap a level for details</div>' if hint else ""
    shares = ",".join(f"{p:.2f}" for _, p, _, _, _ in rows)
    return f'<div class="cp-hc" data-shares="{shares}"><div class="cp-bar">{segs}</div><svg aria-hidden="true"></svg><div class="cp-labs">{labs}</div>{tips}</div>{tap}'


def kid_line(n, children):
    n = float(n)
    return (f'<div class="cp-k">{KID_ICON}Children under 15: <b>{rnd_people(n)}</b> (1 in '
            f'{sig2(float(children) / n):,})</div>')


def overlap_legend(classic, post, lcx, ref_me, ref_lc, about=True):
    return f"""<div class="cp-leg">
      <i style="background:{ME_COL}"></i><span>ME/CFS, not after COVID</span><b>{rnd_people(classic, ref_me)}</b>
      <i style="background:linear-gradient(90deg,{ME_COL} 50%,{LC_COL} 50%)"></i><span>Post-COVID ME (both)</span><b>{rnd_people(post, ref_me)}</b>
      <i style="background:{LC_COL}"></i><span>Long COVID without ME</span><b>{"about " if about else ""}{rnd_people(lcx, ref_lc)}</b>
    </div>"""


MONEY_SOURCE = {"US": "NIH RCDC and RECOVER", "NL": "ZonMw"}

# Places the labels under each stacked bar: evenly spaced, each joined to the middle of its part. Runs again when the
# panel changes width (phone, desktop, the 800px square download); a smaller font if neighbours would touch.
CP_BAR_JS = """<script>(function () {
  if (window.cpBars) return;
  window.cpBars = function (el) {
    var W = el.clientWidth, sh = el.dataset.shares.split(",").map(Number), n = sh.length, labs = el.querySelectorAll(".cp-lab");
    if (!W) return;
    var x = 0, mids = sh.map(function (s) { var w = W * s / 100, m = x + w / 2; x += w; return m; });
    var place = function () { return Array.prototype.map.call(labs, function (l, i) { var w = l.offsetWidth;
      return Math.min(Math.max((i + 0.5) * W / n, w / 2), W - w / 2); }); };
    var clash = function (c) { for (var i = 1; i < n; i++) if (c[i] - c[i - 1] < (labs[i].offsetWidth + labs[i - 1].offsetWidth) / 2 + 4) return true; return false; };
    el.classList.remove("tight");
    var c = place();
    if (clash(c)) { el.classList.add("tight"); c = place(); }
    var h = 0;
    labs.forEach(function (l, i) { l.style.left = c[i] + "px"; h = Math.max(h, l.offsetHeight); });
    el.querySelector(".cp-labs").style.height = h + "px";
    el.querySelector("svg").innerHTML = mids.map(function (m, i) { return '<polyline points="' + m.toFixed(1) + ',0 ' + m.toFixed(1) +
      ',6 ' + c[i].toFixed(1) + ',17 ' + c[i].toFixed(1) + ',22" fill="none" stroke="rgba(233,239,233,.35)" stroke-width="1"></polyline>'; }).join("");
  };
  var all = function () { document.querySelectorAll(".cp-hc").forEach(window.cpBars); };
  // tap a level: its pop-up under the labels; a second tap, a tap elsewhere or Escape closes it
  var close = function () {
    document.querySelectorAll(".cp-tip").forEach(function (t) { t.hidden = true; });
    document.querySelectorAll(".cp-lab").forEach(function (b) { b.setAttribute("aria-expanded", "false"); });
    document.querySelectorAll(".cp-hc.open").forEach(function (h) { h.classList.remove("open"); h.querySelectorAll(".cp-bar .on").forEach(function (i) { i.classList.remove("on"); }); });
  };
  document.addEventListener("click", function (ev) {
    if (ev.target.closest(".cp-tip")) return;
    var hit = ev.target.closest(".cp-hc [data-lv]"), hc = hit && hit.closest(".cp-hc"), q = hit && '[data-lv="' + hit.dataset.lv + '"]';
    var tip = hc && hc.querySelector(".cp-tip" + q), again = tip && !tip.hidden;
    close();
    if (!tip || again) return;
    var lab = hc.querySelector(".cp-lab" + q);
    lab.setAttribute("aria-expanded", "true"); hc.classList.add("open"); hc.querySelector(".cp-bar " + q).classList.add("on");
    tip.hidden = false;
    var W = hc.clientWidth, w = tip.offsetWidth;
    tip.style.left = Math.max(0, Math.min(W - w, parseFloat(lab.style.left) - w / 2)) + "px";
    tip.style.top = (hc.querySelector(".cp-labs").offsetTop + lab.offsetHeight + 6) + "px";
  });
  document.addEventListener("keydown", function (ev) { if (ev.key === "Escape") close(); });
  window.addEventListener("resize", close);
  var ro = new ResizeObserver(function (es) { es.forEach(function (e) { window.cpBars(e.target); }); });
  document.querySelectorAll(".cp-hc").forEach(function (el) { ro.observe(el); });
  if (document.fonts) document.fonts.ready.then(all);
  all();
})();</script>"""


def country_panel(r):
    """The one-glance panel, downloadable (data-dl). Phone: one column; square image: two by two.
    Every number comes from country/country_profiles.csv, which the build remakes from the newest model output."""
    me, lc = float(r["me_cases"]), float(r["lc_cases"])
    km, kl = float(r["me_u15"]), float(r["lc_u15"])
    sev = [float(r[f"sev_{k}_pct"]) for k in ("mild", "moderate", "severe", "very_severe")]
    lim = [float(r[f"lc_{k}_pct"]) for k in ("not", "little", "lot")]
    me_rows = [(l, p, rnd_people(me * p / 100, me), rnd_people(km * p / 100, km), c)
               for l, p, c in zip(["Mild", "Moderate", "Severe", "Very severe"], sev, SEV_COL)]
    lc_rows = [(l, p, rnd_people(lc * p / 100, lc), rnd_people(kl * p / 100, kl), c)
               for l, p, c in zip(["Not limited", "Limited a little", "Limited a lot"], lim, LIM_COL)]
    blocks = [f"""<div class="cp-b">
      <div class="cp-l">People with ME/CFS <small class="cp-pg">2026</small></div>
      <div class="cp-big">{rnd_people(me)}</div>
      <div class="cp-t">{pct_txt(r["me_pct_of_people"])} of people<span class="cp-sq"> · includes post-COVID ME</span><span class="cp-pg cp-rg"> · {rnd_people(r["me_lo"])}–{rnd_people(r["me_hi"])}</span></div>
      <div class="cp-r cp-sq">Range {rnd_people(r["me_lo"])}–{rnd_people(r["me_hi"])}</div>
      {stack_bar(me_rows, SEV_MEANS, "Levels from the International Consensus Criteria.", hint=True)}
      {kid_line(km, r["children_u15"])}
    </div>""", f"""<div class="cp-b">
      <div class="cp-l">People with long COVID <small class="cp-pg">2026</small></div>
      <div class="cp-big">{rnd_people(lc)}</div>
      <div class="cp-t">{pct_txt(r["lc_pct_of_people"])} of people<span class="cp-sq"> · includes post-COVID ME</span><span class="cp-pg cp-rg"> · {rnd_people(r["lc_lo"])}–{rnd_people(r["lc_hi"])}</span></div>
      <div class="cp-r cp-sq">Range {rnd_people(r["lc_lo"])}–{rnd_people(r["lc_hi"])}</div>
      {stack_bar(lc_rows, LIM_MEANS, "Levels from the UK's ONS survey.")}
      {kid_line(kl, r["children_u15"])}
    </div>"""]
    src = []
    if r.get("papers_gap") not in (None, ""):
        glob_note = " (global burden)" if r["papers_burden"] == "global" else ""
        lc_part = f" · long COVID {times_txt(r['papers_gap_lc'])} fewer" if r.get("papers_gap_lc") not in (None, "") else ""
        pub, gap = int(r["papers_mecfs_2021_2025"]), float(r["papers_gap"])
        blocks.append(f"""<div class="cp-b">
      <div class="cp-l">Research papers, 2021–2025</div>
      <div class="cp-big">{times_txt(gap)} fewer</div>
      <div class="cp-t">ME/CFS papers than its burden warrants{glob_note}</div>
      <div class="cp-r">Range {times_txt(r["papers_gap_lo"])[:-1]}–{times_txt(r["papers_gap_hi"])}{lc_part}</div>
      <div class="cp-pbar" role="img" aria-label="{pub:,} published of about {sig2(pub * gap):,}"><i style="width:{100 / gap:.1f}%"></i></div>
      <div class="cp-pl"><span>{pub:,} published</span><span>about {sig2(pub * gap):,} if it matched its burden</span></div>
    </div>""")
        src.append(("Papers", "PubMed"))
    if r.get("money_mecfs_m") not in (None, ""):
        # countries with a money figure: money for ME/CFS and long COVID side by side
        cur = r["money_currency"]
        sym = {"EUR": "€", "USD": "$"}.get(cur, "")
        m_me = float(r["money_mecfs_m"])
        m_lc = float(r["money_lc_m"]) if r.get("money_lc_m") not in (None, "") else None
        top = max(m_me, m_lc or 0)
        bars = (f'<span class="lab">ME/CFS · about {sym}{int(float(r["money_mecfs_per_patient"])):,} per patient</span>'
                f'<div class="bar" style="width:{max(1.5, 100 * m_me / top):.1f}%;background:rgba(233,239,233,.85)"></div><span class="num">{money_txt(m_me, cur)}</span>')
        if m_lc is not None:
            bars += (f'<span class="lab">Long COVID · about {sym}{round(m_lc * 1e6 / lc):,} per patient</span>'
                     f'<div class="bar" style="width:{100 * m_lc / top:.1f}%;background:{LIM_COL[2]}"></div><span class="num">{money_txt(m_lc, cur)}</span>')
        blocks.append(f"""<div class="cp-b">
      <div class="cp-l">Research money, {r["money_year"]}</div>
      <div class="cp-big">{money_txt(m_me, cur)}</div>
      <div class="cp-t">for ME/CFS</div>
      <div class="cp-hb">{bars}</div>
    </div>""")
        src.append(("Money", MONEY_SOURCE.get(r['iso2'], 'national funder')))
    else:
        # no money figure (most countries): disease burden, with the overlap of the two, in the same lines as papers
        blocks.append(f"""<div class="cp-b">
      <div class="cp-l">Disease burden, 2026</div>
      <div class="cp-big">{rnd_people(r["both_daly"])}</div>
      <div class="cp-t">healthy years lost each year (DALYs)</div>
      <div class="cp-r">ME/CFS and long COVID, overlap counted once</div>
      {euler_svg(float(r["me_daly"]), float(r["me_post_covid_daly"]), float(r["lc_daly"]), "disease burden", labels=False)}
      {overlap_legend(r["me_classic_daly"], r["me_post_covid_daly"], r["lc_without_me_daly"], float(r["me_daly"]), float(r["lc_daly"]), about=False)}
    </div>""")
    src.append(("People", MODEL_CITE))  # last: the citation ends in a full stop
    source = " · ".join(f"{k}: {v}" for k, v in src)
    short = ", ".join(v for k, v in src)
    return f"""<div class="cp-panel" data-dl="mecfs-{r['iso2'].lower()}" data-dl-square-width="800" data-dl-source="{e(source)}" data-foot-source="{e(short)}" data-dl-ver="v5">
    <h2 class="cp-h"><span class="cp-dl"><span class="flag">{FLAG(r["iso2"])}</span> ME/CFS in {e(r["name_in"])} <small>and long COVID · 2026</small></span></h2>
    <div class="cp-grid">
    {"".join(blocks)}
    </div>
  </div>
  {CP_BAR_JS}"""


def euler_svg(me, post, lc, what="people", labels=True):
    """Two circles with areas in proportion: ME/CFS (classic + post-COVID ME) and all long COVID; the overlap is
    post-COVID ME. If post-COVID ME is as large as all long COVID, long COVID is drawn inside ME/CFS."""
    def overlap(r1, r2, d):
        if d >= r1 + r2: return 0.0
        if d <= abs(r1 - r2): return math.pi * min(r1, r2) ** 2
        a = r1 * r1 * math.acos((d * d + r1 * r1 - r2 * r2) / (2 * d * r1))
        b = r2 * r2 * math.acos((d * d + r2 * r2 - r1 * r1) / (2 * d * r2))
        return a + b - 0.5 * math.sqrt((-d + r1 + r2) * (d + r1 - r2) * (d - r1 + r2) * (d + r1 + r2))
    k = 66 / math.sqrt(max(me, lc) / math.pi)
    r1, r2 = math.sqrt(me / math.pi) * k, math.sqrt(lc / math.pi) * k
    target = min(post, lc, me) * k * k
    lo, hi = abs(r1 - r2), r1 + r2
    for _ in range(60):
        m = (lo + hi) / 2
        if overlap(r1, r2, m) > target: lo = m
        else: hi = m
    d = m
    left = max(r1, r2 - d)                      # the leftmost point of either circle, from the ME/CFS centre
    width = left + max(d + r2, r1)
    cx1 = (300 - width) / 2 + left
    cx2, cy = cx1 + d, (96 if labels else 70)
    text = (f"""
      <text x="{cx1 - r1 * 0.35:.1f}" y="{cy - r1 - 7:.1f}" text-anchor="middle" fill="{ME_COL}">ME/CFS</text>
      <text x="{cx2 + r2 * 0.25:.1f}" y="{cy - r2 - 7:.1f}" text-anchor="middle" fill="{LC_COL}">Long COVID</text>""" if labels else "")
    return f"""<svg class="cp-euler{"" if labels else " cp-euler-sm"}" viewBox="0 0 300 {176 if labels else 140}" role="img" aria-label="Euler diagram of {what}: ME/CFS and long COVID overlap; the overlap is post-COVID ME">
      <circle cx="{cx1:.1f}" cy="{cy}" r="{r1:.1f}" fill="{ME_COL}" fill-opacity="0.3" stroke="{ME_COL}" stroke-width="1"></circle>
      <circle cx="{cx2:.1f}" cy="{cy}" r="{r2:.1f}" fill="{LC_COL}" fill-opacity="0.28" stroke="{LC_COL}" stroke-width="1"></circle>{text}
    </svg>"""


# The Netherlands' page also exists in Dutch (country/dutch.py), one link apart
LANG_LINK = '<a class="cp-lang" href="country-nl-nl.html" lang="nl" hreflang="nl">Nederlands</a>'
LANG_BACK = '<a class="cp-lang" href="country-nl.html" lang="en" hreflang="en">English</a>'


def country_body(r, in_dutch=False):
    iso = r["iso2"]
    name_h1 = r["name_in"][0].upper() + r["name_in"][1:]
    me, post, lc = float(r["me_cases"]), float(r["me_post_covid"]), float(r["lc_cases"])
    parts = [f"""<div class="topic cpage">
<div class="wrap top top-sm">
  <div class="top-row"><a class="back" href="index.html">← All topics</a>{blog_a('Blog <span aria-hidden="true">→</span>', "blog-link")}</div>
  <p class="site"><a href="index.html">{sub_html}</a></p>
</div>
{toc_html("ME/CFS in " + r["name_in"])}
<main class="wrap">
  <header class="cp-head">
    <div class="cp-pre"><span>ME/CFS and long COVID in</span>
      <span class="cp-acts">{LANG_LINK if iso == "NL" else ""}<details class="cp-change"><summary>Change</summary>{country_list_html(r)}</details></span></div>
    <h1><span class="flag" aria-hidden="true">{FLAG(iso)}</span>{e(name_h1)}</h1>
  </header>
  {country_panel(r)}
  <section class="cp-sec" data-foot data-foot-source="{e(MODEL_CITE)}">
    <h2>How the two overlap</h2>
    <div class="toggle cp-eu-t" role="group" aria-label="People or disease burden"><button type="button" data-eu="p" aria-pressed="true">People</button><button type="button" data-eu="b" aria-pressed="false">Disease burden</button></div>
    <div class="cp-eu" data-eu="p">
    {euler_svg(me, post, lc)}
    {overlap_legend(r["me_classic"], post, r["lc_without_me"], me, lc)}
    </div>
    <div class="cp-eu" data-eu="b" hidden>
    {euler_svg(float(r["me_daly"]), float(r["me_post_covid_daly"]), float(r["lc_daly"]), "disease burden")}
    {overlap_legend(r["me_classic_daly"], r["me_post_covid_daly"], r["lc_without_me_daly"], float(r["me_daly"]), float(r["lc_daly"]))}
    <p class="cp-unit">Healthy years lost each year (DALYs)</p>
    </div>
    <script>(function () {{
      var t = document.currentScript.parentNode, bs = t.querySelectorAll(".cp-eu-t button");
      bs.forEach(function (b) {{ b.addEventListener("click", function () {{
        bs.forEach(function (x) {{ x.setAttribute("aria-pressed", String(x === b)); }});
        t.querySelectorAll(".cp-eu").forEach(function (d) {{ d.hidden = d.dataset.eu !== b.dataset.eu; }});
      }}); }});
    }})();</script>
    <p class="cp-note">No one counts people with ME/CFS in {e(r["name_in"])}. These are estimates from my model. {page_link("global-burden", "How it works\u00a0→")}</p>
  </section>
<script>window.PAGE_COUNTRY = {json.dumps(iso)};</script>"""]
    if iso == "US" and "nih-funding" in SEC:
        # The US page shows NIH funding against US burden instead of papers (v92, user's request)
        parts.append(f'  <section class="cp-frag">{CFRAG["nih-funding"]}</section>')
    elif r.get("papers_gap") not in (None, "") and "research-vs-burden" in SEC:
        parts.append(f'  <section class="cp-frag">{CFRAG["research-vs-burden"]}</section>')
    # Comparisons between countries: picture cards to those pages, which open on this country (?c=ISO; v171, user's request for a calmer page)
    cards = [s for s, ok in (("mecfs-countries", True), ("funding", r.get("rnd_pct_gdp") not in (None, ""))) if ok and s in SEC]
    amounts = f"funding_over_time/amounts_{iso.lower()}{'_dutch' if in_dutch else ''}.png"
    if os.path.exists(amounts) and "funding-time" in SEC:
        c0 = next(c for c in SEC["funding-time"]["charts"] if c["file"].startswith("funding_over_time/amounts_"))
        c = dict(c0, file=amounts, toggle=[], title=f"ME/CFS + long COVID funding, {r['country']}")
        parts.append(f'  <section class="cp-frag cp-png">{chart_card(c, bare=True, wide_ok=True)}</section>')
        cards.append("funding-time")
    if cards:
        parts.append(f'  <section class="cp-cards"><h2>Compare countries</h2><div class="tcards">{"".join(thumb_card(SEC[s], "?c=" + iso) for s in cards)}</div></section>')
    parts.append(f"""  <details class="cp-cav"><summary>Caveats</summary><ul>
    <li>Patient numbers are estimates from a model, not counts. The ranges show how uncertain they are.</li>
    <li>The severity split is the same in every country (UK and European patient surveys); long COVID's comes from the UK's ONS survey.</li>
    <li>Children under 15 come from the model's age profile (fewer children than adults are ill). Their split by severity is the adults' split; there are no good data for children alone.</li>
    <li>Long COVID without ME is the median of all long COVID minus the median of post-COVID ME, so it is rough.</li>
    <li>Research money counts dedicated programmes only{" (" + MONEY_SOURCE[iso] + ")" if iso in MONEY_SOURCE else ""}, not ME/CFS projects funded through general calls.</li>
  </ul></details>
</main>
<footer class="wrap">
  {licence_html()}
  <span>{link(TREE, "Code and data on GitHub")}</span>
  <span>Blog: {blog_a(e(CAT["subtitle"]))}</span>
  <span class="ver">v{version} · built {built}</span>
</footer>
<dialog class="lb" id="lb" aria-label="Chart full size">
  <div class="lb-bar"><span class="lb-title"></span><a class="lb-solid" target="_blank" rel="noopener" hidden>Solid background</a><button type="button" data-close>Close</button></div>
  <img alt="">
</dialog>
</div>
{page_script()}""")
    return FLAG_FONT + "\n" + "\n".join(parts)


def mycountry_body():
    """/mycountry (docs/mycountry.html, rewritten in docs/vercel.json): a link to share. It opens the visitor's own
    country page, from the country Vercel reads from their IP address; without one it shows the list of countries."""
    data = {r["iso2"]: country_href(r) for r in COUNTRIES}
    return f"""{FLAG_FONT}
<div class="topic cpage">
<div class="wrap top top-sm">
  <div class="top-row"><a class="back" href="index.html">← All topics</a>{blog_a('Blog <span aria-hidden="true">→</span>', "blog-link")}</div>
  <p class="site"><a href="index.html">{sub_html}</a></p>
</div>
<main class="wrap">
  <header class="cp-head"><h1>ME/CFS in your country</h1></header>
  <p class="mc-msg" id="mc-msg">Pick your country:</p>
  <div id="mc-list">{country_list_html()}</div>
</main>
<footer class="wrap">
  {licence_html()}
  <span>Blog: {blog_a(e(CAT["subtitle"]))}</span>
  <span class="ver">v{version} · built {built}</span>
</footer>
</div>
<script>
(function () {{
  var C = {json.dumps(data)}, msg = document.getElementById("mc-msg"), list = document.getElementById("mc-list");
  var show = function (t) {{ msg.textContent = t; list.hidden = false; }};
  if (!/howtosolveadisease|vercel\\.app/.test(location.hostname)) return;
  msg.textContent = "Finding your country…"; list.hidden = true;
  var t = setTimeout(function () {{ show("Pick your country:"); }}, 4000);
  fetch("/api/country", {{ cache: "no-store" }}).then(function (r) {{ return r.ok ? r.json() : null; }}).then(function (j) {{
    clearTimeout(t);
    if (j && C[j.country]) location.replace(C[j.country]);
    else show("There is no page for your country yet. Pick a country:");
  }}).catch(function () {{ clearTimeout(t); show("Pick your country:"); }});
}})();
</script>"""


def country_desc(r):
    return (f"About {rnd_people(r['me_cases'])} people in {r['name_in']} have ME/CFS ({pct_txt(r['me_pct_of_people'])}) "
            f"and {rnd_people(r['lc_cases'])} long COVID. Estimates, research papers and research money.")


COUNTRY_CSS = """
/* Topics on the overview (v82): a question as the heading, the lead page's charts, then picture cards. */
.tg { display: grid; gap: 1.1rem; min-width: 0; border-top: 1px solid var(--line); padding-top: 1.75rem; }
main.overview > .tg:first-child { border-top: 0; padding-top: 0; }
.tg-h { font: 700 clamp(1.8rem, 6vw, 2.4rem)/1.1 var(--f-display); margin: 0; letter-spacing: -0.01em; text-wrap: balance; }
.tg > section.ov .ov-head { border-top: 0; padding-top: 0; }
.charts.one { grid-template-columns: minmax(0, 1fr); }   /* a topic's main chart: the full width */
.tg > section.ov .ov-head h3 { font: 600 clamp(1.15rem, 3vw, 1.35rem)/1.25 var(--f-display); margin: 0; }
.tg > section.ov .ov-head h3 a { color: var(--ink); }
.tcards { display: grid; gap: 0.75rem; grid-template-columns: repeat(auto-fill, minmax(min(46%, 220px), 1fr)); }
.tcard { display: flex; flex-direction: column; gap: 0.5rem; padding: 0.5rem 0.5rem 0.75rem; border-radius: 14px; background: var(--surface);
  border: 1px solid var(--line); color: var(--ink); text-decoration: none; transition: background 0.15s, border-color 0.15s; }
.tcard:hover { background: var(--raise); border-color: rgba(159, 216, 181, 0.4); text-decoration: none; }
.tcard img, .tc-none { display: block; width: 100%; height: auto; aspect-ratio: 34 / 22; border-radius: 8px; background: #10302a; object-fit: cover; }
.tc-t { font: 500 0.95rem/1.3 var(--f-body); padding: 0 0.25rem; }
.tc-s { display: block; font-size: 0.8rem; color: var(--muted); font-weight: 400; }
.toc-list .toc-t > a { font-weight: 600; }
.toc-list .toc-t ol { list-style: none; margin: 0 0 0.3rem; padding: 0 0 0 0.9rem; }
.toc-list .toc-t ol a { padding: 0.35rem 0; font-size: 0.9rem; border-top: 0 !important; }
.toc-list .toc-t + .toc-t > a { border-top: 1px solid var(--line); }
/* Country link on the overview and the country pages */
.flag { font-family: "Apple Color Emoji", "Noto Color Emoji", "Segoe UI Emoji", sans-serif; font-style: normal; line-height: 1; }
.cty-wrap { margin-top: 1.3rem; display: grid; gap: 0.4rem; justify-items: start; }
/* Wider screens (v89, user's request): the header in two columns, the country link at the right, level with the byline;
   the list of countries opens over the page so the header keeps its height. */
@media (min-width: 820px) {
  .hero { display: grid; grid-template-columns: minmax(0, 1fr) minmax(16rem, 22rem); column-gap: 2.5rem; align-items: end; }
  .hero h1 { font-size: min(3.75rem, calc((100vw - 430px) / 11.4)); }   /* one line beside the country link */
  .hero .cty-wrap { margin-top: 0; justify-items: stretch; }
  .hero .cty { max-width: none; }
  .hero .cty-more { position: relative; }
  .hero .cty-more[open] .cty-list { position: absolute; right: 0; top: calc(100% + 6px); z-index: 30; width: min(40rem, calc(100vw - 32px));
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45); }
}
.ph-only { display: none; }
.cty { display: flex; align-items: center; gap: 0.8rem; width: 100%; max-width: 30rem; padding: 0.85rem 1rem; border-radius: 16px;
  background: rgba(159, 216, 181, 0.1); border: 1px solid rgba(159, 216, 181, 0.35); color: var(--ink); text-decoration: none; }
.cty:hover { background: rgba(159, 216, 181, 0.16); text-decoration: none; }
.cty-f { font-size: 1.7rem; color: var(--ocean); display: grid; place-items: center; min-width: 1.9rem; }
.cty-t { flex: 1; font: 600 1.2rem/1.2 var(--f-display); }
.cty-a { color: var(--ocean); font-size: 1.2rem; }
.cty-more summary, .cp-change summary { cursor: pointer; color: var(--ocean); font-size: 0.92rem; list-style: none; padding: 0.3rem 0.2rem; }
.cty-more summary::-webkit-details-marker, .cp-change summary::-webkit-details-marker { display: none; }
.cty-list { list-style: none; margin: 0.4rem 0 0; padding: 0.4rem; display: grid; grid-template-columns: repeat(auto-fill, minmax(11rem, 1fr));
  gap: 0.1rem 0.5rem; background: #10302a; border: 1px solid var(--line); border-radius: 12px; max-width: 40rem; }
.cty-list a { display: flex; gap: 0.55rem; align-items: center; padding: 0.45rem 0.5rem; border-radius: 8px; color: var(--ink); font-size: 0.95rem; }
.mc-msg { font-size: 1.1rem; color: var(--muted); margin: 0 0 -1.2rem; }
.cty-list a:hover { background: var(--raise); text-decoration: none; }
/* Overview (v170): the scatterplot's legend under the plot, without the trend line choice; "Open page" under each panel */
.overview #bvr-c-papers .bvr-tl > button { display: none; }
.ov-open { justify-self: end; margin: -0.9rem 0 -0.5rem auto; padding: 0.55rem 0.1rem 0.3rem 1rem; font-size: 0.95rem; }
.vh { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); white-space: nowrap; }
/* Overview on phones (v168, user's request): the chart is on the first screen. A small title, one-line byline, one slim
   country row, the contents bar only after the header has scrolled away (.toc.show, page script), the first topic's
   question straight above its chart, and that chart's switches and legend under the plot. */
@media (max-width: 560px) {
  .ph-only { display: inline; } .ph-no { display: none; }
  .hero { padding-top: 1.1rem; }
  .hero .subline { flex-wrap: nowrap; justify-content: space-between; gap: 0.75rem; margin-top: 0.45rem; }
  .hero .tagline { font-size: 1.02rem; text-wrap: balance; }
  .hero .cty-wrap { position: relative; display: flex; align-items: stretch; gap: 0; margin-top: 0.75rem;
    background: rgba(159, 216, 181, 0.1); border: 1px solid rgba(159, 216, 181, 0.35); border-radius: 12px; }
  .hero .cty { flex: 1; min-width: 0; width: auto; min-height: 44px; gap: 0.4rem; padding: 0.3rem 0.5rem 0.3rem 0.6rem; background: none; border: 0; }
  .hero .cty-f { font-size: 1.25rem; min-width: 1.4rem; }
  .hero .cty-t { font-size: min(0.97rem, 3.95vw); letter-spacing: -0.01em; }
  .hero .cty-a { font-size: 1rem; }
  .hero .cty-more { flex: none; display: flex; border-left: 1px solid rgba(159, 216, 181, 0.25); }
  .hero .cty-more summary { display: flex; align-items: center; gap: 0.25em; min-height: 44px; padding: 0 0.6rem; font-size: 0.85rem; }
  .hero .cty-more[open] .cty-list { position: absolute; left: 0; right: 0; top: calc(100% + 6px); margin: 0; z-index: 30;
    grid-template-columns: 1fr 1fr; box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45); }
  .toc:not(.toc-static) { position: fixed; left: 0; right: 0; margin: 0; visibility: hidden; transform: translateY(-100%); transition: transform 0.18s, visibility 0.18s; }
  .toc:not(.toc-static).show { visibility: visible; transform: none; }
  main.overview { padding-top: 1.2rem; }
  .tg-h { font-size: 1.5rem; line-height: 1.15; }
  .hero .byline { display: none; }   /* in the footer instead */
  .overview #bvr-c-papers > h3 { font-size: min(1.15rem, 4vw); letter-spacing: -0.02em; white-space: nowrap; margin-right: 0; }
}
.cty-list a[aria-current="true"] { color: var(--sunset); }
.cpage main { display: grid; grid-template-columns: minmax(0, 1fr); gap: 2rem; }
.cp-head { display: grid; gap: 0.3rem; margin-top: 0.5rem; }
.cp-pre { display: flex; justify-content: space-between; align-items: center; gap: 1rem; color: var(--muted); position: relative; }
.cp-change summary { border: 1px solid var(--line); border-radius: 999px; padding: 0.35rem 0.85rem; color: var(--ink); }
.cp-acts { display: flex; align-items: center; gap: 0.6rem; flex: none; }
.cp-lang { border: 1px solid var(--line); border-radius: 999px; padding: 0.35rem 0.85rem; color: var(--ink); font-size: 0.92rem; }
.cp-change summary::after { content: " ▾"; color: var(--muted); }
.cp-change[open] .cty-list { position: absolute; right: 0; top: calc(100% + 6px); z-index: 30; width: min(40rem, calc(100vw - 32px));
  box-shadow: 0 10px 24px rgba(0, 0, 0, 0.35); }
.cp-head h1 { display: flex; align-items: center; gap: 0.7rem; margin: 0; font: 700 clamp(2.2rem, 9vw, 3.2rem)/1.05 var(--f-display); letter-spacing: -0.01em; }
.cp-head h1 .flag { font-size: 0.85em; }
.cp-panel { background: var(--surface); border: 1px solid var(--line); border-radius: 18px; padding: 1.1rem 1rem 0.9rem; }
.cp-h { display: none; }  /* the page header names the country; downloads carry it in the image */
.cp-h small { display: block; font: 400 1rem var(--f-body); color: var(--muted); margin-top: 0.2rem; }
.dl-capturing .cp-h { display: block; font: 600 1.2rem/1.25 var(--f-display); margin: 0 0 1rem; }
.dl-capturing .cp-h .cp-dl { display: block; font-size: 2.3rem !important; line-height: 1.1; }
/* the page is calmer than the square download (v171, user's request): .cp-sq shows in the square only, .cp-pg on the page only */
.cp-panel:not(.dl-sq) .cp-sq, .cp-panel:not(.dl-sq) .cp-lab .k, .dl-sq .cp-pg { display: none; }
.cp-panel:not(.dl-sq) .cp-b + .cp-b { border-top: 1px solid var(--line); padding-top: 1.6rem; }
.cp-l small { font: 400 0.9rem var(--f-body); color: var(--muted); }
.cp-grid { display: grid; gap: 1.6rem; }
.cp-b { display: flex; flex-direction: column; gap: 0.25rem; min-width: 0; }
.cp-l { font: 600 1.1rem/1.2 var(--f-display); color: var(--ink); letter-spacing: -0.005em; }
.cp-big { font: 700 2.5rem/1 var(--f-display); margin: 0.1rem 0; font-variant-numeric: tabular-nums; }
.cp-t { font-size: 0.95rem; }
.cp-rg { color: var(--muted); white-space: nowrap; }
.cp-panel { position: relative; }
.cp-panel > .dl { position: absolute; right: 1rem; top: 1rem; margin: 0; }
.cp-r { font-size: 0.86rem; color: var(--muted); }
.cp-none { color: var(--muted); }
.cp-hc { position: relative; margin-top: 0.9rem; }
.cp-bar i { cursor: pointer; }
.cp-hc.open .cp-bar i:not(.on) { opacity: 0.35; }
.cp-lab { background: none; border: 0; padding: 0; color: inherit; font-family: var(--f-body); cursor: pointer; }
.cp-lab u { text-decoration: underline dotted rgba(233, 239, 233, 0.55); text-underline-offset: 3px; }
.cp-lab[aria-expanded="true"] u { color: var(--ink); text-decoration-style: solid; }
.cp-tap { font-size: 0.82rem; color: var(--faint); margin-top: 0.5rem; }
.cp-tip { position: absolute; z-index: 6; width: min(17.5rem, 100%); padding: 0.7rem 0.85rem; background: #0d2820; border: 1px solid var(--line);
  border-radius: 12px; box-shadow: 0 8px 26px rgba(0, 0, 0, 0.45); font-size: 0.95rem; line-height: 1.4; color: var(--ink); }
.cp-tip[hidden] { display: none; }
.cp-tip strong { display: flex; align-items: center; gap: 0.5rem; font: 600 1.05rem/1.2 var(--f-display); }
.cp-tip strong i { width: 0.7rem; height: 0.7rem; border-radius: 3px; flex: none; }
.cp-tip p { margin: 0.35rem 0 0.5rem; }
.cp-tip .r { display: flex; justify-content: space-between; gap: 0.8rem; color: var(--muted); }
.cp-tip .r b { color: var(--ink); font-weight: 600; font-variant-numeric: tabular-nums; }
.cp-tip small { display: block; margin-top: 0.45rem; color: var(--muted); font-size: 0.8rem; }
.dl-sq .cp-tap, .dl-capturing .cp-tap { display: none; } .dl-sq .cp-lab u, .dl-capturing .cp-lab u { text-decoration: none; }
.cp-bar { display: flex; gap: 1.5px; height: 28px; border-radius: 5px; overflow: hidden; box-shadow: 0 0 0 1px rgba(233, 239, 233, 0.2); }
.cp-hc > svg { display: block; width: 100%; height: 22px; overflow: visible; }
.cp-labs { position: relative; height: 4.6rem; }
.cp-lab { position: absolute; top: 0; transform: translateX(-50%); text-align: center; font-size: 0.78rem; line-height: 1.3; white-space: nowrap; }
.cp-hc.tight .cp-lab { font-size: 0.7rem; }
.cp-panel:not(.dl-sq) .cp-hc.tight .cp-lab { font-size: 0.76rem; } .cp-panel:not(.dl-sq) .cp-hc.tight .nm em { display: block; }
@media (max-width: 380px) { .cp-panel:not(.dl-sq) .cp-hc.tight .cp-lab b { font-size: 0.82rem; } }
.cp-lab .nm { display: block; color: var(--muted); }
.cp-lab .nm em { font-style: normal; opacity: 0.85; }
.cp-lab b { display: block; font: 600 1.05rem var(--f-body); font-variant-numeric: tabular-nums; color: var(--ink); }
.cp-lab .k { display: flex; align-items: center; justify-content: center; gap: 4px; margin-top: 0.15rem; color: var(--muted); font-size: 0.84rem; font-variant-numeric: tabular-nums; }
.ki { width: 7px; height: 10.5px; fill: var(--muted); flex: none; display: inline-block; vertical-align: -1px; }
.cp-k { font-size: 0.88rem; color: var(--muted); margin-top: 0.7rem; }
.cp-k .ki { margin-right: 6px; }
.cp-k b { color: var(--ink); font-weight: 600; }
.cp-pbar { position: relative; height: 24px; border-radius: 6px; border: 1.5px dashed rgba(233, 239, 233, 0.45); margin-top: 0.7rem; overflow: hidden; }
.cp-pbar i { position: absolute; left: 0; top: 0; bottom: 0; background: rgba(233, 239, 233, 0.85); border-radius: 4px 0 0 4px; }
.cp-pl { display: flex; justify-content: space-between; gap: 10px; font-size: 0.86rem; margin-top: 0.3rem; }
.cp-pl span:last-child { color: var(--muted); text-align: right; }
.cp-hb { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: 0.3rem 0.6rem; align-items: center; margin-top: 0.6rem; font-size: 0.9rem; }
.cp-hb .bar { height: 14px; border-radius: 4px; }
.cp-hb .lab { grid-column: 1 / -1; color: var(--muted); font-size: 0.84rem; margin-bottom: -0.15rem; }
.cp-hb .num { text-align: right; font-variant-numeric: tabular-nums; }
.cp-euler-sm { margin-top: 0.7rem; max-width: 15rem; }
.dl-sq .cp-euler-sm { max-width: 13rem; }
.cp-b .cp-leg { margin-top: 0.3rem; font-size: 0.92rem; }
.dl-sq .cp-lab { font-size: 0.86rem; }
.dl-sq .cp-hc.tight .cp-lab { font-size: 0.78rem; }
.dl-sq .cp-k, .dl-sq .cp-pl, .dl-sq .cp-hb { font-size: 0.98rem; }
/* The square image: two by two, larger type */
.dl-sq .cp-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 1.6rem 2.2rem; }
.dl-sq .cp-big { font-size: 3rem; }
.dl-sq .cp-t { font-size: 1.05rem; }
.dl-sq .cp-r { font-size: 0.98rem; }
.dl-sq .cp-l { font-size: 1.6rem; }
.dl-sq .cp-panel, .dl-sq.cp-panel { border: 0; background: none; }
.cp-sec { display: grid; gap: 0.8rem; background: var(--surface); border: 1px solid var(--line); border-radius: 18px; padding: 1.1rem 1rem 0.9rem; }
.cp-sec h2 { font: 600 1.35rem/1.2 var(--f-display); margin: 0; }
.cp-eu-t { margin: 0 0 0.2rem; justify-self: start; }
.cp-eu { display: grid; gap: 0.8rem; }
.cp-eu[hidden] { display: none; }
.cp-unit { margin: 0; font-size: 0.9rem; color: var(--muted); }
.cp-euler { width: 100%; max-width: 30rem; height: auto; justify-self: center; }
.cp-euler text { font: 600 11px var(--f-body); }
.cp-leg { display: grid; grid-template-columns: 14px 1fr auto; align-items: center; gap: 0.5rem 0.7rem; font-size: 0.98rem; }
.cp-leg i { width: 12px; height: 12px; border-radius: 3px; }
.cp-leg b { font-weight: 600; font-variant-numeric: tabular-nums; text-align: right; }
.cp-note { margin: 0.3rem 0 0; font-size: 0.95rem; color: var(--muted); }
.cp-frag { display: block; min-width: 0; }
.cp-cards h2 { font: 600 1.35rem/1.2 var(--f-display); margin: 0 0 0.8rem; }
.cp-cav { background: var(--surface); border: 1px solid var(--line); border-radius: 14px; padding: 0.8rem 1rem; font-size: 0.95rem; }
.cp-cav summary { cursor: pointer; font-weight: 600; }
.cp-cav ul { margin: 0.6rem 0 0; padding-left: 1.1rem; color: #c9d6cf; display: grid; gap: 0.35rem; }
"""
STYLE = STYLE.replace("</style>", COUNTRY_CSS + "</style>", 1)


IMG_BASE, PAGE_BASE = RAW, ""
os.makedirs("docs", exist_ok=True)
open("docs/index.html", "w").write(document(FULL_TITLE, body(), "", None, SITE_LD))
pages = {"index.html"}
for s in sections:
    open(f"docs/{s['id']}.html", "w").write(document(f"{s['title']} · {FULL_TITLE}", topic_body(s), f"{s['id']}.html",
                                                    short_desc(plain(s)), topic_ld(s)))
    pages.add(f"{s['id']}.html")
    for old in s.get("old_ids", []):  # earlier addresses of this page; keeps ?query and #part (docs/vercel.json redirects too)
        target = f"{s['id']}.html"
        open(f"docs/{old}.html", "w").write(
            f'<!doctype html><meta charset="utf-8"><title>{e(s["title"])}</title>'
            f'<script>location.replace("{target}" + location.search + location.hash)</script>'
            f'<meta http-equiv="refresh" content="1; url={target}"><link rel="canonical" href="{SITE + target}">'
            f'<p>Moved to <a href="{target}">{e(s["title"])}</a>.</p>\n')
        pages.add(f"{old}.html")
    for sub in s.get("subsections", []):  # old topic pages of what is now a subsection
        target = f"{s['id']}.html#{sub['id']}"
        open(f"docs/{sub['id']}.html", "w").write(
            f'<!doctype html><meta charset="utf-8"><title>{e(sub["title"])}</title>'
            f'<meta http-equiv="refresh" content="0; url={target}"><link rel="canonical" href="{target}">'
            f'<p>Moved to <a href="{target}">{e(s["title"])}</a>.</p>\n')
        pages.add(f"{sub['id']}.html")
# Country pages: the 120-disease (US: NIH funding), ME/CFS-by-country and R&D fragments as on their topic pages (overview cut), each
# opened on the country through window.PAGE_COUNTRY.
CFRAG = {sid: interactive_html(SEC[sid], full=False) for sid in ("research-vs-burden", "nih-funding") if sid in SEC}
ALT_LANG = "".join(f'\n<link rel="alternate" hreflang="{h}" href="{SITE}{p}">' for h, p in
                   (("en", "country-nl.html"), ("nl", "country-nl-nl.html")))
for r in COUNTRIES:
    path = f"country-{r['iso2'].lower()}.html"
    page = document(f"ME/CFS in {r['name_in']} · {FULL_TITLE}", country_body(r), path, country_desc(r),
                    {"@type": "WebPage", "name": f"ME/CFS in {r['name_in']}", "description": country_desc(r),
                     "url": SITE + path, "author": PERSON})
    if r["iso2"] == "NL":
        page = page.replace("\n</head>", ALT_LANG + "\n</head>", 1)
        # the Dutch copy: same body, translated by country/dutch.py
        desc = (f"Ongeveer {rnd_people(r['me_cases'])} mensen in Nederland hebben ME/CVS ({pct_txt(r['me_pct_of_people'])}) en "
                f"{rnd_people(r['lc_cases'])} hebben Long Covid. Schattingen, wetenschappelijke artikelen en onderzoeksgeld.")
        desc, nl_path = dutch.numbers(desc), "country-nl-nl.html"
        nl, missing = dutch.translate(
            document(f"ME/CVS in Nederland · {FULL_TITLE}", country_body(r, in_dutch=True).replace(LANG_LINK, LANG_BACK), nl_path, desc,
                     {"@type": "WebPage", "name": "ME/CVS in Nederland", "description": desc, "inLanguage": "nl",
                      "url": SITE + nl_path, "author": PERSON}).replace("\n</head>", ALT_LANG + "\n</head>", 1))
        open(f"docs/{nl_path}", "w").write(nl)
        pages.add(nl_path)
        missing += dutch.new_names(json.load(open("expanded/burden_interactive_2021-2025.json"))["rows"])
        for t in missing:
            print(f"Dutch page: no translation used for {t!r}; update country/dutch.py")
    open(f"docs/{path}", "w").write(page)
    pages.add(path)
if COUNTRIES:
    open("docs/mycountry.html", "w").write(document(f"ME/CFS in your country · {FULL_TITLE}", mycountry_body(), "mycountry",
                                                    "ME/CFS and long COVID in your country: how many people have it, how much research there is, and how much money goes to it."))
    pages.add("mycountry.html")
# Shown by Vercel for an address that doesn't exist; links are absolute because it can show at any depth.
open("docs/404.html", "w").write(
    re.sub(r'\n<link rel="canonical"[^>]*>\n<meta property="og:url"[^>]*>', '\n<meta name="robots" content="noindex">',
           document(f"Page not found · {FULL_TITLE}", mycountry_body()
                    .replace('href="index.html"', 'href="/"')
                    .replace("<h1>ME/CFS in your country</h1>", "<h1>Page not found</h1>")
                    .split('<p class="mc-msg"')[0]
                    + '<p>This page doesn\'t exist, or has moved. <a href="/">See all topics →</a></p>\n</main>\n', "404.html")))
pages.add("404.html")
for old in glob.glob("docs/*.html"):  # pages of removed or hidden sections
    if os.path.basename(old) not in pages:
        os.remove(old)
open("docs/.nojekyll", "w").close()
# For search engines: the overview and topic pages (not the redirect stubs). robots.txt only counts at the root
# of a domain, so it starts to matter once the site has its own domain; the sitemap can be sent to Search Console now.
urls = [SITE] + [SITE + f"{s['id']}.html" for s in sections] + [SITE + f"country-{r['iso2'].lower()}.html" for r in COUNTRIES]
urls.append(SITE + "country-nl-nl.html")
open("docs/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{e(u)}</loc><lastmod>{built}</lastmod></url>\n" for u in urls) + "</urlset>\n")
open("docs/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")
open("docs/llms.txt", "w", encoding="utf-8").write(spell(llms_txt()))
if "--fragment" in sys.argv:
    IMG_BASE, PAGE_BASE = "", SITE
    out = sys.argv[sys.argv.index("--fragment") + 1]
    open(out, "w").write(spell(f"{HEAD}\n{STYLE}\n{body()}\n"))


# ---------- README section ----------
def md_section(s, sub_of=None):
    if sub_of:
        lines = [f"#### {s['title']}", "", *intro_md(s), f"Page: {SITE}{sub_of['id']}.html#{s['id']}", ""]
    else:
        lines = [f"### {s['title']}", "", *intro_md(s), f"Page: {SITE}{s['id']}.html", ""]
    charts = [c for c in s.get("charts", []) if not c.get("old")]
    if charts:
        lines.append(" ".join(f'<a href="{c["file"]}"><img src="{c["file"]}" width="260" alt="{c["title"]}"></a>'
                              for c in charts))
        for c in charts:
            for t in toggles(c):
                lines.append(f'\n{c["title"]}, {t["label"].lower()}: [`{t["file"]}`]({t["file"]})')
        lines.append("")
    data = [d for d in s.get("data", []) if not d.get("old") and not d.get("hidden")]
    if data:
        lines += ["| File | What it is | Rows |", "|---|---|---|"]
        for d in data:
            f = d["files"][0] if len(d["files"]) == 1 else d["file"]
            rows = f"{d['rows']:,}" if d["rows"] is not None else ""
            lines.append(f"| [`{f}`]({d['files'][0] if len(d['files']) == 1 else os.path.dirname(f)}) | {d['about']} | {rows} |")
        lines.append("")
    notes = ", ".join(f"[`{r}`]({r})" for r in [s["readme"], *s.get("extra_readmes", [])])
    lines += [f"Notes: {notes}", ""]
    for sub in s.get("subsections", []):
        lines.append(md_section(sub, sub_of=s))
    return "\n".join(lines)


START, END = "<!-- catalog:start -->", "<!-- catalog:end -->"
readme = open("README.md").read()
if START not in readme or END not in readme:
    sys.exit("README.md needs the catalog:start and catalog:end markers.")
gen = (f"{START}\n<!-- Made by tools/build_catalog.py from catalog.json. Do not edit by hand. -->\n\n"
       + "\n".join(md_section(s) for s in sections) + END)
head, rest = readme.split(START, 1)
open("README.md", "w").write(spell(head + gen + rest.split(END, 1)[1]))

print(f"Wrote docs/index.html, {len(sections)} topic pages and README.md: {n_charts} charts, {n_data} data files, page v{version}.")
