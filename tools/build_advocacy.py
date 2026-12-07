"""Build the advocacy pages (docs/advocacy/): campaign write-ups, lessons across campaigns, and a submit page.

Content lives in advocacy/:
  site.json                    site address, Tally form id, themes, timeline phases, the cross-campaign summary
  entries/<slug>.json          one campaign: facts, goals and outcomes, what happened, lessons, timeline, links
  entries/<slug>.<lang>.md     the full write-up, one file per language (a small Markdown subset, see md_html)

The pages are served at advocacy.howtosolveadisease.org (docs/vercel.json routes that host to /advocacy/) and
also at data.howtosolveadisease.org/advocacy/; canonical tags name the advocacy address.
tools/build_catalog.py runs this script at the end of every build. On its own:  python3 -I tools/build_advocacy.py
"""
import datetime, glob, html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CAT = json.load(open("catalog.json"))
ADV = json.load(open("advocacy/site.json"))
SITE, DATA_SITE, BLOG = ADV["site"], CAT["site"], CAT["blog"]
PUB, AUTHOR = CAT["subtitle"], CAT["author"]
VERSION = CAT["page_version"]
BUILT = datetime.date.today().isoformat()
OUT = "docs/advocacy"
THEMES = dict(ADV["themes"])
PHASES = dict(ADV["phases"])
e = html.escape


# ---------- content ----------
def load_entries(pending=False):
    """Entries in advocacy/entries/; with pending=True also those in advocacy/pending/ (git-ignored: entries that wait
    for the organisers' permission; built only into a local preview with --pending OUTDIR, never into docs/)."""
    out = []
    files = glob.glob("advocacy/entries/*.json") + (glob.glob("advocacy/pending/*.json") if pending else [])
    for f in sorted(files):
        slug = os.path.basename(f)[:-5]
        en = json.load(open(f))
        en["slug"] = slug
        en["pending"] = "/pending/" in f
        en["texts"] = {lang: open(p).read() for lang in en.get("text", {})
                       for p in [f"{os.path.dirname(f)}/{slug}.{lang}.md"] if os.path.exists(p)}
        out.append(en)
    return sorted(out, key=lambda x: x["date"], reverse=True)


def inline(t):
    """**bold**, *italic*, [text](url); the text is escaped first."""
    t = e(t, quote=False)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{e(m.group(2))}" target="_blank" rel="noopener">{m.group(1)}</a>', t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<i>\1</i>", t)


def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def md_html(md, prefix):
    """A small Markdown subset: ## and ### headings (shown one level lower, under the page's own h2), numbered and
    dashed lists nested by indentation (nested numbered lists show as a, b, c), paragraphs. Returns (html, toc)."""
    out, toc, stack, para = [], [], [], []   # stack: (indent, tag) of open lists

    def close_lists(to=-1):
        while stack and stack[-1][0] > to:
            out.append(f"</li></{stack.pop()[1]}>")

    def flush():
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para.clear()

    for line in md.splitlines():
        if not line.strip():
            flush()
            continue
        m = re.match(r"^(#{2,4}) (.+)$", line)
        if m:
            flush(); close_lists()
            level = len(m.group(1)) + 1
            hid = f"{prefix}-{slugify(m.group(2))}"
            while hid in (h for h, _, _ in toc):
                hid += "-2"
            toc.append((hid, level, m.group(2)))
            out.append(f'<h{level} id="{hid}">{inline(m.group(2))}</h{level}>')
            continue
        m = re.match(r"^( *)(\d+\.|-) (.+)$", line)
        if m:
            flush()
            ind, tag = len(m.group(1)), ("ul" if m.group(2) == "-" else "ol")
            if stack and stack[-1][0] == ind:
                out.append("</li>")
            elif stack and stack[-1][0] > ind:
                close_lists(ind)
                out.append("</li>")
            if not stack or stack[-1][0] < ind:
                stack.append((ind, tag))
                out.append(f"<{tag}>")
            out.append(f"<li>{inline(m.group(3))}")
            continue
        if stack:   # a continuation line inside a list item
            out.append(" " + inline(line.strip()))
        else:
            para.append(line.strip())
    flush(); close_lists()
    return "\n".join(out), toc


