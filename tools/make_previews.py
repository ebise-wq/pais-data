"""Link preview pictures (Open Graph / X card), one per page: docs/previews/<page>.png, 1200 x 630.

User's request (2026-12-17): each page has its own preview, not the general scatter plot. The picture is the
page's main chart, as on the overview's cards (tools/make_thumbs.py: the largest chart in the page's first
downloadable panel, drawn at desktop width; PNG charts use their landscape copy without title and credit rows),
on the page's green glow. Country pages show their whole first panel (people with ME/CFS and long COVID, papers,
money or burden). The overview and /mycountry keep docs/preview.png (tools/make_preview.py). The card's text
gives the page's title (og:title), so the picture has none. Small previews (Signal, WhatsApp, iMessage) crop the
middle 630 x 630 square. tools/build_catalog.py links a page's picture when the file exists. A section's
"preview" in catalog.json ({"dl": ..., "whole": true, "vw": window width} or {"file": ...}) overrides its "thumb"
choice here.

    python3 -I tools/build_catalog.py && python3 -I tools/make_previews.py && python3 -I tools/build_catalog.py

Needs Playwright with Chromium and Pillow. Serves docs/ on a local port while it runs.
"""
import functools, glob, http.server, json, os, socketserver, subprocess, sys, tempfile, threading

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_thumbs import CAT, crop_png  # noqa: E402  (importing make_thumbs moves to the repo root)

OUT = "docs/previews"
W, H, PAD_X, PAD_Y = 1200, 630, 44, 34


def glow():
    """The page's background: radial-gradient(120% 80% at 10% 0%, #1f4d3e 0%, #12342a 38%, #0e2a22 62%, #0b231c 100%)."""
    u, v = np.meshgrid(np.linspace(0, 1, W), np.linspace(0, 1, H))
    d = np.clip(np.hypot((u - 0.1) / 1.2, v / 0.8), 0, 1)
    cols = np.array([[0x1f, 0x4d, 0x3e], [0x12, 0x34, 0x2a], [0x0e, 0x2a, 0x22], [0x0b, 0x23, 0x1c]], float)
    img = np.stack([np.interp(d, [0, 0.38, 0.62, 1], cols[:, k]) for k in range(3)], axis=-1)
    return Image.fromarray(img.round().astype("uint8"), "RGB").convert("RGBA")


def place(im):
    """A see-through picture, as large as fits inside the margins, centred on the glow."""
    im = im.convert("RGBA")
    box = im.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    if box:
        im = im.crop(box)
    r = min((W - 2 * PAD_X) / im.width, (H - 2 * PAD_Y) / im.height)
    im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)
    out = glow()
    out.alpha_composite(im, ((W - im.width) // 2, (H - im.height) // 2))
    return out.convert("RGB")


SHOT_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const jobs = JSON.parse(process.argv[2]), port = process.argv[3], out = process.argv[4];
  const b = await chromium.launch();
  for (const j of jobs) {
    const p = await b.newPage({ viewport: { width: j.vw || 1100, height: 900 }, deviceScaleFactor: 2 });
    await p.goto(`http://127.0.0.1:${port}/${j.page}`, { waitUntil: 'networkidle' });
    await p.waitForTimeout(1200);
    const el = j.dl ? await p.$(`[data-dl="${j.dl}"]`) : await p.$('[data-dl]');
    if (!el) { console.log('no panel', j.page); await p.close(); continue; }
    if (j.sq) {  // lay the panel out as for the square download (country pages: two by two), without its
      // "At a glance" heading: the card's title names the country, and the space goes to larger text
      await el.evaluate((n, w) => { n.classList.add('dl-sq'); const h = n.querySelector('.cp-h'); if (h) h.style.display = 'none'; n.style.width = w + 'px'; window.dispatchEvent(new Event('resize')); }, j.sq);
      await p.waitForTimeout(600);
    }
    let t = el;
    if (j.clip) {  // [selector, width, height]: the top of a long HTML list
      t = await el.$(j.clip[0]);
      await t.evaluate((n, c) => { n.style.cssText += `;width:${c[1]}px;height:${c[2]}px;max-height:none;overflow:hidden`; }, j.clip);
    } else if (!j.whole) {
      let best = null, area = 0;
      for (const c of await el.$$('svg, canvas')) { const bb = await c.boundingBox(); if (bb && bb.width * bb.height > area) { area = bb.width * bb.height; best = c; } }
      if (best) t = best;
    }
    await t.scrollIntoViewIfNeeded();
    // a see-through picture: no page glow and no card behind the chart (the Python side paints the glow);
    // no download button or panel footer; pinned list headers lose their frosted background, as in downloads
    await p.addStyleTag({ content: 'html,body,body::before,body::after{background:transparent!important} .dl,.dl-png,.pfoot{display:none!important} .fxa-hdr,.bvr-hdr,.dwt-hdr{background:transparent!important;box-shadow:none!important;-webkit-backdrop-filter:none!important;backdrop-filter:none!important}' });
    await t.evaluate(n => { for (let a = n; a && a !== document.documentElement; a = a.parentElement) {
      a.style.setProperty('background', 'transparent', 'important'); a.style.setProperty('border-color', 'transparent', 'important');
      a.style.setProperty('box-shadow', 'none', 'important'); } });
    await p.waitForTimeout(150);
    await t.screenshot({ path: `${out}/${j.out}.png`, omitBackground: true });
    await p.close();
  }
  await b.close();
})();
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    only = sys.argv[1:]   # page names, e.g. country-nl: redraw only these
    jobs, made = [], 0
    for s in CAT["sections"]:
        if s.get("hidden") or (only and s["id"] not in only):
            continue
        th = s.get("preview", s.get("thumb", {}))
        charts = [c for c in s.get("charts", []) if not c.get("old")]
        if th.get("file") or (not s.get("interactive") and charts):
            place(crop_png(th.get("file") or charts[0]["file"])).save(f"{OUT}/{s['id']}.png", optimize=True)
            made += 1
        elif s.get("interactive"):
            jobs.append({"page": f"{s['id']}.html", "out": s["id"], "dl": th.get("dl"), "whole": bool(th.get("whole")),
                         "vw": th.get("vw"), "clip": th.get("clip")})
    for path in sorted(glob.glob("docs/country-*.html")):
        stem = os.path.basename(path)[:-5]
        jobs.append({"page": f"{stem}.html", "out": stem, "whole": True, "vw": 1100, "sq": 900})
    if only:
        jobs = [j for j in jobs if j["out"] in only]
    if jobs:
        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass
        handler = functools.partial(Quiet, directory="docs")
        with socketserver.TCPServer(("127.0.0.1", 0), handler) as srv:
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            with tempfile.TemporaryDirectory() as tmp:
                js = os.path.join(tmp, "shot.js")
                open(js, "w").write(SHOT_JS)
                subprocess.run(["node", js, json.dumps(jobs), str(srv.server_address[1]), tmp], check=True)
                for j in jobs:
                    f = os.path.join(tmp, f"{j['out']}.png")
                    if os.path.exists(f):
                        place(Image.open(f)).save(f"{OUT}/{j['out']}.png", optimize=True)
                        made += 1
            srv.shutdown()
    print(f"{made} pictures in {OUT}/")


if __name__ == "__main__":
    main()
