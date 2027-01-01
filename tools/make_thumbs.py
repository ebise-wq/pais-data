"""Small pictures of each page's main chart for the overview's cards: docs/thumbs/<section id>.png (340 x 220 px).

The cards are landscape, so the pictures use the charts' landscape shape (v92, user's request).
Interactive pages: the largest chart (svg or canvas) inside the page's first downloadable panel ([data-dl]), as the
browser draws it on a desktop-wide window (charts draw landscape there); catalog "thumb": {"dl": "<data-dl name>"}
picks another panel and "whole": true takes the whole panel; "clip": [selector, width, height] takes the top of a long list in it. PNG pages: the first chart (its landscape copy in
<folder>/wide/ if the chart has one), without its title and credit rows. Run after a chart changes, then rebuild:

    python3 -I tools/build_catalog.py && python3 -I tools/make_thumbs.py && python3 -I tools/build_catalog.py

Needs Playwright with Chromium and Pillow. Serves docs/ on a local port while it runs.
"""
import functools, http.server, io, json, os, socketserver, subprocess, sys, tempfile, threading

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CAT = json.load(open("catalog.json"))
OUT = "docs/thumbs"
W, H = 340, 220
BG = (16, 46, 38)


def fit(im, bg):
    """Fit inside W x H, centred, on the given background."""
    r = min(W / im.width, H / im.height) * 0.96
    im = im.resize((max(1, round(im.width * r)), max(1, round(im.height * r))), Image.LANCZOS)
    out = Image.new("RGB", (W, H), bg)
    out.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
    return out


def wide_of(path):
    d, f = os.path.split(path)
    return os.path.join(d, "wide", f)


def crop_png(path):
    """A chart PNG without its drawn title and credit rows (its landscape copy if it has one), still transparent."""
    wide = os.path.exists(wide_of(path))
    im = Image.open(wide_of(path) if wide else path).convert("RGBA")
    w, h = im.size
    if wide:
        # The plot is the tallest band of rows with ink; start just above it (below title and subtitle) and stop
        # above the source and credit rows, which sit in the bottom 13% of every landscape chart.
        ink = im.getchannel("A").point(lambda a: 255 if a > 40 else 0).resize((1, h), Image.BOX)
        rows = [v > 0 for v in ink.getdata()]
        best, y = (0, 0), 0
        while y < h:
            if rows[y]:
                z = y
                while z < h and rows[z]:
                    z += 1
                if z - y > best[1] - best[0]:
                    best = (y, z)
                y = z
            else:
                y += 1
        im = im.crop((0, max(0, best[0] - int(h * 0.03)), w, int(h * 0.865)))
    else:
        im = im.crop((0, int(h * 0.14), w, int(h * 0.82)))   # leave out the drawn title and the credit rows
    return im


def from_png(path):
    im = crop_png(path)
    base = Image.new("RGBA", im.size, BG + (255,))
    base.alpha_composite(im)
    return fit(base.convert("RGB"), BG)


SHOT_JS = r"""
const { chromium } = require('playwright');
(async () => {
  const jobs = JSON.parse(process.argv[2]), port = process.argv[3], out = process.argv[4];
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1100, height: 900 }, deviceScaleFactor: 2 });
  for (const j of jobs) {
    await p.goto(`http://127.0.0.1:${port}/${j.id}.html`, { waitUntil: 'networkidle' });
    await p.waitForTimeout(1200);
    const el = j.dl ? await p.$(`[data-dl="${j.dl}"]`) : await p.$('[data-dl]');
    if (!el) { console.log('no panel', j.id); continue; }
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
    await t.screenshot({ path: `${out}/${j.out}.png` });
  }
  await b.close();
})();
"""


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = []
    for s in CAT["sections"]:
        if s.get("hidden"):
            continue
        th = s.get("thumb", {})
        if th.get("file"):
            from_png(th["file"]).save(f"{OUT}/{s['id']}.png", optimize=True)
        elif s.get("interactive"):
            jobs.append({"id": s["id"], "out": s["id"], "dl": th.get("dl"), "whole": bool(th.get("whole")), "clip": th.get("clip")})
        else:
            charts = [c for c in s.get("charts", []) if not c.get("old")]
            if charts:
                from_png(charts[0]["file"]).save(f"{OUT}/{s['id']}.png", optimize=True)
        for pn in s.get("more_panels", []):
            name = f"{s['id']}--{pn['id']}"
            if pn.get("file"):
                from_png(pn["file"]).save(f"{OUT}/{name}.png", optimize=True)
            else:
                jobs.append({"id": s["id"], "out": name, "dl": pn["dl"], "whole": False})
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
                        im = Image.open(f).convert("RGB")
                        fit(im, im.getpixel((im.width - 4, im.height - 4))).save(f"{OUT}/{j['out']}.png", optimize=True)
            srv.shutdown()
    print(f"{len(os.listdir(OUT))} pictures in {OUT}/")


if __name__ == "__main__":
    main()