# ---------- page parts ----------
STYLE = """<style>
:root { --bg: #0e2a22; --surface: rgba(255,255,255,0.045); --raise: rgba(255,255,255,0.09); --line: rgba(255,255,255,0.11);
  --ink: #e9efe9; --muted: #a7bdb2; --faint: #7e978b; --mint: #9fd8b5; --peach: #f2b880; --blue: #7fb2f0;
  --f-display: "Inter Tight", "Inter", system-ui, sans-serif; --f-body: "Inter", system-ui, -apple-system, "Segoe UI", sans-serif;
  --f-mono: "IBM Plex Mono", ui-monospace, Menlo, monospace; color-scheme: dark; }
* { box-sizing: border-box; }
html { background: #0b231c; scroll-behavior: smooth; scroll-padding-top: 1rem; }
@media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
body { margin: 0; background: radial-gradient(120% 80% at 10% 0%, #1f4d3e 0%, #12342a 38%, #0e2a22 62%, #0b231c 100%) fixed;
  color: var(--ink); font: 400 17px/1.6 var(--f-body); -webkit-font-smoothing: antialiased; }
a { color: var(--mint); text-decoration: none; }
a:hover { text-decoration: underline; text-underline-offset: 3px; }
a:focus-visible, button:focus-visible, summary:focus-visible { outline: 2px solid var(--peach); outline-offset: 3px; border-radius: 4px; }
.wrap { max-width: 46rem; margin: 0 auto; padding-left: max(18px, env(safe-area-inset-left, 0px)); padding-right: max(18px, env(safe-area-inset-right, 0px)); }
.wide { max-width: 60rem; }
.top { padding-top: 2.6rem; }
.top h1.brand { font: 700 clamp(3rem, 15vw, 5.2rem)/1 var(--f-display); letter-spacing: -0.02em; margin: 0; }
.kicker { margin: 0.8rem 0 0; font: 600 clamp(1.3rem, 5vw, 1.7rem)/1.2 var(--f-display); color: var(--mint); }
.kicker a { color: inherit; border-bottom: 2px solid rgba(159,216,181,0.35); }
.kicker a:hover { text-decoration: none; border-bottom-color: var(--mint); }
.kicker span { color: var(--peach); }
.tagline { color: var(--muted); font-size: 1.1rem; margin: 0.8rem 0 0; max-width: 38ch; text-wrap: balance; }
.byline { margin: 0.9rem 0 0; font-size: 0.95rem; color: var(--muted); }
.top-row { display: flex; justify-content: space-between; align-items: baseline; gap: 1rem; font-size: 0.95rem; font-weight: 600; }
.site-sm { margin: 0.5rem 0 0; font: 600 1.05rem var(--f-display); color: var(--ink); }
.site-sm a { color: var(--muted); font: 500 0.95rem var(--f-body); margin-left: 0.3rem; }
nav.sub { display: flex; flex-wrap: wrap; gap: 0.5rem; margin: 1.4rem 0 0; padding-bottom: 1.2rem; border-bottom: 1px solid var(--line); }
nav.sub a { padding: 0.42rem 0.9rem; border-radius: 999px; font: 500 0.95rem/1.2 var(--f-body); color: var(--ink);
  box-shadow: inset 0 0 0 1px var(--line); }
nav.sub a:hover { text-decoration: none; box-shadow: inset 0 0 0 1px var(--mint); }
nav.sub a[aria-current] { background: rgba(159,216,181,0.14); box-shadow: inset 0 0 0 1.5px var(--mint); }
nav.sub a.out { color: var(--muted); margin-left: auto; }
@media (max-width: 520px) { nav.sub a.out { margin-left: 0; } }
main { padding-block: 1.6rem 2.5rem; }
h1.page { font: 700 clamp(2rem, 8vw, 2.8rem)/1.08 var(--f-display); letter-spacing: -0.015em; margin: 0.4rem 0 0; text-wrap: balance; }
h2 { font: 650 1.55rem/1.2 var(--f-display); margin: 2.6rem 0 0.8rem; letter-spacing: -0.01em; }
h3 { font: 650 1.22rem/1.3 var(--f-display); margin: 2rem 0 0.5rem; }
h4 { font: 600 1.05rem/1.35 var(--f-body); margin: 1.5rem 0 0.4rem; color: var(--ink); }
.meta { color: var(--muted); margin: 0.6rem 0 0; font-size: 1rem; }
.by { color: var(--faint); font-size: 0.92rem; margin: 0.25rem 0 0; }
.lede { font-size: 1.12rem; color: var(--ink); margin: 1.2rem 0 0; }
.note { color: var(--muted); font-size: 0.95rem; }
.draft { margin: 1.1rem 0 0; padding: 0.6rem 0.9rem; border-radius: 10px; font-size: 0.95rem; color: var(--peach);
  background: rgba(242,184,128,0.09); box-shadow: inset 0 0 0 1px rgba(242,184,128,0.35); }
.chip { display: inline-block; padding: 0.12rem 0.6rem; border-radius: 999px; font: 500 0.82rem/1.5 var(--f-body);
  color: var(--muted); box-shadow: inset 0 0 0 1px var(--line); }
.chip.s-achieved { color: var(--mint); box-shadow: inset 0 0 0 1px rgba(159,216,181,0.6); }
.chip.s-partly, .chip.s-early { color: var(--blue); box-shadow: inset 0 0 0 1px rgba(127,178,240,0.55); }
.chip.s-not { color: var(--peach); box-shadow: inset 0 0 0 1px rgba(242,184,128,0.6); }
a.chip:hover { text-decoration: none; color: var(--ink); }
/* campaign cards on the hub */
.cards { display: grid; gap: 1rem; margin-top: 1.2rem; }
.card { display: block; padding: 1.1rem 1.2rem 1.15rem; border-radius: 14px; background: var(--surface); color: var(--ink);
  box-shadow: inset 0 0 0 1px var(--line); transition: background 0.15s; }
a.card:hover { text-decoration: none; background: var(--raise); }
.card h3 { margin: 0.35rem 0 0; font-size: 1.3rem; }
.card .meta { font-size: 0.93rem; margin-top: 0.15rem; }
.card p.sum { margin: 0.6rem 0 0; color: var(--muted); font-size: 0.98rem; display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden; }
.card .row { display: flex; flex-wrap: wrap; gap: 0.4rem; align-items: center; }
.card .go { display: inline-block; margin-top: 0.7rem; color: var(--mint); font-weight: 600; font-size: 0.95rem; }
.ctas { display: flex; flex-wrap: wrap; gap: 0.7rem; margin-top: 1.4rem; }
.btn { display: inline-flex; align-items: center; gap: 0.4rem; padding: 0.6rem 1.05rem; border-radius: 999px; font: 600 0.98rem/1 var(--f-body);
  color: var(--mint); box-shadow: inset 0 0 0 1.5px rgba(159,216,181,0.7); }
.btn:hover { text-decoration: none; background: rgba(159,216,181,0.12); }
.btn.solid { background: var(--mint); color: #0e2a22; box-shadow: none; }
.btn.solid:hover { background: #b5e4c6; }
/* facts */
.facts { display: grid; grid-template-columns: repeat(auto-fill, minmax(9.5rem, 1fr)); gap: 0.7rem; margin-top: 1.4rem; }
.fact { padding: 0.75rem 0.9rem; border-radius: 12px; background: var(--surface); box-shadow: inset 0 0 0 1px var(--line); }
.fact .k { font-size: 0.85rem; color: var(--muted); }
.fact .v { font: 700 1.45rem/1.15 var(--f-display); margin-top: 0.15rem; overflow-wrap: anywhere; }
.fact .d { font-size: 0.82rem; color: var(--faint); margin-top: 0.15rem; line-height: 1.35; }
.goal { padding: 0.95rem 1.1rem; border-radius: 12px; background: var(--surface); box-shadow: inset 0 0 0 1px var(--line); margin-top: 0.7rem; }
.goal h3 { margin: 0 0 0.45rem; font-size: 1.12rem; }
.goal p { margin: 0.45rem 0 0; font-size: 0.97rem; }
.goal p b { color: var(--muted); font-weight: 600; }
.goal .empty { color: var(--faint); font-style: italic; }
ul.plain { padding-left: 1.2rem; margin: 0.4rem 0 0; }
ul.plain li { margin: 0.35rem 0; }
ul.plain li::marker { color: var(--mint); }
/* full text */
.switch { display: inline-flex; gap: 0.25rem; padding: 0.25rem; border-radius: 999px; box-shadow: inset 0 0 0 1px var(--line); margin: 0.2rem 0 0.4rem; flex-wrap: wrap; }
.switch button { font: 500 0.92rem/1.2 var(--f-body); color: var(--muted); background: none; border: 0; border-radius: 999px; padding: 0.42rem 0.85rem; cursor: pointer; }
.switch button[aria-pressed="true"] { background: rgba(159,216,181,0.16); color: var(--ink); box-shadow: inset 0 0 0 1.5px var(--mint); }
.fulltext { margin-top: 0.6rem; }
.fulltext[hidden] { display: none; }
.fulltext h3 { margin-top: 2.2rem; padding-top: 0.6rem; border-top: 1px solid var(--line); }
.fulltext ol, .fulltext ul { padding-left: 1.5rem; }
.fulltext li { margin: 0.45rem 0; }
.fulltext ol ol { list-style: lower-alpha; margin: 0.3rem 0; }
.fulltext li::marker { color: var(--muted); }
.fulltext b { font-weight: 600; color: #fff; }
details.jump { margin: 0.6rem 0 0; font-size: 0.95rem; }
details.jump summary { cursor: pointer; color: var(--muted); }
details.jump ol { margin: 0.5rem 0 0; padding-left: 1.2rem; columns: 2 14rem; }
details.jump li { margin: 0.2rem 0; break-inside: avoid; }
.tr-note { font-size: 0.88rem; color: var(--faint); margin: 0.2rem 0 0; }
/* lessons page */
.synth-wrap { counter-reset: s; }
.synth-wrap h3 { margin: 1.6rem 0 0; }
.synth-wrap > .note { margin: 0.2rem 0 0; }
.synth { list-style: none; padding: 0; margin: 0.6rem 0 0; }
.synth li { position: relative; padding: 0.85rem 1rem 0.85rem 3.1rem; margin-top: 0.6rem; border-radius: 12px; background: var(--surface);
  box-shadow: inset 0 0 0 1px var(--line); counter-increment: s; font-size: 1.04rem; }
.synth li::before { content: counter(s); position: absolute; left: 1rem; top: 0.8rem; font: 700 1.25rem/1.3 var(--f-display); color: var(--peach); }
.src { display: flex; flex-wrap: wrap; gap: 0.35rem; margin-top: 0.4rem; }
.tl { position: relative; margin: 1.2rem 0 0; padding-left: 1.6rem; }
.tl::before { content: ""; position: absolute; left: 0.42rem; top: 0.4rem; bottom: 0.4rem; width: 2px; background: rgba(159,216,181,0.3); border-radius: 2px; }
.tl section { position: relative; padding-bottom: 1.1rem; }
.tl section::before { content: ""; position: absolute; left: -1.6rem; top: 0.42rem; width: 0.95rem; height: 0.95rem; border-radius: 50%;
  background: var(--bg); box-shadow: inset 0 0 0 2.5px var(--mint); }
.tl h3 { margin: 0; font-size: 1.08rem; color: var(--mint); }
.tl ul { margin: 0.3rem 0 0; padding-left: 1.1rem; }
.tl li { margin: 0.3rem 0; }
.tl p.ms { margin: 0.15rem 0 0; }
.tl p.ms b { font-weight: 600; }
.theme { margin-top: 1.4rem; }
.theme h3 { display: flex; flex-wrap: wrap; align-items: baseline; gap: 0.3rem 0.7rem; margin: 0; }
.theme h3 .n { font: 400 0.88rem var(--f-body); color: var(--faint); }
.theme ul { margin: 0.4rem 0 0; padding-left: 1.2rem; }
.theme li { margin: 0.45rem 0; }
.theme li .chip { margin-left: 0.3rem; font-size: 0.76rem; vertical-align: 1px; }
/* submit page */
.steps { counter-reset: q; list-style: none; padding: 0; margin: 0.8rem 0 0; }
.steps li { counter-increment: q; position: relative; padding-left: 2.2rem; margin: 0.65rem 0; }
.steps li::before { content: counter(q); position: absolute; left: 0; top: 0.05rem; width: 1.55rem; height: 1.55rem; border-radius: 50%;
  display: grid; place-items: center; font: 600 0.85rem var(--f-body); color: var(--bg); background: var(--mint); }
.steps li span { display: block; color: var(--faint); font-size: 0.92rem; }
.formbox { margin-top: 1rem; padding: 1.1rem 1.2rem; border-radius: 14px; background: var(--surface); box-shadow: inset 0 0 0 1px var(--line); }
.formbox iframe { display: block; width: 100%; border: 0; min-height: 520px; }
footer { border-top: 1px solid var(--line); padding-block: 1.4rem 2.6rem; color: var(--muted); font-size: 0.92rem;
  display: flex; flex-wrap: wrap; gap: 0.6rem 1.5rem; justify-content: space-between; }
footer p { flex-basis: 100%; margin: 0; max-width: 42rem; }
footer .ver { color: var(--faint); font: 400 0.78rem var(--f-mono); }
</style>"""

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Inter+Tight:wght@600;650;700&family=IBM+Plex+Mono&display=swap">')
ANALYTICS = ('<script>window.va=window.va||function(){(window.vaq=window.vaq||[]).push(arguments)};</script>\n'
             '<script defer src="/_vercel/insights/script.js"></script>')
