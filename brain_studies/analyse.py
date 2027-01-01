"""Estimates per disease from the PubMed hits, the labelled sample and the brain bank counts -> by_disease.csv.
    python3 -I brain_studies/analyse.py
"""
import collections, csv, glob, json, os
from math import sqrt
H = os.path.dirname(os.path.abspath(__file__)); HITS = json.load(open(os.path.join(H, "hits_2027-01-01.json"))); NIH = json.load(open(os.path.join(H, "nih_donors.json")))["diseases"]
# Netherlands Brain Bank, progress report 2025 (brainbank.nl/about-us/nbb-progress): total autopsies since 1985. Parkinson's includes Lewy body dementia.
# ME/CFS is not split out there ("Other neurological"); 10 is from a talk of February 2026 (README).
NL = {"Alzheimer's disease": 1297, "Parkinson's disease": 576, "Multiple sclerosis": 417, "Schizophrenia": 72, "Depression": 90, "Bipolar disorder": 73, "Autism": 13, "ME/CFS": 10}


# "Often fatal": at least 20 of every 1,000 people with the disease die of it each year (GBD: deaths 2023 / people living with it 2021).
GBD = {"Alzheimer's disease": ("Alzheimer's disease and other dementias", "Alzheimer's & other dementias"), "Parkinson's disease": ("Parkinson's disease",) * 2, "ALS": ("Motor neuron disease", "ALS / motor neuron disease"),
       "Multiple sclerosis": ("Multiple sclerosis",) * 2, "Epilepsy": ("Idiopathic epilepsy", "Epilepsy")}
BY_SURVIVAL = {"Huntington's disease", "Progressive supranuclear palsy", "Multiple system atrophy"}      # not in GBD; judged on published survival (README)
# The others have no deaths in the GBD files used here, or are not in GBD: counted as usually not fatal.


def death_rates():
    R = os.path.join(H, ".."); ppl = {r["disease"]: float(r["people_2021"] or 0) for r in csv.DictReader(open(os.path.join(R, "disability_weights", "disability_weights_gbd2021.csv")))}; dead = {}
    for f in glob.glob(os.path.join(R, "gbd", "*.csv")):
        for r in csv.DictReader(open(f)):
            if (r["measure_name"], r["location_name"], r["sex_name"], r["age_name"], r["metric_name"], r["year"]) == ("Deaths", "Global", "Both", "All ages", "Number", "2023"): dead[r["cause_name"]] = float(r["val"])
    return {d: round(1000 * dead[c] / ppl[p], 1) for d, (c, p) in GBD.items()}


def wilson(p, n, z=1.96):
    c, d = (p + z * z / (2 * n)) / (1 + z * z / n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n); return max(0, c - d), min(1, c + d)


def main():
    L = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(H, "papers_labelled_2027-01-01.csv"))): L[r["disease"]].append(float(r["counts"]))
    out = []; DR = death_rates()
    for d, h in HITS.items():
        n, p = len(L[d]), sum(L[d]) / len(L[d]); assert n == h["read"]
        lo, hi = wilson(p, n) if n < h["hits"] else (p, p)      # every hit read: no sampling error
        out.append([d, h["papers"], h["hits"], n, sum(L[d]), *(round(x * h["hits"], 1) for x in (p, lo, hi)), *(round(1000 * x * h["hits"] / h["papers"], 3) for x in (p, lo, hi)), NIH[d]["donors"], NL.get(d, ""), int(d in BY_SURVIVAL or DR.get(d, 0) >= 20), DR.get(d, "")])
    out.sort(key=lambda r: -r[5])
    with open(os.path.join(H, "by_disease.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow("disease papers search_hits hits_read hits_that_count studies studies_lo studies_hi per_1000_papers per_1000_lo per_1000_hi nih_donors nl_autopsies often_fatal deaths_per_1000_patients".split()); w.writerows(out)
    for r in out: print(*r)


if __name__ == "__main__": main()
