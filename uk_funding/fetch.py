"""Download UK government research grants: UKRI (Gateway to Research) and NIHR (Open Data).

Run from the repo root: python3 -I uk_funding/fetch.py
Writes into uk_funding/cache/<pull date>/ (git-ignored):
  gtr/gtr-bulk.zip      every UKRI project since 2006 (about 940 MB, rebuilt monthly by UKRI)
  gtr/awards.jsonl      one slim line per UKRI award, without people, partners or outcomes
  nihr/<dataset>.json   NIHR's awards and their official HRCS health categories
Set PULL_DATE=YYYY-MM-DD to reuse an earlier download. Files already there are not downloaded again.
Both sources need no key or account. NIHR: Open Government Licence v3.0.
"""
import datetime, json, os, shutil, urllib.request, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "cache", os.environ.get("PULL_DATE") or datetime.date.today().isoformat())
GTR = "https://gtr.ukri.org/downloads/gtr-bulk.zip"
NIHR = "https://nihr.opendatasoft.com/api/explore/v2.1/catalog/datasets/{}/exports/json"
NIHR_SETS = ["nihr-summary-view", "infonihr-award-hrcs-coding-and-apportionment"]


def get(url, path):
    if os.path.exists(path):
        return
    with urllib.request.urlopen(url, timeout=300) as r, open(path + ".part", "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    os.replace(path + ".part", path)
    print(os.path.relpath(path), os.path.getsize(path))


def slim(src, dst):
    if os.path.exists(dst):
        return
    n = 0
    with zipfile.ZipFile(src) as z, z.open("gtr_awards.jsonl") as f, open(dst + ".part", "w") as g:
        for line in f:
            s = json.loads(line)["_source"]
            a, p, x = s["awardListItem"], s.get("projectAdditionalData") or {}, s.get("awardAdditionalData") or {}
            g.write(json.dumps({
                "id": a["id"], "ref": a.get("grantRefNumber"), "finance": a.get("financeAwardId"),
                "title": a.get("projectTitle") or "", "funder": a.get("fundingOrgName"),
                "category": a.get("grantCategory"), "scheme": x.get("scheme"), "call": x.get("call"),
                "status": a.get("projectStatus"), "start": (a.get("startDate") or "")[:10], "end": (a.get("endDate") or "")[:10],
                "gbp": a.get("totalGrantValue"), "org": a.get("leadOrgName"),
                "abstract": p.get("abstractText") or "", "technical": p.get("technicalSummary") or "",
                "impact": p.get("potentialImpact") or "",
                "classes": [[c.get("type"), c.get("classificationText"), c.get("percentageFunding")]
                            for c in s.get("classifications") or []],
                "participants": [[v.get("role"), v.get("projectCost"), v.get("grantOffer")]
                                 for v in s.get("participantValues") or []],
                "awards": [[l["entityLink"].get("rel"), l["awardListItem"].get("id")]
                           for l in s.get("links") or [] if l.get("awardListItem")]}) + "\n")
            n += 1
    os.replace(dst + ".part", dst)
    print(os.path.relpath(dst), n, "awards")


if __name__ == "__main__":
    for d in ("gtr", "nihr"):
        os.makedirs(os.path.join(OUT, d), exist_ok=True)
    get(GTR, os.path.join(OUT, "gtr", "gtr-bulk.zip"))
    for name in NIHR_SETS:
        get(NIHR.format(name), os.path.join(OUT, "nihr", name + ".json"))
    slim(os.path.join(OUT, "gtr", "gtr-bulk.zip"), os.path.join(OUT, "gtr", "awards.jsonl"))