OLD_HOST = CAT["repo"].split("/")[0] + ".github.io"
MOVE_JS = (f'<script>if(location.hostname==="{OLD_HOST}")location.replace("{SITE}"+location.pathname.replace(/^\\/'
           f'{CAT["repo"].split("/")[1]}\\/advocacy\\/?/,"")+location.search+location.hash);</script>')
SWITCH_JS = """<script>
document.querySelectorAll('.switch').forEach(sw => sw.addEventListener('click', ev => {
  const b = ev.target.closest('button'); if (!b) return;
  sw.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
  document.querySelectorAll('[data-lang]').forEach(el => el.hidden = el.dataset.lang !== b.dataset.show);
  try { localStorage.setItem('adv-lang', b.dataset.show); } catch (_) {}
}));
try { const l = localStorage.getItem('adv-lang'); const b = l && document.querySelector('.switch button[data-show="' + l + '"]'); if (b) b.click(); } catch (_) {}
</script>"""


def full_title(t):
    return f"{t} · {ADV['title']} · {PUB}" if t else f"{ADV['title']} · {PUB}"


def document(title, path, desc, body, ld=None, script=""):
    url = SITE + path
    ld_tag = f'\n<script type="application/ld+json">{json.dumps({"@context": "https://schema.org", **ld}, ensure_ascii=False).replace("</", "<\\/")}</script>' if ld else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{MOVE_JS}
