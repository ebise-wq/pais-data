"""Put the UKRI and NIHR awards in one list, and keep the projects that could be about a disease.

Run from the repo root, after fetch.py: python3 -I uk_funding/projects.py
Reads the newest uk_funding/cache/<pull date>/, writes projects.jsonl there (git-ignored) and prints the counts.

- Money: "gbp_2021_2025" is the award spread evenly over the days from its start to its end, counting only the days in
  2021-2025. An award that started in 2019 and runs to 2023 counts for its 2021-2023 part.
- Kept: awards with an amount above 0 and some days in 2021-2025. Studentships have no amount of their own (their
  money is in the training grants), so they drop out.
- "med": every NIHR award; a UKRI award if its title, abstract or technical summary has a medical word (FILTER of
  horizon_europe/pipeline.py, the same list as for Horizon Europe).
- "no_text": the abstract is missing or is UKRI's standard placeholder.
- "twin": the same title in the other database (jointly funded projects are in both). See README for the amounts.
"""
import collections, datetime, glob, importlib.util, json, multiprocessing, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sorted(glob.glob(os.path.join(HERE, "cache", "20??-??-??")))[-1]
_s = importlib.util.spec_from_file_location("he", os.path.join(os.path.dirname(HERE), "horizon_europe", "pipeline.py"))
_he = importlib.util.module_from_spec(_s); _s.loader.exec_module(_he)
FILTER = _he.FILTER
FROM, TO = datetime.date(2021, 1, 1).toordinal(), datetime.date(2026, 1, 1).toordinal()


def day(s):
    try:
        return datetime.date.fromisoformat((s or "")[:10]).toordinal()
    except ValueError:
        return None


def share(start, end):
    """Part of the award's days that fall in 2021-2025 (no usable end date: all of it, if it starts there)."""
    s, e = day(start), day(end)
    if s is None:
        return 0.0
    if e is None or e < s:
        return float(FROM <= s < TO)
    return max(0, min(e + 1, TO) - max(s, FROM)) / (e + 1 - s)


def norm(t):
    return re.sub(r"\W+", " ", t.lower()).strip()


def med(p):
    return p["source"] == "NIHR" or bool(FILTER.search(p["title"] + " " + p["abstract"] + " " + p["technical"]))


def load():
    out = []
    for line in open(os.path.join(SRC, "gtr", "awards.jsonl")):
        a = json.loads(line)
        out.append({"id": a["id"], "source": "UKRI", "ref": a["ref"], "funder": a["funder"], "category": a["category"],
                    "title": a["title"], "start": a["start"], "end": a["end"], "gbp": a["gbp"] or 0, "org": a["org"],
                    "abstract": a["abstract"], "technical": a["technical"],
                    "transfer": [i for r, i in a["awards"] if r == "TRANSFER"]})
    for r in json.load(open(os.path.join(SRC, "nihr", "nihr-summary-view.json"))):
        out.append({"id": r["project_id"], "source": "NIHR", "ref": r["project_id"], "funder": r["funder"],
                    "category": r["programme"], "title": r["project_title"] or "", "start": r["start_date"] or "",
                    "end": r["end_date"] or "", "gbp": r["award_amount_from_dh"] or 0, "org": r["contracted_organisation"],
                    "abstract": r["plain_english_abstract"] or "", "technical": r["scientific_abstract"] or "",
                    "transfer": []})
    return out


if __name__ == "__main__":
    P = []
    for p in load():
        p["share"] = share(p["start"], p["end"])
        p["gbp_2021_2025"] = p["gbp"] * p["share"]
        if p["gbp_2021_2025"] > 0:
            P.append(p)
    with multiprocessing.Pool() as pool:
        for p, m in zip(P, pool.map(med, P, 200)):
            p["med"] = m
    by = collections.defaultdict(list)
    for p in P:
        a = p["abstract"]
        p["no_text"] = len(a + p["technical"]) < 80 or "not currently available in GTR" in a or "Doctoral training investment" in a
        if len(norm(p["title"])) > 20:
            by[norm(p["title"])].append(p)
    for g in by.values():
        for p in g:
            p["twin"] = [q["id"] for q in g if q["source"] != p["source"]]
    with open(os.path.join(SRC, "projects.jsonl"), "w") as f:
        for p in P:
            f.write(json.dumps(p) + "\n")
    for s in ("UKRI", "NIHR"):
        for name, S in (("all", [p for p in P if p["source"] == s]), ("medical", [p for p in P if p["source"] == s and p["med"]])):
            m = lambda L: f"{len(L)} awards, GBP {sum(p['gbp_2021_2025'] for p in L) / 1e6:.0f}M in 2021-2025"
            print(f"{s} {name}: {m(S)}; no text: {m([p for p in S if p['no_text']])}; "
                  f"started 2021-2025: {sum('2021' <= p['start'][:4] <= '2025' for p in S)}")
