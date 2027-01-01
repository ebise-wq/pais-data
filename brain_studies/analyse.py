"""Estimates per disease from the PubMed hits, the labelled sample and the brain bank counts -> by_disease.csv.
    python3 -I brain_studies/analyse.py
"""
import collections, csv, json, os
from math import sqrt
H = os.path.dirname(os.path.abspath(__file__)); HITS = json.load(open(os.path.join(H, "hits_2027-01-01.json"))); NIH = json.load(open(os.path.join(H, "nih_donors.json")))["diseases"]
# Netherlands Brain Bank, progress report 2025 (brainbank.nl/about-us/nbb-progress): total autopsies since 1985. Parkinson's includes Lewy body dementia.
# ME/CFS is not split out there ("Other neurological"); 10 is from a talk of February 2026 (README).
NL = {"Alzheimer's disease": 1297, "Parkinson's disease": 576, "Multiple sclerosis": 417, "Schizophrenia": 72, "Depression": 90, "Bipolar disorder": 73, "Autism": 13, "ME/CFS": 10}


def wilson(p, n, z=1.96):
    c, d = (p + z * z / (2 * n)) / (1 + z * z / n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n); return max(0, c - d), min(1, c + d)


def main():
    L = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(H, "papers_labelled_2027-01-01.csv"))): L[r["disease"]].append(float(r["counts"]))
    out = []
    for d, h in HITS.items():
        n, p = len(L[d]), sum(L[d]) / len(L[d]); assert n == h["read"]
        lo, hi = wilson(p, n) if n < h["hits"] else (p, p)      # every hit read: no sampling error
        out.append([d, h["papers"], h["hits"], n, sum(L[d]), *(round(x * h["hits"], 1) for x in (p, lo, hi)), *(round(1000 * x * h["hits"] / h["papers"], 3) for x in (p, lo, hi)), NIH[d]["donors"], NL.get(d, "")])
    out.sort(key=lambda r: -r[5])
    with open(os.path.join(H, "by_disease.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow("disease papers search_hits hits_read hits_that_count studies studies_lo studies_hi per_1000_papers per_1000_lo per_1000_hi nih_donors nl_autopsies".split()); w.writerows(out)
    for r in out: print(*r)


if __name__ == "__main__": main()