<title>{e(full_title(title))}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(ADV['title'] + ' · ' + PUB)}">
<meta property="og:title" content="{e(title or ADV['title'] + ' · ' + PUB)}">
<meta property="og:description" content="{e(desc)}">
<meta name="twitter:card" content="summary">
<link rel="canonical" href="{e(url)}">
<meta property="og:url" content="{e(url)}">{ld_tag}
{FONTS}
{ANALYTICS}
{STYLE}
</head>
<body>
{body}
{script}
</body>
</html>
"""


PERSON = {"@type": "Person", "name": AUTHOR["name"], "url": BLOG, "sameAs": [BLOG] + [l["url"] for l in AUTHOR["links"]]}


def ext(href, text):
    return f'<a href="{e(href)}" target="_blank" rel="noopener">{text}</a>'


def nav(current):
    items = [("index.html", "Campaigns"), ("lessons.html", "Lessons"), ("submit.html", "Share yours")]
    links = "".join(f'<a href="{h}"{" aria-current=\"page\"" if h == current else ""}>{t}</a>' for h, t in items)
    return f'<nav class="sub" aria-label="Advocacy pages">{links}<a class="out" href="{e(DATA_SITE)}">Data &amp; Graphs →</a></nav>'


def pub_html():
    main, q = (PUB[:-1], "?") if PUB.endswith("?") else (PUB, "")
    return f"{e(main)}<span>{q}</span>"


def header(current, big=False):
    if big:
        return f"""<div class="wrap wide top">
  <h1 class="brand">{e(ADV['title'])}</h1>
  <p class="kicker"><a href="{e(BLOG)}">{pub_html()}</a></p>
  <p class="tagline">{e(ADV['tagline'])}</p>
  <p class="byline">Curated by {e(AUTHOR['name'])} · {" · ".join(ext(l["url"], e(l["label"])) for l in AUTHOR["links"])}</p>
  {nav(current)}
</div>"""
    return f"""<div class="wrap wide top">
  <div class="top-row"><a href="index.html">← All campaigns</a><a href="{e(BLOG)}">Blog →</a></div>
  <p class="site-sm">{e(ADV['title'])} <a href="{e(BLOG)}">{e(PUB)}</a></p>
  {nav(current)}
</div>"""


def footer():
    return f"""<footer class="wrap wide">
  <p>Write-ups are by the organisers named on each page and shared with their permission. Summaries, lessons and
  translations here are {ext("https://creativecommons.org/licenses/by/4.0/", "CC BY 4.0")}: share them with credit to
  &ldquo;{e(AUTHOR['name'])} · {e(PUB)}&rdquo; and the organisers. Nothing here is legal advice; rules differ by country and city.</p>
  <span><a href="{e(DATA_SITE)}">Data &amp; Graphs</a> · Blog: <a href="{e(BLOG)}">{e(PUB)}</a></span>
  <span class="ver">v{VERSION} · built {BUILT}</span>
</footer>"""


def status_chip(s):
    return f'<span class="chip s-{e(s)}">{e(ADV["outcomes"][s])}</span>'


def overall(en):
    """One chip for a campaign card: the outcome of its first goal."""
    return status_chip(en["goals"][0]["status"]) if en.get("goals") else ""


# ---------- pages ----------
def hub(entries):
    cards = []
    for en in entries:
        n = len(en.get("lessons", []))
        cards.append(f"""<a class="card" href="{en['slug']}.html">
  <div class="row"><span class="chip">{e(en['type'])}</span>{overall(en)}{'<span class="chip">Draft</span>' if en.get('draft') else ''}{'<span class="chip s-not">Waiting for permission</span>' if en.get('pending') else ''}</div>
  <h3>{e(en['title'])}</h3>
  <p class="meta">{e(en['date_label'])} · {e(en['place'])}</p>
  <p class="sum">{e(en['summary'])}</p>
  <span class="go">{f'{n} lessons · ' if n else ''}{'Full write-up' if en.get('texts') else 'Summary and sources'} →</span>
</a>""")
    wanted = "".join(f"<li><b>{e(w['title'])}</b>. {e(w['note'])}</li>" for w in ADV.get("wanted", []))
    body = f"""{header("index.html", big=True)}
<main class="wrap wide">
  <div class="ctas"><a class="btn solid" href="lessons.html">Lessons across campaigns →</a><a class="btn" href="submit.html">Share your campaign</a></div>
  <h2>Campaigns and reflections</h2>
  <div class="cards">{"".join(cards)}</div>
  <h2>Write-ups we&rsquo;d like to add</h2>
  <p class="note">Did you organise one of these, or another campaign? <a href="submit.html">Share what you learned</a>, also if it went badly.</p>
  <ul class="plain">{wanted}</ul>
</main>
{footer()}"""
    ld = {"@type": "CollectionPage", "name": f"{ADV['title']} · {PUB}", "url": SITE, "description": ADV["tagline"], "author": PERSON}
    return document("", "", ADV["tagline"], body, ld)


def entry_page(en):
    facts = "".join(f'<div class="fact"><div class="k">{e(k)}</div><div class="v">{e(v)}</div><div class="d">{e(d)}</div></div>'
                    for k, v, d in en.get("facts", []))
    goals = "".join(f"""<div class="goal"><h3>{e(g['goal'])}</h3>{status_chip(g['status'])}
  <p><b>Organisers&rsquo; view:</b> {e(g['view']) if g.get('view') else '<span class="empty">not added yet</span>'}</p>
  <p><b>What is known:</b> {e(g['known'])}</p></div>""" for g in en.get("goals", []))
    happened = "".join(f"<li>{e(h)}</li>" for h in en.get("happened", []))
    top = [l for l in en.get("lessons", []) if l.get("top")]
    parts = [f"""{header('')}
<main class="wrap">
  <p class="meta">{e(en['type'])} · {e(en['date_label'])}</p>
  <h1 class="page">{e(en['title'])}</h1>
  <p class="meta">{e(en['place'])}</p>
  <p class="by">By {e(en['by'])}</p>
  {'<p class="draft">Not published: waiting for the organisers&rsquo; permission. Local preview only.</p>' if en.get('pending') else ''}
  {'<p class="draft">Draft: the organisers are still finishing this write-up.</p>' if en.get('draft') else ''}
  <p class="lede">{e(en['summary'])}</p>
  <div class="facts">{facts}</div>
  {f'<h2>Goals and outcomes</h2>{goals}' if goals else ''}
  {milestones(en)}
  <h2>{e(en.get("happened_title", "What happened"))}</h2><ul class="plain">{happened}</ul>"""]
    if top:
        parts.append(f'<h2>Main lessons</h2><ul class="plain">{"".join(f"<li>{e(l["text"])}</li>" for l in top)}</ul>'
                     f'<p class="note">All {len(en["lessons"])} lessons, next to those from other campaigns: <a href="lessons.html">Lessons</a>.</p>')
    elif en.get("missing"):
        parts.append(f'<h2>Lessons</h2><p class="note">{e(en["missing"])} <a href="submit.html">Share a campaign</a>.</p>')
    if en.get("texts"):
        langs = list(en["texts"])
        default = en.get("text_default", langs[0])
        btns = "".join(f'<button type="button" data-show="{l}" aria-pressed="{str(l == default).lower()}">{e(en["text"][l])}</button>' for l in langs)
        blocks = []
        for l in langs:
            h, toc = md_html(en["texts"][l], l)
            jump = "".join(f'<li><a href="#{hid}">{inline(t)}</a></li>' for hid, lvl, t in toc if lvl == 3)
            note = f'<p class="tr-note">{e(en["translation_note"])}</p>' if l != langs[0] and en.get("translation_note") else ""
            blocks.append(f"""<div class="fulltext" data-lang="{l}" lang="{l}"{'' if l == default else ' hidden'}>
  {note}<details class="jump"><summary>Jump to a part</summary><ol>{jump}</ol></details>
  {h}
</div>""")
        parts.append(f'<h2 id="text">Full write-up</h2><div class="switch" role="group" aria-label="Language">{btns}</div>{"".join(blocks)}')
    if en.get("text_note"):
        parts.append(f'<p class="note" style="margin-top:1.6rem">{e(en["text_note"])}</p>')
    if en.get("links"):
        parts.append(f'<h2>Links</h2><ul class="plain">{"".join(f"<li>{ext(l['url'], e(l['label'])) if l['url'].startswith('http') else f'<a href=\"{e(l['url'])}\">{e(l['label'])}</a>'}</li>" for l in en["links"])}</ul>')
    if en.get("text_licence"):
        parts.append(f'<p class="note" style="margin-top:2rem">{e(en["text_licence"])} Questions for the organisers: contact '
                     f'{e(AUTHOR["name"])} on {" or ".join(ext(l["url"], e(l["label"])) for l in AUTHOR["links"])}.</p>')
    parts.append("</main>\n" + footer())
    ld = {"@type": "Article", "headline": en["title"], "description": en["summary"], "url": SITE + en["slug"] + ".html",
          "datePublished": BUILT, "author": [{"@type": "Person", "name": n.strip()} for n in en["by"].split(",")] if en.get("texts") else PERSON,
          "isPartOf": {"@type": "WebSite", "name": f"{ADV['title']} · {PUB}", "url": SITE}}
    return document(en["title"], en["slug"] + ".html", en["summary"], "\n".join(parts), ld, SWITCH_JS if en.get("texts") else "")


def src_chips(slugs, by_slug):
    return "".join(f'<a class="chip" href="{s}.html">{e(by_slug[s].get("short", by_slug[s]["title"]))}</a>' for s in slugs if s in by_slug)


def lessons_page(entries):
    by_slug = {en["slug"]: en for en in entries}
    n_text = sum(1 for en in entries if en.get("lessons"))
    synth = "".join(
        f'<h3>{e(g["title"])}</h3><p class="note">{e(g["note"])}</p><ol class="synth">'
        + "".join(f'<li>{e(s["text"])}<div class="src">{src_chips(s["from"], by_slug)}</div></li>' for s in g["points"])
        + "</ol>" for g in ADV["synthesis"])
    goals = [g["status"] for en in entries if not en.get("pending") for g in en.get("goals", [])]
    known = {k: goals.count(k) for k in ("achieved", "partly", "not")}
    tally = (f'{len(goals)} goals in {sum(1 for en in entries if en.get("goals") and not en.get("pending"))} campaigns: '
             f'{known["achieved"]} achieved, {known["partly"]} partly, {known["not"]} not; '
             f'the other {len(goals) - sum(known.values())} unknown or too early.')
    phases = []
    for pid, label in ADV["phases"]:
        items = [(en, t) for en in entries for t in en.get("timeline", []) if t["phase"] == pid]
        if items:
            many = len({en["slug"] for en, _ in items}) > 1
            lis = "".join(f'<li>{e(t["text"])}{(" " + src_chips([en["slug"]], by_slug)) if many else ""}</li>' for en, t in items)
            phases.append(f"<section><h3>{e(label)}</h3><ul>{lis}</ul></section>")
    tl_from = sorted({en["slug"] for en in entries if en.get("timeline")})
    themes = []
    for tid, label in ADV["themes"]:
        items = [(en, l) for en in entries for l in en.get("lessons", []) if l["theme"] == tid]
        if not items:
            continue
        k = len({en["slug"] for en, _ in items})
        lis = "".join(f'<li>{e(l["text"])} {src_chips([en["slug"]], by_slug) if len(entries) > 1 else ""}</li>' for en, l in items)
        themes.append(f'<div class="theme"><h3>{e(label)} <span class="n">from {k} source{"s" if k != 1 else ""}</span></h3><ul>{lis}</ul></div>')
    body = f"""{header("lessons.html")}
<main class="wrap">
  <h1 class="page">Lessons across campaigns</h1>
  <p class="meta">From {len(entries)} campaigns and reflections so far, {n_text} with lessons. Read them as experiences, not proven rules.</p>
  <h2>In short</h2>
  <p class="meta">{tally} Write-ups of failures are rare, so the picture leans towards what worked.</p>
  <div class="synth-wrap">{synth}</div>
  <h2>When to do what</h2>
  <p class="note">The run-up to a protest, from {" and ".join(by_slug[s]["title"] for s in tl_from)}.</p>
  <div class="tl">{"".join(phases)}</div>
  <h2>All lessons by theme</h2>
  {"".join(themes)}
  <p class="note" style="margin-top:2rem">Organised something yourself? <a href="submit.html">Add your lessons</a>; failures are the rarest and most useful.</p>
</main>
{footer()}"""
    desc = "What organisers of protests and campaigns for ME/CFS, long COVID and other PAIS learned: a summary, a timeline and all lessons by theme."
    return document("Lessons across campaigns", "lessons.html", desc,
                    body, {"@type": "WebPage", "name": "Lessons across campaigns", "url": SITE + "lessons.html", "description": desc, "author": PERSON})


QUESTIONS = [
    ("Which campaign?", "Its name, when and where."),
    ("What did you aim for?", "The goals, as you saw them at the start."),
    ("What happened?", "Turnout, media, meetings, decisions: whatever you know."),
    ("What went differently from the plan, and why?", "Failures are welcome; they are the rarest lessons."),
    ("What would you do again, and what differently?", "A few lines is enough."),
    ("Anything you already wrote?", "A link or a file: a report, an evaluation, a long post."),
    ("How should we credit you?", "By name, as an organisation, or anonymously."),
    ("How can we reach you?", "Optional, and never published. It helps us check details with you."),
]


def submit_page():
    form = ADV.get("tally_form", "").strip()
    qs = "".join(f"<li>{e(q)}<span>{e(d)}</span></li>" for q, d in QUESTIONS)
    if form:
        box = (f'<div class="formbox"><iframe data-tally-src="https://tally.so/embed/{e(form)}?alignLeft=1&amp;hideTitle=1&amp;transparentBackground=1&amp;dynamicHeight=1" '
               f'loading="lazy" title="Share your campaign"></iframe></div>'
               '<script async src="https://tally.so/widgets/embed.js" onload="Tally.loadEmbeds()"></script>'
               f'<p class="note">The form asks:</p><ol class="steps">{qs}</ol>')
    else:
        box = (f'<div class="formbox"><p style="margin:0"><b>The form opens soon.</b> Until then, send a message to {e(AUTHOR["name"])} on '
               f'{" or ".join(ext(l["url"], e(l["label"])) for l in AUTHOR["links"])} with a link to your write-up, or answers to the questions below.</p></div>'
               f'<ol class="steps">{qs}</ol>')
    body = f"""{header("submit.html")}
<main class="wrap">
  <h1 class="page">Share your campaign</h1>
  <p class="lede">Organised a protest, petition, letter campaign or lobbying for ME/CFS, long COVID or another PAIS? Share what you learned, so the next organisers don&rsquo;t start from zero.</p>
  <h2>Two ways</h2>
  <p><b>Short:</b> send a link or a file of something you already wrote. We&rsquo;ll write the summary and check it with you.</p>
  <p><b>Longer:</b> answer the questions below. Skip any you like, and take breaks: short answers are fine.</p>
  {box}
  <h2>What we publish</h2>
  <ul class="plain">
    <li>A short summary, the key numbers and the lessons. Your full text too, if you agree.</li>
    <li>You choose how you&rsquo;re credited: by name, as an organisation, or anonymously.</li>
    <li>We check facts where we can, and send you the page before it goes online.</li>
    <li>We leave out contact details and negative remarks about private people, and may shorten texts.</li>
    <li>Published texts are CC BY 4.0, so others can share them with credit. Ask us any time to change or remove your entry.</li>
  </ul>
</main>
{footer()}"""
    desc = "Share what you learned from organising a campaign for ME/CFS, long COVID or another PAIS."
    return document("Share your campaign", "submit.html", desc, body,
                    {"@type": "WebPage", "name": "Share your campaign", "url": SITE + "submit.html", "description": desc, "author": PERSON})


def milestones(en):
    """Dated steps from campaign to result ([date, title, detail]), drawn like the lessons page's timeline."""
    if not en.get("milestones"):
        return ""
    secs = "".join(f'<section><h3>{e(d)}</h3><p class="ms"><b>{e(t)}</b>{f"<br>{e(x)}" if x else ""}</p></section>'
                   for d, t, x in en["milestones"])
    head = f'<h2>{e(en.get("milestones_title", "Timeline"))}</h2>'
    return head + f'<div class="tl">{secs}</div>'


def main():
    import sys
    pending = "--pending" in sys.argv   # local preview with entries that wait for permission: --pending OUTDIR
    out_dir = sys.argv[sys.argv.index("--pending") + 1] if pending else OUT
    entries = load_entries(pending)
    for en in entries:
        for l in en.get("lessons", []):
            assert l["theme"] in THEMES, (en["slug"], l["theme"])
        for t in en.get("timeline", []):
            assert t["phase"] in PHASES, (en["slug"], t["phase"])
        for g in en.get("goals", []):
            assert g["status"] in ADV["outcomes"], (en["slug"], g["status"])
    os.makedirs(out_dir, exist_ok=True)
    pages = {"index.html": hub(entries), "lessons.html": lessons_page(entries), "submit.html": submit_page()}
    pages.update({f"{en['slug']}.html": entry_page(en) for en in entries})
    for old in glob.glob(f"{out_dir}/*.html"):
        if os.path.basename(old) not in pages:
            os.remove(old)
    for name, doc in pages.items():
        open(f"{out_dir}/{name}", "w").write(doc)
    urls = [SITE] + [SITE + p for p in sorted(pages) if p != "index.html"]
    open(f"{out_dir}/sitemap.xml", "w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                         + "".join(f"  <url><loc>{e(u)}</loc><lastmod>{BUILT}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    open(f"{out_dir}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")
    print(f"Wrote {out_dir}/: {len(entries)} campaigns, {len(pages)} pages.")


if __name__ == "__main__":
    main()
